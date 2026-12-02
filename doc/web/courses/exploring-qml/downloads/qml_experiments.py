"""Reproducible QTAI teaching benchmarks. CPU simulation, never quantum hardware.

Run: python qml_experiments.py --mnist /path/to/mnist.npz --output results
Uses NumPy, scipy, scikit-learn, PyTorch and matplotlib. No quantum SDK.
The official MNIST test set is held out from preprocessing and selection.
"""
from pathlib import Path
import argparse, copy, hashlib, json, os, platform, time, urllib.request
os.environ.setdefault('MPLCONFIGDIR', '/tmp/qtai-qml-matplotlib')
import numpy as np
import torch
from torch import nn
from sklearn.decomposition import PCA
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, balanced_accuracy_score, confusion_matrix
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

SEEDS = [17, 29, 43]
MNIST_URL = 'https://storage.googleapis.com/tensorflow/tf-keras-datasets/mnist.npz'

def load_mnist(path):
    path = Path(path)
    if not path.exists():
        path.parent.mkdir(parents=True, exist_ok=True)
        urllib.request.urlretrieve(MNIST_URL, path)
    with np.load(path, allow_pickle=False) as z:
        out = [z[k] for k in ['x_train','y_train','x_test','y_test']]
    assert out[0].shape == (60000,28,28) and out[2].shape == (10000,28,28)
    return out

def stratified_indices(y, n, rng):
    classes = np.unique(y)
    assert n % len(classes) == 0
    ix = np.concatenate([rng.permutation(np.flatnonzero(y == c))[:n//len(classes)] for c in classes])
    return rng.permutation(ix)

class CNN(nn.Module):
    """Convolution, ReLU, max pooling; compact version of the course CNN."""
    def __init__(self, classes=10):
        super().__init__()
        self.net = nn.Sequential(nn.Conv2d(1,8,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),
            nn.Conv2d(8,16,3,padding=1),nn.ReLU(),nn.MaxPool2d(2),nn.Flatten(),
            nn.Linear(16*7*7,32),nn.ReLU(),nn.Linear(32,classes))
    def forward(self,x): return self.net(x)

def train_nn(model, x, y, xv, yv, epochs, lr, batch_size, seed):
    opt = torch.optim.Adam(model.parameters(),lr=lr)
    gen = torch.Generator().manual_seed(seed)
    best_loss = float('inf'); best = None; best_epoch = 0; history=[]
    start=time.perf_counter()
    for epoch in range(epochs):
        model.train(); total=0
        order=torch.randperm(len(y),generator=gen)
        for ids in order.split(batch_size):
            opt.zero_grad(); loss=nn.functional.cross_entropy(model(x[ids]),y[ids])
            loss.backward(); opt.step(); total+=loss.item()*len(ids)
        model.eval()
        with torch.no_grad():
            logits=torch.cat([model(b) for b in xv.split(512)])
            vl=nn.functional.cross_entropy(logits,yv).item()
            va=(logits.argmax(1)==yv).float().mean().item()
        history.append(dict(epoch=epoch+1,train_loss=total/len(y),val_loss=vl,val_accuracy=va))
        if vl < best_loss:
            best_loss=vl; best=copy.deepcopy(model.state_dict()); best_epoch=epoch+1
    model.load_state_dict(best); model.eval()
    return dict(fit_and_selection_seconds=time.perf_counter()-start,best_epoch=best_epoch,history=history)

def evaluate_nn(model,x,y):
    start=time.perf_counter()
    with torch.no_grad(): pred=torch.cat([model(b) for b in x.split(512)]).argmax(1).numpy()
    return dict(test_accuracy=float(accuracy_score(y,pred)),test_balanced_accuracy=float(balanced_accuracy_score(y,pred)),
        inference_seconds=time.perf_counter()-start,confusion_matrix=confusion_matrix(y,pred).tolist(),predictions=pred.tolist())

def ry_state(angles, entangle=True, layers=2):
    """Four-qubit real state vectors; wire 0 is most significant.

    Each layer: RY on every wire, then CNOT 0->1, 1->2, 2->3, 3->0.
    Re-encoding after the first entangler makes it affect the kernel.
    A common final unitary alone would cancel from every overlap.
    """
    a=np.atleast_2d(angles); n=a.shape[1]; dim=2**n
    psi=np.zeros((len(a),dim)); psi[:,0]=1
    for _ in range(layers):
        for q in range(n):
            mask=1<<(n-1-q); lo=np.array([i for i in range(dim) if not i&mask]); hi=lo|mask
            c=np.cos(a[:,q]/2)[:,None]; s=np.sin(a[:,q]/2)[:,None]
            u=psi[:,lo].copy(); v=psi[:,hi].copy()
            psi[:,lo]=c*u-s*v; psi[:,hi]=s*u+c*v
        if entangle:
            for c,t in [(0,1),(1,2),(2,3),(3,0)]:
                ids=np.arange(dim); perm=ids ^ (((ids>>(n-1-c))&1)<<(n-1-t)); psi=psi[:,perm]
    return psi

class VQC(nn.Module):
    """3 re-uploading layers, 12 independent RY parameters and a 5-parameter head.
    Exact differentiable state-vector simulation; no shot noise in training.
    """
    def __init__(self, entangle=True):
        super().__init__(); self.entangle=entangle
        self.theta=nn.Parameter(torch.randn(3,4)*0.25)
        self.scale=nn.Parameter(torch.ones(4)*.5); self.bias=nn.Parameter(torch.tensor(0.))
        self.register_buffer('z',torch.tensor([[1. if not i&(1<<(3-q)) else -1. for i in range(16)] for q in range(4)]))
    def state(self,a):
        psi=torch.zeros((len(a),16),dtype=a.dtype); psi[:,0]=1
        for l in range(3):
            for q in range(4):
                angle=a[:,q]+self.theta[l,q]
                c=torch.cos(angle/2)[:,None]; s=torch.sin(angle/2)[:,None]
                mask=1<<(3-q); lo=[i for i in range(16) if not i&mask]; hi=[i|mask for i in lo]
                u=psi[:,lo]; v=psi[:,hi]; out=torch.empty_like(psi)
                out[:,lo]=c*u-s*v; out[:,hi]=s*u+c*v; psi=out
            if self.entangle:
                for c,t in [(0,1),(1,2),(2,3),(3,0)]:
                    ids=torch.arange(16); perm=ids ^ (((ids>>(3-c))&1)<<(3-t)); psi=psi[:,perm]
        return psi
    def expectation(self,a):
        return self.state(a).square()@self.z.T
    def forward(self,a):
        logit=self.expectation(a)@self.scale+self.bias
        return torch.stack([torch.zeros_like(logit),logit],dim=1)

def npfloat(x): return torch.tensor(x,dtype=torch.float32)
def nplong(y): return torch.tensor(y,dtype=torch.long)

def run_cnn(data,out,epochs=5):
    x,y,xt,yt=data; rng=np.random.default_rng(2026)
    va=stratified_indices(y,10000,rng); tr=np.setdiff1d(np.arange(len(y)),va)
    a=npfloat(x[tr,None]/255); b=npfloat(x[va,None]/255); c=npfloat(xt[:,None]/255)
    report=dict(task='MNIST ten classes, original 28x28 images',train_n=len(tr),val_n=len(va),test_n=len(yt),
        seeds=SEEDS,epochs=epochs,lr=.001,batch_size=128,selection='lowest validation cross-entropy; test once after selection',runs=[])
    for seed in SEEDS:
        torch.manual_seed(seed); model=CNN()
        r=train_nn(model,a,nplong(y[tr]),b,nplong(y[va]),epochs,.001,128,seed)
        r.update(evaluate_nn(model,c,yt)); r['seed']=seed; r['parameters']=sum(p.numel() for p in model.parameters())
        report['runs'].append(r)
        print('CNN',seed,round(r['test_accuracy'],4),round(r['fit_and_selection_seconds'],1),flush=True)
    np.savez_compressed(out/'cnn-splits.npz',train_indices=tr,val_indices=va,test_indices=np.arange(len(yt)))
    return report

def run_matched(data,out):
    x,y,xt,yt=data; rng=np.random.default_rng(2026)
    # Split within each class so all three partitions are exactly balanced.
    tr=[]; va=[]; te=[]
    for label in [3,8]:
        ids=rng.permutation(np.flatnonzero(y==label)); tr.extend(ids[:300]); va.extend(ids[300:400])
        te.extend(rng.permutation(np.flatnonzero(yt==label))[:500])
    tr=rng.permutation(tr); va=rng.permutation(va); te=rng.permutation(te)
    yr=(y[tr]==8).astype(int); yv=(y[va]==8).astype(int); ye=(yt[te]==8).astype(int)
    prep_start=time.perf_counter()
    pca=PCA(n_components=4,svd_solver='full').fit(x[tr].reshape(-1,784)/255)
    z=pca.transform(x[tr].reshape(-1,784)/255); sd=z.std(axis=0)
    angles=[np.pi*np.tanh(pca.transform(im.reshape(-1,784)/255)/sd/2) for im in [x[tr],x[va],xt[te]]]
    prep_seconds=time.perf_counter()-prep_start
    a,b,c=angles
    np.savez_compressed(out/'mnist_3_8.npz',x_train=x[tr],y_train=yr,x_val=x[va],y_val=yv,x_test=xt[te],y_test=ye,
        angles_train=a,angles_val=b,angles_test=c,train_indices=tr,val_indices=va,test_indices=te,
        pca_mean=pca.mean_,pca_components=pca.components_,pca_std=sd,pca_explained_variance_ratio=pca.explained_variance_ratio_)
    report=dict(task='MNIST 3 versus 8; digit 8 is class 1',train_n=600,val_n=200,test_n=1000,features=4,
        preprocessing='PCA fitted on 600 training images only; scale by training PC standard deviation; angles = pi*tanh(z/2)',
        explained_variance_ratio=pca.explained_variance_ratio_.tolist(),preprocessing_seconds=prep_seconds,models=[])
    for kind in ['linear','rbf','product kernel','entangled kernel']:
        best=None; start=time.perf_counter(); trials=[]
        widths=[None] if kind=='linear' else [.5,1.,2.]
        Cs=[.001,.003,.01,.03,.1,.3,1,3,10] if kind=='linear' else [.1,1,10]
        for width in widths:
            if 'kernel' in kind:
                sa=ry_state(width*a,entangle=kind=='entangled kernel'); sb=ry_state(width*b,entangle=kind=='entangled kernel')
                ka=(sa@sa.T)**2; kb=(sb@sa.T)**2
            for C in Cs:
                model=SVC(kernel='precomputed' if 'kernel' in kind else kind,C=C,**({'gamma':width} if kind=='rbf' else {}))
                model.fit(ka if 'kernel' in kind else a,yr)
                score=model.score(kb if 'kernel' in kind else b,yv)
                trials.append(dict(C=C,width=width,val_accuracy=score))
                if best is None or score>best[0]: best=(score,copy.deepcopy(model),C,width)
        fit_seconds=time.perf_counter()-start
        score,model,C,width=best; start=time.perf_counter()
        kc=(ry_state(width*c,entangle=kind=='entangled kernel')@ry_state(width*a,entangle=kind=='entangled kernel').T)**2 if 'kernel' in kind else c
        pred=model.predict(kc)
        report['models'].append(dict(name=kind,kind='exact state-vector kernel + classical SVM' if 'kernel' in kind else 'classical SVM',
            test_accuracy=float(accuracy_score(ye,pred)),val_accuracy=score,C=C,width=width,trials=trials,
            selection_seconds=fit_seconds,inference_seconds=time.perf_counter()-start,predictions=pred.tolist(),
            confusion_matrix=confusion_matrix(ye,pred).tolist()))
        print(kind,round(accuracy_score(ye,pred),4),flush=True)
    for name in ['MLP (4 features)','VQC (entangled)','VQC (no entanglers)','CNN (600 binary images)']:
        runs=[]
        for seed in SEEDS:
            torch.manual_seed(seed)
            if name.startswith('CNN'):
                model=CNN(2); inp=[npfloat(im[:,None]/255) for im in [x[tr],x[va],xt[te]]]; epochs=15; lr=.001; bs=64
            else:
                model=nn.Sequential(nn.Linear(4,16),nn.Tanh(),nn.Linear(16,2)) if name.startswith('MLP') else VQC(entangle=name=='VQC (entangled)')
                inp=[npfloat(t) for t in angles]; epochs=150; lr=.02; bs=600
            r=train_nn(model,inp[0],nplong(yr),inp[1],nplong(yv),epochs,lr,bs,seed)
            r.update(evaluate_nn(model,inp[2],ye)); r.update(seed=seed,parameters=sum(p.numel() for p in model.parameters()))
            if name.startswith('VQC'):
                r['expectations']=model.expectation(inp[2]).detach().numpy().tolist()
                r['probabilities']=model.state(inp[2]).detach().square().numpy().tolist()
                r['readout_scale']=model.scale.detach().numpy().tolist(); r['readout_bias']=model.bias.item()
            runs.append(r)
        report['models'].append(dict(name=name,epochs=epochs,lr=lr,batch_size=bs,runs=runs,
            test_accuracy=float(np.mean([r['test_accuracy'] for r in runs])),test_seed_sd=float(np.std([r['test_accuracy'] for r in runs],ddof=1))))
        print(name,[round(r['test_accuracy'],4) for r in runs],flush=True)
    # Finite-shot/readout study on the first predeclared VQC seed; no model reselection.
    v=next(m for m in report['models'] if m['name']=='VQC (entangled)')['runs'][0]
    noise=[]; rng=np.random.default_rng(404); probabilities=np.array(v['probabilities'],dtype=float)
    probabilities/=probabilities.sum(axis=1,keepdims=True)
    signs=np.array([[1. if not i&(1<<(3-q)) else -1. for q in range(4)] for i in range(16)])
    for readout_flip in [0.,.05,.15]:
        transition=np.array([[readout_flip**bin(i^j).count('1')*(1-readout_flip)**(4-bin(i^j).count('1')) for j in range(16)] for i in range(16)])
        observed=probabilities@transition.T
        observed/=observed.sum(axis=1,keepdims=True)
        for shots in [32,128,512,2048]:
            accuracies=[]
            for _ in range(30):
                counts=rng.multinomial(shots,observed)
                measured=counts@signs/shots
                pred=(measured@np.array(v['readout_scale'])+v['readout_bias']>0).astype(int)
                accuracies.append(float(accuracy_score(ye,pred)))
            noise.append(dict(readout_flip=readout_flip,shots=shots,mean_accuracy=float(np.mean(accuracies)),sd=float(np.std(accuracies,ddof=1))))
    report['readout_sensitivity']=noise
    return report

def plots(report,out,data):
    plt.rcParams.update({'font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    fig,ax=plt.subplots(figsize=(9,4.7)); models=report['matched']['models']; names=[m['name'] for m in models]
    ax.barh(names[::-1],[m['test_accuracy']*100 for m in models][::-1],color=['#216963' if 'VQC' in n or 'kernel' in n else '#15343d' for n in names][::-1])
    ax.set_xlim(0,100); ax.set_xlabel('Held-out accuracy (%)'); ax.set_title('Same binary task; four features except the raw-image CNN')
    for i,v in enumerate([m['test_accuracy']*100 for m in models][::-1]): ax.text(v+.5,i,f'{v:.1f}',va='center',fontsize=10)
    fig.tight_layout(); fig.savefig(out/'matched-results.svg'); fig.savefig(out/'matched-results.pdf'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4));
    for r in report['cnn']['runs']: ax.plot([h['epoch'] for h in r['history']],[100*h['val_accuracy'] for h in r['history']],marker='o',label=f"seed {r['seed']}")
    ax.set(xlabel='Epoch',ylabel='Validation accuracy (%)',title='Ten-class CNN: validation history'); ax.legend(); fig.tight_layout(); fig.savefig(out/'cnn-learning.svg'); fig.savefig(out/'cnn-learning.pdf'); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4))
    for flip in [0,.05,.15]:
        rows=[r for r in report['matched']['readout_sensitivity'] if r['readout_flip']==flip]
        ax.errorbar([r['shots'] for r in rows],[100*r['mean_accuracy'] for r in rows],yerr=[100*r['sd'] for r in rows],marker='o',capsize=3,label=f'readout flip {flip:.0%}')
    ax.set(xscale='log',xlabel='Shots per test image',ylabel='Test accuracy (%)',title='Fixed trained VQC; simulated readout only'); ax.legend(); fig.tight_layout(); fig.savefig(out/'shots-readout.svg'); fig.savefig(out/'shots-readout.pdf'); plt.close(fig)
    with np.load(out/'mnist_3_8.npz') as z:
        fig,axes=plt.subplots(2,6,figsize=(8,3.2))
        for ax,im,label in zip(axes.flat,z['x_test'][:12],z['y_test'][:12]):
            ax.imshow(im,cmap='gray_r'); ax.set_title(str(8 if label else 3)); ax.axis('off')
        fig.suptitle('Real MNIST examples from the held-out binary split');fig.tight_layout();fig.savefig(out/'mnist-examples.svg');fig.savefig(out/'mnist-examples.pdf');plt.close(fig)

def main():
    p=argparse.ArgumentParser();p.add_argument('--mnist',default='data/mnist.npz');p.add_argument('--output',default='results');p.add_argument('--cnn-epochs',type=int,default=5);args=p.parse_args()
    out=Path(args.output);out.mkdir(parents=True,exist_ok=True)
    torch.set_num_threads(4);torch.use_deterministic_algorithms(True)
    data=load_mnist(args.mnist)
    report={'edition':'2026-12-02','execution':'CPU classical simulation; no QPU calls',
        'environment':{'python':platform.python_version(),'torch':torch.__version__,'numpy':np.__version__,'platform':platform.platform(),'threads':4},
        'mnist_sha256':hashlib.sha256(Path(args.mnist).read_bytes()).hexdigest()}
    report['cnn']=run_cnn(data,out,args.cnn_epochs)
    (out/'cnn-results.json').write_text(json.dumps(report,indent=2))
    report['matched']=run_matched(data,out)
    (out/'results.json').write_text(json.dumps(report,indent=2))
    plots(report,out,data)
    print('Saved measured results to',out,flush=True)

if __name__=='__main__': main()
