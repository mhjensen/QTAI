'use strict';
// Exact, local teaching models. No network calls, stored data or hardware jobs.
const bits = n => Array.from({length: 2 ** n}, (_, i) => Array.from({length: n}, (_, q) => (i >> (n - q - 1)) & 1));
const states = bits(4);
const mu = [.12, .10, .08, .15];
const covariance = [[.1,.02,.01,.03],[.02,.08,.02,.01],[.01,.02,.06,.02],[.03,.01,.02,.09]];
const rawCost = x => -x.reduce((s,v,i) => s+v*mu[i],0)+x.reduce((s,v,i) => s+v*x.reduce((t,w,j) => t+covariance[i][j]*w,0),0);
const costValues = states.map(rawCost);
const feasible = states.map(x => x.reduce((a,b) => a+b,0)===2);
const edges = [[0,1],[1,2],[2,3],[3,0]];
const cuts = states.map(x => edges.reduce((sum,[i,j]) => sum+(x[i]!==x[j] ? 1 : 0),0));

function probabilities(gamma,beta) {
  let re = cuts.map(c => Math.cos(gamma*c)/4);
  let im = cuts.map(c => Math.sin(gamma*c)/4);
  const c = Math.cos(beta), s = Math.sin(beta);
  for (let q=0;q<4;q++) {
    const nr = [], ni = [];
    for (let k=0;k<16;k++) {
      const j=k^(1<<(3-q));
      nr[k]=c*re[k]+s*im[j];
      ni[k]=c*im[k]-s*re[j];
    }
    re=nr; im=ni;
  }
  return re.map((x,i) => x*x+im[i]*im[i]);
}

const byId = id => document.getElementById(id);
function updateVQE() {
  const fraction=Number(byId('theta').value), theta=fraction*Math.PI;
  const energy=2+Math.cos(theta)+.2*Math.sin(theta), exact=2-Math.sqrt(1.04);
  byId('theta-value').textContent=fraction.toFixed(3);
  byId('vqe-energy').textContent=energy.toFixed(6);
  byId('vqe-detail').textContent=`Energy above the exact minimum: ${(energy-exact).toFixed(6)}. P(1) = ${(Math.sin(theta/2)**2).toFixed(4)}.`;
}

function updateQAOA() {
  const g=Number(byId('gamma').value), b=Number(byId('beta').value);
  const p=probabilities(g*Math.PI,b*Math.PI);
  byId('gamma-value').textContent=g.toFixed(3); byId('beta-value').textContent=b.toFixed(3);
  const expected=p.reduce((v,x,i) => v+x*cuts[i],0);
  const optimum=p.reduce((v,x,i) => v+(cuts[i]===4 ? x : 0),0);
  byId('qaoa-cut').textContent=expected.toFixed(6);
  byId('qaoa-detail').textContent=`Probability of an optimal cut: ${optimum.toFixed(4)}. Total probability: ${p.reduce((a,b)=>a+b,0).toFixed(6)}.`;
  const container=byId('probabilities'); container.replaceChildren();
  p.forEach((value,index) => {
    const row=document.createElement('div'); row.className='probability-row';
    const label=document.createElement('span'); label.textContent=index.toString(2).padStart(4,'0');
    const track=document.createElement('div'); track.className='probability-track'; track.setAttribute('aria-hidden','true');
    const fill=document.createElement('div'); fill.className='probability-fill'; fill.style.width=`${100*value}%`;
    const probability=document.createElement('span'); probability.textContent=value.toFixed(4);
    track.append(fill); row.append(label,track,probability); container.append(row);
  });
}

function updatePenalty() {
  const a=Number(byId('penalty-strength').value);
  byId('penalty-value').textContent=a.toFixed(3);
  const costs=states.map((x,i) => costValues[i]+a*(x.reduce((s,v)=>s+v,0)-2)**2);
  const minimum=Math.min(...costs), indices=costs.map((v,i)=>Math.abs(v-minimum)<1e-10?i:-1).filter(i=>i>=0);
  const allFeasible=indices.every(i=>feasible[i]);
  byId('penalty-ground').textContent=indices.map(i=>states[i].join('')).join(', ');
  byId('penalty-detail').textContent=`Penalized minimum ${minimum.toFixed(5)}. ${allFeasible?'All ground states satisfy K = 2.':'At least one ground state violates K = 2.'} Best constrained raw objective: ${Math.min(...costValues.filter((v,i)=>feasible[i])).toFixed(5)}.`;
}

function init() {
  const table=byId('portfolio-table');
  states.map((x,i)=>({x,i})).filter(({i})=>feasible[i]).sort((a,b)=>costValues[a.i]-costValues[b.i]).forEach(({x,i})=>{
    const row=document.createElement('tr'), label=document.createElement('td'), value=document.createElement('td');
    label.textContent=x.join(''); value.textContent=costValues[i].toFixed(5); row.append(label,value); table.append(row);
  });
  byId('theta').addEventListener('input',updateVQE);
  byId('gamma').addEventListener('input',updateQAOA); byId('beta').addEventListener('input',updateQAOA);
  byId('penalty-strength').addEventListener('input',updatePenalty);
  updateVQE(); updateQAOA(); updatePenalty();
}
init();
