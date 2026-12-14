const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const script=fs.readFileSync('synthesis/explorer.html','utf8').split('<script>')[1].split('</script>')[0];
const elements={p:{value:10},b:{value:40},t:{value:60}};
const env={document:{getElementById(id){return elements[id]??={}}}};
vm.runInNewContext(script,env);
assert.ok(elements.interpretation.textContent.includes('gegenteiligen'));
for(const row of fs.readFileSync('studies/wp03-speed/synthetic_focus.csv','utf8').trim().split('\n').slice(1)){
 const [b,fp,sp,fw,sw]=row.split(',').map(Number);
 for(const [n,peak,w] of [[12,fp,fw],[60,sp,sw]]){
  const r=env.path(n,.1,b);
  assert.ok(Math.abs(r.peak-peak)<1e-9 && Math.abs(r.total-10*w)<1e-8);
 }
}
console.log('Explorer matches ten Python paths');
