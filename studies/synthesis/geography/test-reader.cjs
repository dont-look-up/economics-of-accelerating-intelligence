/* Optional Node built-in tests. The main replication uses only Python. */
'use strict';
const {readFileSync}=require('node:fs');
const {join}=require('node:path');
const {test}=require('node:test');
const check=require('node:assert/strict');
const {assess,preference,number,bind}=require('./scenario.cjs');
const get=name=>readFileSync(join(__dirname,name),'utf8');
const html=get('scenarios.html');
const raw=html.split('<script id="inputs" type="application/json">')[1].split('</script>')[0];
const data=JSON.parse(raw);
const piv=JSON.parse(get('certificates/pivots.json'));
const parse=x=>{
  const [p,q=1]=x.split('/').map(Number);
  return p/q;
};
test('The inline script, systems, group counts and links match study inputs',()=>{
  check.equal(html.split('<script>')[1].split('</script>')[0],get('scenario.cjs'));
  check.deepEqual(Object.keys(data.systems).sort(),['clubs','partition','qualified','regional']);
  const coverage=get('results/coverage.csv').trim().split('\n').map(x=>x.split(','));
  for (const tag of ['AXTU','strict']) {
    const row=coverage.find(r=>r[0]===tag);
    for (const j of [4,8,12]) check.ok(html.includes('>'+Number(row[j]).toFixed(2)+'%<'));
  }
  for (const [name,o] of Object.entries(data.systems)) {
    const base=JSON.parse(get('certificates/'+name+'.json')).cases[0];
    check.deepEqual(o.AXTU,[base.AXTU_lo.x,base.AXTU_hi.x]);
    check.deepEqual(o.strict,name==='qualified'?[base.strict_lo.x,base.strict_hi.x]:
      [piv[name]['strict-1'][0],piv[name].strict1[0]]);
  }
  const totals={since2019:47,since2020:45,since2021:41,since2022:27,since2023:1,since2024:0,positive:40,positive22:22,age_removed:20};
  check.deepEqual(Object.keys(data.dates).sort(),Object.keys(totals).sort());
  for (const [key,r] of Object.entries(data.dates)) {
    check.equal(r.n,totals[key]);
    check.deepEqual(r.bounds,r.n===0?[]:[piv.qualified[key+'-1'][0],piv.qualified[key+'1'][0]]);
  }
  check.deepEqual(data.dates.since2019.bounds,data.systems.qualified.AXTU);
  check.deepEqual(data.dates.since2022.bounds,data.systems.qualified.strict);
  for (const m of html.matchAll(/href="([^"]+)"/g)) check.ok(get(m[1]).length);
  check.doesNotMatch(html,/<script\s+src=|<iframe|url\(|fetch\(|XMLHttpRequest/);
});
test('An independent numerical evaluation agrees across every risk setting and a spread of budgets',()=>{
  const pairs=Object.values(data.systems).flatMap(o=>[o.AXTU,o.strict])
      .concat(Object.values(data.dates).filter(v=>v.n).map(v=>v.bounds));
  for (const bounds of pairs) {
    for (let k=100;k<=900;k++) {
      for (const b of [0,10,195,380,399,400,401,425,550,599,600,601,775,1000]) {
        const actual=assess(bounds,k,b);
        for (let j=0;j<=1;j++) {
          const f=parse(bounds[j]), risk=k/300;
          const x=risk*f/((1-f)+risk*f);
          const fa=Math.min(0.8*x,b/1000/1.05);
          const po=Math.min(0.5,b/1000/1.20);
          for (const [target,witness] of [[x,actual.share[j]],[fa,actual.formal[j]],[po,actual.portable],
             [0.8*x-0.50,actual.reach[j]],[fa-po,actual.relief[j]]]) {
            check.ok(Math.abs(target-number(witness))<1e-14);
          }
        }
      }
    }
  }
});
test('Exact decisions, equality, caps, reversed and empty cases',()=>{
  const run=bounds=>assess(bounds,300,400);
  check.equal(preference(run(['5/12','5/12']).relief),'Equal throughout');
  check.equal(preference(run(['5/8','5/8']).reach),'Equal throughout');
  check.equal(preference(run(['0','5/12']).relief),'Portable or equal');
  check.equal(preference(run(['5/12','1']).relief),'Formal or equal');
  check.equal(preference(run(['0','1']).relief),'Either can lead');
  check.equal(preference(run(data.systems.qualified.AXTU).relief),'Formal leads');
  check.equal(preference(run(data.systems.qualified.strict).relief),'Portable leads');
  check.equal(preference(run(data.systems.partition.AXTU).relief),'Either can lead');
  check.equal(preference(run(data.dates.positive.bounds).reach),'Formal leads');
  check.equal(preference(run(data.dates.since2019.bounds).reach),'Portable leads');
  check.equal(preference(assess(['0','1'],300,0).relief),'Equal throughout');
  check.throws(()=>run([]));check.throws(()=>run(['1/0','1']));
  check.throws(()=>run(['1','0']));check.throws(()=>run(['1','2']));
  check.throws(()=>assess(['0','1'],99,0));check.throws(()=>assess(['0','1'],300,1001));
});
test('Reader updates visible statements and dynamic intervals with keyboard-compatible inputs',()=>{
  const nodes={};
  for (const m of html.matchAll(/\bid="([^"]+)"/g)) {
    check.equal(nodes[m[1]],undefined);
    nodes[m[1]]={style:{},setAttribute(a,v){this[a]=v;},addEventListener(name,fn){this[name]=fn;}};
  }
  nodes.inputs.textContent=raw;nodes.rule.value='qualified';nodes.risk.value='300';nodes.budget.value='400';
  bind({getElementById:key=>nodes[key]});
  const text=key=>nodes[key].textContent;
  check.equal(text('main-gap'),'+1.15 to +4.76 pp');
  check.equal(text('recent-gap'),'−12.00 to −2.19 pp');
  check.match(text('live'),/windows force opposite/);
  nodes.core.click();
  check.equal(text('main-lead'),'Either can lead');
  check.equal(text('recent-lead'),'Either can lead');
  check.equal(text('since2022-direction'),'Portable leads');
  nodes.shift.click();
  check.equal(text('main-lead'),'Either can lead');
  check.equal(text('recent-lead'),'Portable leads');
  nodes.risk.value='200'; nodes.risk.input();
  check.equal(text('main-lead'),'Portable leads');
  nodes.budget.value='0';nodes.budget.input();
  check.equal(text('recent-gap'),'0.00 pp');
  nodes.baseline.click();
  for(const name of Object.keys(data.systems)) {
    nodes.rule.value=name;nodes.rule.input();
    for(const k of [100,300,900]) for(const b of [0,400,600,1000]) {
      nodes.risk.value=k; nodes.budget.value=b; nodes.risk.input();
      for(const block of ['recent','main']) {
        const {left,width}=nodes[block+'-interval'].style;
        check.ok(parseFloat(left)>=-1e-8&&parseFloat(width)>=0&&parseFloat(left)+parseFloat(width)<=100.00000001);
      }
    }
  }
});
