from parse import read,wb
from decimal import Decimal as D
from itertools import combinations
from math import sqrt
firm,person=wb('firms'),wb('persons')
frame={r['code']:r for r in read('frame.csv')}
eu={r['code']:r for r in read('europe.csv') if r['eu']=='1'}
series={k:{} for k in ['persons','firms','small','medium','large','h1_25','h2_25','income']}
cent=D('.01')
for k,r in eu.items():
    for source,col,fields,row,name in [
        (firm['Figure 2'],'D',['firms'],'firm_row','B'),
        (person['Table 1'],'CDEF',['firms_later','small','medium','large'],'size_row','B'),
        (person['Figure 1 - map'],'B',['persons'],'person_row','A')]:
        assert source[name+r[row]].split(' (')[0]==r['label']
        for c,key in zip(col,fields):
            value=D(source[c+r[row]].split()[0]).quantize(cent)
            assert value==D(r[key]),(k,key,value,r[key])
            if key=='firms_later':
                if value!=D(r['firms']):print('mismatch',k,value,r['firms'])
            else:
                series[key][k]=value
    for v in ['h1_25','h2_25']:
        if frame[k][v]:
            series[v][k]=D(frame[k][v])
    series['income'][k]=D(frame[k]['gdp'])/D(frame[k]['population'])
print('EU totals checked',len(eu),'excluded',sorted(set(eu)-series['h1_25'].keys()))
print('firm break',firm['Figure 2']['B14'],firm['Figure 2']['B44'])
print('size monotonic exceptions',[k for k in eu if not series['small'][k]<series['medium'][k]<series['large'][k]])
print(person['Figure 3 - purposes']['B3'],person['Figure 3 - purposes']['D5'])
for r in read('eu_age.csv'):
    v=D(person['Figure 2 - population groups'][r['user_cell']]).quantize(cent)
    w=D(person['Figure 3 - purposes'][r['work_cell']]).quantize(cent)
    assert (v,w)==(D(r['use']),D(r['work_given_user']))
    print(r['age'],[(v+a)*(w+a)/100 for a in [-cent/2,0,cent/2]])


def sign(x):
    return int(x>0)-int(x<0)


def corr(x,y):
    return sum(a*b for a,b in zip(x,y))/sqrt(sum(a*a for a in x)*sum(b*b for b in y))


def rank(k,keys):
    s=series[k]
    return [sum(sign(s[i]-s[j]) for j in keys) for i in keys]


def stats(a,b,keys):
    keys=sorted(keys)
    x,y,v=[rank(k,keys) for k in (a,b,'income')]
    def remove(z):
        scale=sum(m*n for m,n in zip(z,v))/sum(u*u for u in v)
        return [m-scale*n for m,n in zip(z,v)]
    p,q=[[sign(vec[i]-vec[j]) for i,j in combinations(range(len(keys)),2)] for vec in (x,y)]
    top=lambda k:set(sorted(keys,key=lambda i:(-series[k][i],i))[:len(keys)//4])
    return len(keys),corr(x,y),corr(p,q),sum(i*j<0 for i,j in zip(p,q)),p.count(0),q.count(0),len(top(a)&top(b)),corr(remove(x),remove(y))

for label,keys in [('EU27',set(eu)),('EU22',set(series['h1_25'])),('EU21',set(series['h1_25'])-{'NLD'})]:
    cols=['persons','firms','small','medium','large'] if label=='EU27' else ['persons','firms','h1_25','h2_25']
    for a,b in combinations(cols,2):
        v=stats(a,b,keys)
        vals=[stats(a,b,keys-{k})[1] for k in keys]
        print(label,a,b,*[round(x,9) for x in (*v,min(vals),max(vals))])
