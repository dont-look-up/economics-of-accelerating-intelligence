/* Integer ratios for all decisions. Floating point is only for screen coordinates. */
'use strict';
function ratio(n,d=1n) {
  if (d<=0n) throw Error('Positive denominator required');
  return [n,d];
}
function parseRatio(token) {
  if (!/^\d+(\/[1-9]\d*)?$/.test(token)) throw Error('Expected a nonnegative rational');
  const [a,b] = token.split('/').map(BigInt);
  return ratio(a,b);
}
function sub([a,b],[x,y]) { return ratio(a*y-b*x,b*y); }
function min(x,y) { return sub(x,y)[0]<0n ? x : y; }
function number([a,b]) { return Number(a)/Number(b); }
function formatted([a,b],sign=true) {
  const n = ((a<0n?-a:a)*20000n+b)/(2n*b);
  if (!n && a) return a<0n ? '−0.00' : sign ? '+0.00' : '0.00';
  const symbol = a<0n?'−':sign&&a>0n?'+':'';
  return symbol + (n/100n).toString() + '.' + (n%100n).toString().padStart(2,'0');
}
function band(arr,sign=true) {
  const [left,right] = arr.map(r=>formatted(r,sign));
  return left===right?left:left+' to '+right;
}
function preference([lo,hi]) {
  if (lo[0]>0n) return 'Formal leads';
  if (hi[0]<0n) return 'Portable leads';
  if (!lo[0]&&!hi[0]) return 'Equal throughout';
  if (!lo[0]) return 'Formal or equal';
  if (!hi[0]) return 'Portable or equal';
  return 'Either can lead';
}
function assess(endpoints,riskTicks,budgetTicks) {
  if (!Array.isArray(endpoints) || endpoints.length!==2 ||
      !Number.isInteger(riskTicks)||riskTicks<100||riskTicks>900||
      !Number.isInteger(budgetTicks)||budgetTicks<0||budgetTicks>1000) {
    throw Error('Invalid scenario');
  }
  const r = BigInt(riskTicks), b = BigInt(budgetTicks);
  const f = endpoints.map(parseRatio);
  if (sub(f[1],f[0])[0]<0n || f[1][0]>f[1][1]) throw Error('Invalid bound');
  const share = f.map(([x,y])=>ratio(r*x,r*x+300n*(y-x)));
  const formalReach = share.map(([x,y])=>ratio(4n*x,5n*y));
  const portableReach = ratio(1n,2n);
  const formal = formalReach.map(x=>min(x,ratio(b,1050n)));
  const portable = min(portableReach,ratio(b,1200n));
  const reach = formalReach.map(x=>sub(x,portableReach));
  const relief = formal.map(x=>sub(x,portable));
  const material = relief[0][0]*100n>=relief[0][1] || relief[1][0]*100n<=-relief[1][1];
  return {share,formalReach,formal,portable,reach,relief,material};
}
function bind(root) {
  const el = key=>root.getElementById(key);
  const info = JSON.parse(el('inputs').textContent);
  const put = (key,val)=>{el(key).textContent=val;};
  const h = el('rule'), k = el('risk'), b = el('budget');
  function update() {
    const risk=Number(k.value), budget=Number(b.value);
    const run = bounds=>assess(bounds,risk,budget);
    const item=info.systems[h.value];
    const pairs=[run(item.AXTU),run(item.strict)];
    const riskLabel = risk===100?'1/3':(risk/300).toFixed(3);
    const budgetLabel = (budget/1000).toFixed(3);
    put('risk-show',riskLabel+' ×');
    put('budget-show',budgetLabel);
    k.setAttribute('aria-valuetext',riskLabel+' times the informal risk');
    b.setAttribute('aria-valuetext',budgetLabel+' per unit of income lost');
    put('rule-note',item.caution);
    const cap = Math.max(5,Math.ceil(Math.max(...pairs.flatMap(v=>v.relief.map(t=>Math.abs(number(t))*100)))/5)*5);
    pairs.forEach((v,i)=>{
      const box=i?'recent':'main';
      const show=(id,str)=>put(box+'-'+id,str);
      show('lead',preference(v.relief));
      show('gap',band(v.relief)+' pp');
      show('size',v.material?'At least one point throughout.':'A margin of one point is not assured.');
      show('share',band(v.share,false)+'%');
      show('reach',band(v.reach)+' pp');
      show('formal',band(v.formal,false)+'%');
      show('portable',formatted(v.portable,false)+'%');
      show('low','−'+cap+' pp');
      show('high','+'+cap+' pp');
      const x=v.relief.map(v=>50+number(v)*5000/cap);
      const span=el(box+'-interval');
      span.style.left=x[0]+'%';
      span.style.width=(x[1]-x[0])+'%';
    });
    const [a,t]=pairs.map(v=>v.relief);
    const opposite = (a[0][0]>0n && t[1][0]<0n)||(a[1][0]<0n && t[0][0]>0n);
    put('live',opposite ? 'The two reporting windows force opposite rankings.' :
      'These bounds do not force opposite rankings.');
    for (const key of Object.keys(info.dates)) {
      const cell=info.dates[key];
      if (cell.n===0) continue;
      const v=run(cell.bounds);
      put(key+'-relief',band(v.relief));
      put(key+'-reach',band(v.reach));
      put(key+'-direction',preference(v.relief));
    }
  }
  for (const c of [h,k,b]) c.addEventListener('input',update);
  el('baseline').addEventListener('click',()=>{h.value='qualified';k.value=300;b.value=400;update();});
  el('core').addEventListener('click',()=>{h.value='partition';k.value=300;b.value=400;update();});
  el('shift').addEventListener('click',()=>{h.value='qualified';k.value=225;b.value=400;update();});
  update();
}
if (typeof module==='object'&&module.exports) {
  module.exports = {assess,band,preference,number,bind};
} else {
  bind(document);
}
