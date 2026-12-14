"""Independent audit of WP01-G, executed from upstream originals only."""
from pathlib import Path
import csv, io, math, sys, zipfile
base=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[1]/'upstream'
def read(name,enc='utf-8'):
    with (base/(name+'.csv')).open(encoding=enc) as f:
        return list(csv.reader(f))[1:]
def keyed(it):
    v={}
    for k,item in it:
        assert k not in v
        v[k]=item
    return v
def wdi(key):return keyed((c,float(v)) for n,c,y,v in read(key) if y=='2024')
p,g=wdi('population'),wdi('gdp')
emp=keyed((r[0] if r[2]=='country' else 'WLD',float(r[6])*1000) for r in read('employment') if r[2] in ('country','world') and r[3:6]==['2024','total','total'])
with zipfile.ZipFile(base/'age.zip') as archive:
    agefile,=[x for x in archive.namelist() if x.startswith('API_')]
    reader=csv.reader(io.StringIO(archive.read(agefile).decode('utf-8-sig')))
    for row in reader:
        if row and row[0]=='Country Name':break
    col=row.index('2024')
    age=keyed((r[1],int(r[col])) for r in reader if r and r[col])
xwalk={n:c for n,c,*_ in read('population')}
xwalk.update({'Somalia':'SOM','Vietnam':'VNM',"Cote D'Ivoire":'CIV','Iran':'IRN','Congo (DRC)':'COD','Laos':'LAO','Slovakia':'SVK','South Korea':'KOR','Czech Republic':'CZE','Russia':'RUS','Egypt':'EGY','Venezuela':'VEN','Syria':'SYR','Congo':'COG','Gambia':'GMB','Kyrgyzstan':'KGZ','Taiwan':'TWN','French Guiana':'GUF','Bosnia And Herzegovina':'BIH','Türkiye':'TUR'})
def ms(q):
    return keyed((xwalk[n],[float(r.strip('%')) for r in v]) for n,*v in read('ms26q'+q,'mac_roman'))
y=ms('2')
prev=ms('1')
print("release differences",set(prev)^set(y),[(c,y[c],prev[c]) for c in y.keys()&prev.keys() if y[c][:3]!=prev[c]][:8])
assert all(0<min(v)<=max(v)<100 and len(v)==4 for v in y.values())
frame=sorted(y.keys() & g.keys() & p.keys(),key=lambda c:(g[c]/p[c],c))
print("N",len(frame),"excluded",y.keys()-set(frame),"missing emp/age",set(frame)-emp.keys(),set(frame)-age.keys())
one=dict.fromkeys(frame,1)
for w in (g,p,age,emp):print('coverage',sum(w[c] for c in frame if c in w)/w['WLD'])
def tails(k):
    n=len(frame)//k
    return frame[:n],frame[-n:]
L,H=tails(4)
print(L,H)
def means(ids,w,base,drop):
    ok=[c for c in ids if c in w and c not in drop]
    m=sum(w[c] for c in ok)
    return [sum(w[c]*y[c][t] for c in ok)/m for t in (base,3)]
def contrast(w=one,t=tails(4),base=2,drop=(),verbose=False):
    (l0,l1),(h0,h1)=[means(ids,w,base,drop) for ids in t]
    a=h1-l1-h0+l0
    b=math.log((h1/l1)/(h0/l0))
    if verbose:
        print('low high',l0,l1,h0,h1,'absolute',a,'log',b,'zero bounds',abs(a)/4,abs(h1*l0-h0*l1)/(l0+l1+h0+h1))
    return a,b
for w in (one,p,age,emp):
    contrast(w,verbose=True)
    for j in (0,1):
        v=[(contrast(w,drop=[c])[j],c) for c in L+H if c in w]
        print('loo',min(v),max(v))
for k in (3,2):print('bins',k,contrast(t=tails(k)))
for k in (0,1):print('baseline',k,contrast(base=k))
print('drop powers',contrast(drop='USA CHN IND DEU'.split()))
for c in sorted(frame,key=p.get,reverse=True)[:5]:print(c,contrast(p,drop=[c]))
print('strict',contrast(drop=set(frame)-(age.keys()&emp.keys())))
for w in (one,p,age,emp):
    print('strict',contrast(w,drop=set(frame)-(age.keys()&emp.keys())))
for ids,n in ((L,35),(H,-35)):
    c=frame[n if ids==L else n-1]
    d=ids[-1] if ids==L else ids[0]
    print('neighbors',c,g[c]/p[c],d,g[d]/p[d])
    arr=[c if x==d else x for x in ids]
    print('swap',contrast(t=(arr,H) if ids==L else (L,arr)))
print("min",min(min(y[c]) for c in L+H))
print("omissions",[(x,x in p,x in g) for x in y.keys()-set(frame)])
print('nonrandom coverage of selected tails',*[sum(w[c] for c in L+H if c in w)/w['WLD'] for w in (p,g,age,emp)])
for w in (one,p,age,emp):
    print("mixed-rounding ratio",end=" ")
    (a,b),(c,d)=[means(j,w,2,()) for j in (L,H)]
    for err in (0,.005,.05):
        print(math.log((d-.05)*(a-err)/(c+err)/(b+.05)),end=' ')
    print()
assert len(frame)==141 and len(L)==len(H)==35 and y=={k:prev[k]+[v[-1]] for k,v in y.items()}
assert {k:v[:-1] for k,v in y.items()}==prev
assert all(abs(10*z-round(10*z))<1e-8 for values in y.values() for z in values)
assert set(frame)-emp.keys()=={'AFG','SDN','LBN','CAF','UKR'}
for w,expected in [(one,(1.011428571429,.002007254981)),(p,(1.248253155347,.007474268769)),(age,(1.254986352761,.007497373838)),(emp,(1.275868249345,.008738091717))]:
    assert all(abs(u-v)<1e-10 for u,v in zip(contrast(w),expected))
(a,b),(c,d)=[means(j,one,2,()) for j in (L,H)]
print('constant offset bound',abs(d*a-c*b)/(b-a+d-c))
print('drift bound absolute',contrast()[0]/2)
print('absolute ranges',[(err,contrast()[0]-4*err,contrast()[0]+4*err) for err in (.05,.25,.5,1)])
print('ratios',c/a,d/b)
for k in range(1,8):
    swaps=[]
    for i in [0,1]:
        count=len(L)
        t=(frame[:count-k]+frame[count:count+k],H) if i==0 else (L,frame[-count-k:-count]+H[k:])
        swaps.append(contrast(t=t))
    print('block exchange',k,swaps)
