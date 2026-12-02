(function () {
  'use strict';
  const clamp = x => Math.max(0, Math.min(1, x));
  const model = {
    interference: (degrees, visibility) => clamp((1 - visibility * Math.cos(degrees * Math.PI / 180)) / 2),
    bell: (state, basis) => state === 'mixture' && basis === 'x' ? [0.25, 0.25, 0.25, 0.25] : [0.5, 0, 0, 0.5],
    energy: degrees => Math.cos(degrees * Math.PI / 180) + 0.5 * Math.sin(degrees * Math.PI / 180),
    ground: -Math.sqrt(1.25),
    minimiser: (Math.PI + Math.atan(0.5)) * 180 / Math.PI,
    sensing: function (time, budget) {
      const contrast = Math.exp(-time);
      const optimum = budget === 'total' ? 0.5 : 1;
      const objective = x => Math.exp(x) / (budget === 'total' ? Math.sqrt(x) : x);
      return {contrast, optimum, relative: objective(time) / objective(optimum), bellRatio: 1 / (Math.sqrt(2) * contrast)};
    },
    sample: function (p, n, random = Math.random) {
      let count = 0;
      for (let i = 0; i < n; i++) if (random() < p) count++;
      return count;
    }
  };
  // The numerical core is also used by the repository's verification script.
  if (typeof module !== 'undefined' && module.exports) module.exports = model;
  if (typeof document === 'undefined') return;
  const el = id => document.getElementById(id);
  const number = id => Number(el(id).value);
  const percent = x => (100 * x).toFixed(1) + '%';
  function interference() {
    const p = model.interference(number('phase'), number('visibility'));
    el('phase-value').textContent = number('phase') + '°';
    el('visibility-value').textContent = number('visibility').toFixed(2);
    el('probability').textContent = percent(p);
    el('probability-bar').style.width = percent(p);
    el('sample-result').textContent = 'No sample drawn for these settings yet.';
  }
  ['phase','visibility','shots'].forEach(id => el(id).addEventListener('input', interference));
  el('sample').addEventListener('click', function () {
    const n = number('shots');
    const p = model.interference(number('phase'), number('visibility'));
    const count = model.sample(p, n);
    const se = Math.sqrt(p * (1 - p) / n);
    el('sample-result').textContent = `${count} ones in ${n} shots (${percent(count/n)}). Exact-model sampling standard error: ${(100*se).toFixed(2)} percentage points.`;
  });
  function bell() {
    const state = el('bell-state').value, basis = el('bell-basis').value;
    const labels = basis === 'x' ? ['++','+−','−+','−−'] : ['00','01','10','11'];
    const probabilities = model.bell(state,basis);
    const tbody = el('bell-results');
    tbody.replaceChildren();
    labels.forEach((label,i) => {
      const row = document.createElement('tr');
      const outcome = document.createElement('th'); outcome.scope='row'; outcome.textContent=label;
      const probability = document.createElement('td'); probability.textContent=percent(probabilities[i]);
      row.append(outcome,probability); tbody.append(row);
    });
    el('bell-caption').textContent = `Exact ${basis.toUpperCase()}-basis probabilities`;
    el('bell-message').textContent = basis === 'z' ? 'Both preparations give this same Z distribution. This observation alone does not establish entanglement.' : state === 'bell' ? 'The Bell pair retains perfect X correlations: ++ or −−. Each local outcome is still random.' : 'The classical mixture has no X correlation: each of the four pairs is equally likely.';
  }
  ['bell-state','bell-basis'].forEach(id => el(id).addEventListener('change',bell));
  const svg = el('energy-plot'), ns = 'http://www.w3.org/2000/svg';
  function shape(tag,attrs,text) {
    const n = document.createElementNS(ns,tag);
    Object.entries(attrs).forEach(([k,v])=>n.setAttribute(k,String(v)));
    if(text!==undefined)n.textContent=text;
    svg.append(n);return n;
  }
  const x = deg => 48+deg/360*420, y = energy => 100-energy*65;
  shape('line',{x1:48,y1:y(0),x2:468,y2:y(0),stroke:'#bbc9c6'});
  shape('line',{x1:48,y1:20,x2:48,y2:180,stroke:'#647b79'});
  shape('line',{x1:48,y1:180,x2:468,y2:180,stroke:'#647b79'});
  let d='';for(let deg=0;deg<=360;deg+=2)d+=(deg?'L':'M')+x(deg)+' '+y(model.energy(deg))+' ';
  shape('path',{d,fill:'none',stroke:'#216963','stroke-width':3});
  [0,90,180,270,360].forEach(deg=>shape('text',{x:x(deg),y:204,'text-anchor':'middle','font-size':15,fill:'#15343d'},deg+'°'));
  [-1,0,1].forEach(v=>shape('text',{x:37,y:y(v)+5,'text-anchor':'end','font-size':15,fill:'#15343d'},v));
  const point=shape('circle',{cx:x(0),cy:y(1),r:6,fill:'#9a4d25',stroke:'white','stroke-width':2});
  function energy() {
    const theta=number('theta'), e=model.energy(theta);
    el('theta-value').textContent=theta.toFixed(2)+'°';
    el('energy').textContent=e.toFixed(4);
    el('energy-gap').textContent='Gap above ground: '+Math.max(0,e-model.ground).toFixed(4);
    point.setAttribute('cx',x(theta));point.setAttribute('cy',y(e));
  }
  el('theta').step='0.000001';
  el('theta').addEventListener('input',energy);
  el('find-minimum').addEventListener('click',()=>{el('theta').value=model.minimiser;energy();});
  function sensing() {
    const time=number('sensing-time'), result=model.sensing(time,el('budget').value);
    el('sensing-time-value').textContent=time.toFixed(2);
    el('contrast').textContent=result.contrast.toFixed(3);
    el('precision').textContent='Single-probe uncertainty relative to this budget’s optimum: '+result.relative.toFixed(3)+' × (lower is better).';
    el('optimum').textContent='For this model and budget, the optimum is t/T2 = '+result.optimum.toFixed(1)+'.';
    el('bell-ratio').textContent='At equal time and repetitions, Bell-pair uncertainty / two-independent-probe uncertainty = '+result.bellRatio.toFixed(3)+'. '+(result.bellRatio<1?'The Bell pair improves local precision under these assumptions.':'The Bell pair does not improve local precision under these assumptions.');
  }
  el('sensing-time').addEventListener('input',sensing);el('budget').addEventListener('change',sensing);
  interference();bell();energy();sensing();el('experiments').hidden=false;
})();
