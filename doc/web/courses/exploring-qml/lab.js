/* Pure model functions are also exported for numerical verification. */
(() => {
  'use strict';
  const models = {
    overlap: (a,b,r) => Math.cos(r*(a-b)*Math.PI/360)**2,
    cost: (kind,n,p,b,s) => (kind==='kernel' ? n*(n-1)/2 : kind==='gradient' ? 2*p*b : 196*n)*s,
    readout: (z,e,s) => {const mean=(1-2*e)*z; return {mean,se:Math.sqrt((1-mean*mean)/s),bias:mean-z};}
  };
  if (typeof module !== 'undefined') module.exports=models;
  if (typeof document === 'undefined') return;
  const el=id=>document.getElementById(id), value=id=>Number(el(id).value);
  function render(){
    const a=value('angle-a'),b=value('angle-b'),r=value('repeats'),k=models.overlap(a,b,r);
    el('angle-a-label').textContent=`${a} degrees`;el('angle-b-label').textContent=`${b} degrees`;
    el('overlap-value').textContent=k.toFixed(4);el('overlap-bar').style.width=`${100*k}%`;
    const kind=el('workload').value,n=value('examples'),p=value('parameters'),batch=value('batch'),s=value('shots');
    if(!Number.isInteger(n)||n<2||n>100000||!Number.isInteger(p)||p<1||p>1000||!Number.isInteger(batch)||batch<1||batch>10000){
      el('resource-value').textContent='Check the inputs';el('resource-note').textContent='Use whole numbers within the displayed limits.';
    } else {
      el('resource-value').textContent=models.cost(kind,n,p,batch,s).toLocaleString('en-GB');
      el('resource-note').textContent=kind==='kernel'?'Training pairs only: validation, inference and hyperparameter repeats excluded.':kind==='gradient'?'One update only: unshifted forward pass, validation and later updates excluded.':'Fixed 2 by 2 non-overlapping patches on 28 by 28 images; one setting per patch.';
    }
    const z=value('expectation'),e=value('flip'),v=models.readout(z,e,value('precision-shots'));
    el('expectation-label').textContent=z.toFixed(2);el('flip-label').textContent=`${(100*e).toFixed(0)}%`;
    el('precision-value').textContent=`${v.mean.toFixed(3)} ± ${v.se.toFixed(3)}`;
    el('bias-value').textContent=`Readout bias: ${v.bias.toFixed(3)}. This is a one-standard-error scale, not a guaranteed error interval.`;
  }
  document.querySelectorAll('input,select').forEach(x=>x.addEventListener('input',render));render();
})();
