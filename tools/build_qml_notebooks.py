#!/usr/bin/env python3
"""Create three portable notebooks (stdlib only); execute with the companion tool."""
from pathlib import Path
import json, uuid
ROOT=Path(__file__).resolve().parents[1]; DL=ROOT/'doc/web/courses/exploring-qml/downloads'
def md(s):return dict(cell_type='markdown',id=uuid.uuid4().hex[:8],metadata={},source=s.strip())
def code(s):return dict(cell_type='code',id=uuid.uuid4().hex[:8],metadata={},source=s.strip(),execution_count=None,outputs=[])
def save(name,cells):
 if (DL/name).exists():
  old=json.loads((DL/name).read_text())
  if [(x['cell_type'],x['source']) for x in old['cells']]==[(x['cell_type'],x['source']) for x in cells]:return
 n=dict(nbformat=4,nbformat_minor=5,metadata={'kernelspec':{'display_name':'Python 3','language':'python','name':'python3'},'language_info':{'name':'python'}},cells=cells)
 (DL/name).write_text(json.dumps(n,indent=1))
common=code('''from pathlib import Path
import json, numpy as np
from IPython.display import display, SVG
import qml_experiments as q
HERE = Path.cwd()
assert (HERE / "results.json").is_file(), "Extract the complete teaching ZIP and run here."
report = json.loads((HERE / "results.json").read_text())
q.torch.set_num_threads(4)
print("Recorded execution:", report["execution"])
print("Recorded environment:", report["environment"])
''')
save('01_classical_mnist.ipynb',[
 md('''# Classical MNIST: establish the reference

QTAI course 4 · Morten Hjorth-Jensen · 2 December 2026.

Based on the CNN workflows in FYS-STK4155 and FYS5429. This notebook first **analyses a previously executed training run**, supplied as `results.json`. It does not pretend that reading saved metrics retrains a network. Set the explicit switch below to retrain the same architecture on standard MNIST.

Extract the complete package before running. Dependencies are in `requirements.txt`. All code runs on a CPU; there is no quantum hardware connection.'''),common,
 md('''## Inspect the architecture and its dimensions

Two padded 3x3 convolutions, ReLU and max pooling reduce 28x28 images to 16 channels of size 7x7. A 32-unit hidden layer produces ten logits. Convolutional weight sharing supplies an image-specific inductive bias.'''),
 code('''model = q.CNN(10)
print(model)
parameters = sum(p.numel() for p in model.parameters())
assert parameters == report['cnn']['runs'][0]['parameters']
assert model(q.torch.zeros(2,1,28,28)).shape == (2,10)
print('Trainable parameters:', parameters)
'''),
 md('''## Split and model-selection audit

The official 10,000 test images are never used to select the checkpoint. A balanced 10,000-image validation set comes from the 60,000 standard training images. Three initialisation seeds share this fixed split.'''),
 code('''with np.load('cnn-splits.npz', allow_pickle=False) as z:
    tr, va, te = z['train_indices'], z['val_indices'], z['test_indices']
assert len(tr)==50000 and len(va)==10000 and len(te)==10000
assert not np.intersect1d(tr,va).size
assert len(np.unique(np.r_[tr,va]))==60000
for run in report['cnn']['runs']:
    best = min(run['history'], key=lambda h:h['val_loss'])
    assert best['epoch']==run['best_epoch']
    print('seed',run['seed'],'test accuracy',run['test_accuracy'],'selected epoch',run['best_epoch'])
scores=np.array([v['test_accuracy'] for v in report['cnn']['runs']])
print('Mean:',scores.mean(),'seed SD:',scores.std(ddof=1))
display(SVG(filename='cnn-learning.svg'))
'''),
 md('''## Confusion matrix and accuracy

Rows are true labels and columns are predictions. A seed standard deviation is not a confidence interval over new datasets.'''),
 code('''cm=np.array(report['cnn']['runs'][0]['confusion_matrix'])
assert cm.sum()==10000
assert np.isclose(np.trace(cm)/cm.sum(),report['cnn']['runs'][0]['test_accuracy'])
print('Confusion matrix for the first predeclared seed:')
print(cm)
print('Per-digit recall:',np.round(np.diag(cm)/cm.sum(axis=1),4))
'''),
 md('''## Optional: actually retrain

This can take several minutes on a laptop. Use `MNIST_PATH` for an existing standard `mnist.npz`; if absent, the loader downloads the Keras-hosted standard archive. New results go to a separate folder. The original snapshot stays available. Keep test results out of further model selection.'''),
 code('''RERUN_TRAINING = False
MNIST_PATH = 'data/mnist.npz'
if RERUN_TRAINING:
    data=q.load_mnist(MNIST_PATH)
    new_output=Path('rerun-cnn');new_output.mkdir(exist_ok=True)
    q.torch.use_deterministic_algorithms(True)
    fresh=q.run_cnn(data,new_output,epochs=5)
    (new_output/'cnn-results.json').write_text(json.dumps(fresh,indent=2))
    print('Freshly trained results written to',new_output)
else:
    print('Analysis of supplied measured results only; retraining is switched off.')
'''),
 md('''## Questions

1. Why is this ten-class accuracy not directly comparable with a binary quantum experiment?
2. Which convolutional assumptions suit handwritten digits?
3. Which sources of uncertainty remain after trying three initialisation seeds?
4. What changes would be needed before using this system on handwriting from a new population?

See workbook modules 1-2 and the source map for answers and teaching connections.''')])
save('02_quantum_kernels.ipynb',[
 md('''# Quantum kernels: the same task, features and split

QTAI course 4 · Adapted from FYS5419's quantum-kernel discussions.

This notebook actually refits four SVM families on the bundled **real MNIST 3-versus-8 subset**. It uses exact four-qubit state vectors on a classical CPU. It is neither a ten-class benchmark nor QPU execution. All nine configurations for each family are selected by validation accuracy.'''),common,
 code('''d=np.load('mnist_3_8.npz',allow_pickle=False)
a,b,c=d['angles_train'],d['angles_val'],d['angles_test']
y,yv,yt=d['y_train'],d['y_val'],d['y_test']
assert a.shape==(600,4) and b.shape==(200,4) and c.shape==(1000,4)
assert not np.intersect1d(d['train_indices'],d['val_indices']).size
assert all(np.array_equal(np.bincount(t),[len(t)//2]*2) for t in [y,yv,yt])
print('Split sizes:',len(y),len(yv),len(yt))
print('Retained training variance:',d['pca_explained_variance_ratio'].sum())
display(SVG(filename='mnist-examples.svg'))
'''),
 md('''## Recheck the training-only transformation

PCA is fitted only on training images. Validation/test images are transformed using those fixed components. Explained variance is not a measure of label information. Four angles are a severe compression of 784 pixels.'''),
 code('''recomputed=np.pi*np.tanh(((d['x_test'].reshape(-1,784)/255-d['pca_mean'])@d['pca_components'].T)/d['pca_std']/2)
assert np.allclose(recomputed,c)
assert np.allclose(d['pca_components']@d['pca_components'].T,np.eye(4),atol=1e-10)
print('Saved test features match the training-fitted transformation.')
'''),
 md(r'''## Verify the quantum map

The map repeats RY encoding and CNOT rings twice. A common final entangler cancels from overlaps; the intermediate entangler can matter because a new data encoding follows it. Without entanglers the two Y rotations add, yielding the classical formula $K(a,b)=\prod_j\cos^2(a_j-b_j)$.'''),
 code('''sa=q.ry_state(a,True); K=(sa@sa.T)**2
assert np.allclose(np.sum(sa*sa,axis=1),1)
assert np.allclose(K,K.T) and np.allclose(np.diag(K),1)
assert np.linalg.eigvalsh(K).min()>-1e-8
sp=q.ry_state(a[:20],False)
closed=np.prod(np.cos(a[:20,None,:]-a[None,:20,:])**2,axis=-1)
assert np.allclose((sp@sp.T)**2,closed,atol=1e-12)
print('Normalisation, symmetry, diagonal, PSD and product-kernel formula checked.')
'''),
 md('''## Fit the models; select on validation only

Linear SVM uses nine C values. RBF and both quantum kernels use three C values and three width/encoding-scale values. Equal configuration counts are transparent budgets, not proof of equally effective optimisation.'''),
 code('''from sklearn.svm import SVC
import copy
measured=[]
for name in ['linear','rbf','product kernel','entangled kernel']:
    best=None
    widths=[None] if name=='linear' else [.5,1.,2.]
    Cs=[.001,.003,.01,.03,.1,.3,1,3,10] if name=='linear' else [.1,1,10]
    for width in widths:
        if 'kernel' in name:
            sa=q.ry_state(width*a,name=='entangled kernel'); sb=q.ry_state(width*b,name=='entangled kernel')
            train=(sa@sa.T)**2; val=(sb@sa.T)**2
        else:train,val=a,b
        for C in Cs:
            model=SVC(C=C,kernel='precomputed' if 'kernel' in name else name,**({'gamma':width} if name=='rbf' else {}))
            model.fit(train,y); score=model.score(val,yv)
            if best is None or score>best[0]:best=(score,copy.deepcopy(model),C,width)
    score,model,C,width=best
    test=(q.ry_state(width*c,name=='entangled kernel')@q.ry_state(width*a,name=='entangled kernel').T)**2 if 'kernel' in name else c
    pred=model.predict(test);acc=np.mean(pred==yt)
    recorded=next(x for x in report['matched']['models'] if x['name']==name)
    assert np.isclose(acc,recorded['test_accuracy'])
    measured.append((name,acc,pred))
    print(name,'validation',score,'test',acc,'C',C,'scale/gamma',width)
display(SVG(filename='matched-results.svg'))
'''),
 md('''## Paired errors and circuit resources

Models share test examples, so their correctness is paired. Count disagreements rather than treating accuracy values as independent samples. Small differences on one split need further evidence. The following shot count is an accounting estimate, not a hardware timing.'''),
 code('''rbf=next(p for n,s,p in measured if n=='rbf')
quantum=next(p for n,s,p in measured if n=='entangled kernel')
print('Only quantum correct:',np.sum((quantum==yt)&(rbf!=yt)))
print('Only RBF correct:',np.sum((rbf==yt)&(quantum!=yt)))
N=600;S=1024;pairs=N*(N-1)//2
print('Distinct training pairs:',pairs,'shots:',pairs*S)
print('Full test/train pairs:',len(yt)*N,'shots:',len(yt)*N*S)
assert pairs*S==184012800
'''),
 md('''## Discussion

The product kernel has an explicit classical formula. A high score from that circuit does not require quantum computation. The entangled map has only four qubits and is also easy to simulate. A different encoding or validation budget may change the ranking. Before extending the study, predeclare new splits and preserve an untouched assessment set; do not repeatedly tune on these already inspected test predictions.''')])
save('03_variational_qml.ipynb',[
 md('''# Variational learning: gradients, ablations and measurements

QTAI course 4 · Inspired by the explicit-gate QNN versus NN example in FYS5419.

We train a four-qubit, three-layer circuit on the bundled binary MNIST split. Twelve RY parameters plus four readout weights and a bias make 17 trainable parameters. All four Z outputs feed the classical head, so a circuit without entanglers still receives all four features. The saved report includes three seeds and the MLP/CNN comparisons. This notebook reruns the first predeclared seed and checks the mathematics.'''),common,
 code('''d=np.load('mnist_3_8.npz',allow_pickle=False)
a,b,c=[q.npfloat(d[k]) for k in ['angles_train','angles_val','angles_test']]
y,yv,yt=[d[k] for k in ['y_train','y_val','y_test']]
q.torch.manual_seed(17)
q.torch.use_deterministic_algorithms(True)
model=q.VQC(entangle=True)
assert sum(p.numel() for p in model.parameters())==17
training=q.train_nn(model,a,q.nplong(y),b,q.nplong(yv),150,.02,600,17)
result=q.evaluate_nn(model,c,yt)
recorded=next(m for m in report['matched']['models'] if m['name']=='VQC (entangled)')['runs'][0]
assert np.isclose(result['test_accuracy'],recorded['test_accuracy'])
print('Rerun accuracy:',result['test_accuracy'],'selected epoch:',training['best_epoch'])
print('This is exact CPU state-vector training, with no shot noise.')
'''),
 md('''## Verify a parameter derivative three ways

The parameter occurs once in an RY gate. Compare autodiff, the two-shift identity, and a central finite difference for the expectation of Z on the first wire. Shift the **expectation**, not the nonlinear classification loss. The loss then uses the ordinary chain rule.'''),
 code('''model=model.double(); probe=a[:1].double()
model.zero_grad(); f=model.expectation(probe)[0,0];f.backward()
autograd=model.theta.grad[0,0].item(); base=model.theta[0,0].item()
def shifted(delta):
    with q.torch.no_grad():
        model.theta[0,0]=base+delta
        return model.expectation(probe)[0,0].item()
try:
    shift=(shifted(np.pi/2)-shifted(-np.pi/2))/2
    h=1e-5;finite=(shifted(h)-shifted(-h))/(2*h)
finally:
    with q.torch.no_grad():model.theta[0,0]=base
assert np.isclose(autograd,shift,atol=1e-10)
assert np.isclose(finite,shift,atol=1e-8)
print('autodiff / parameter shift / finite difference:',autograd,shift,finite)
'''),
 md('''## Joint measurement and readout flips

Measuring in Z provides all four bits in one shot. Their correlations must be retained: independently drawing four binomial distributions generally fails to reproduce the joint measurement. We sample complete bit strings, apply the independent bit-flip channel to their probabilities, and then form four expectation estimates.'''),
 code('''p=model.state(c[:1].double()).detach().square().numpy()[0]
p=p/p.sum();signs=np.array([[1. if not i&(1<<(3-j)) else -1. for j in range(4)] for i in range(16)])
e=.1
T=np.array([[e**bin(i^j).count('1')*(1-e)**(4-bin(i^j).count('1')) for j in range(16)] for i in range(16)])
assert np.allclose(T.sum(axis=0),1)
observed=T@p
assert np.allclose(observed@signs,(1-2*e)*(p@signs))
rng=np.random.default_rng(7);counts=rng.multinomial(1024,observed)
print('Exact expectations:',p@signs)
print('Readout-biased means:',observed@signs)
print('One 1024-shot estimate:',counts@signs/1024)
display(SVG(filename='shots-readout.svg'))
'''),
 md('''## Compare the ablations without overclaiming

Removing CNOT gates produces a restricted trigonometric model: repeated RY rotations add and the readout combines cosines of three times each input angle plus learned phases. This may be a poor inductive bias for the chosen PCA angles. The entangled model has a different function family. Their comparison therefore addresses these architectures, not a universal claim that entanglement helps learning.'''),
 code('''for m in report['matched']['models']:
    if 'runs' in m:
        print(m['name'], 'mean accuracy',m['test_accuracy'],'seed SD',m['test_seed_sd'],
              'parameters',m['runs'][0]['parameters'])
P=12;B=32;S=1024
print('Shifted-expectation shot budget for one update:',2*P*B*S)
assert 2*P*B*S==786432
'''),
 md('''## What to change in a new, separately evaluated experiment

Try validation-only input-scale selection, deeper or structured circuits, a richer readout, a classical trigonometric model, or a different feature extractor. Use new assessment splits for a new study. A better small-model fit would still leave state preparation, hardware noise, shot costs and classical comparison to be addressed.''')])
print('Created three notebooks.')
