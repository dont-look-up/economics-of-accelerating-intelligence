from sketch import *

def upper(v,dec=1):
    pts=[]
    prev=-1e9
    for x,y,seq in sorted(v,reverse=True):
        if y<=prev: continue
        prev=y
        while len(pts)>=2:
            a,b,_=pts[-2]; c,d,_=pts[-1]
            if (x-a)*(d-b)>(y-b)*(c-a)+1e-12:
                pts.pop()
            else:break
        pts.append((x,y,seq))
    return pts
def hull(v,sgn=1):
    pts=[]
    prev=-1.e9
    for x,y,seq in sorted([(sgn*x,sgn*y,path) for x,y,path in v],reverse=True):
        if y<=prev: continue
        prev=y
        while len(pts)>=2:
            a,b,_=pts[-2]; c,d,_=pts[-1]
            if (x-a)*(d-b)>(y-b)*(c-a)+1e-14:
                pts.pop()
            else:break
        pts.append((x,y,seq))
    return [(x*sgn,y*sgn,path) for x,y,path in pts]
def choices(row,b,broad):
    if broad: p=itertools.product((-1,1),repeat=2)
    else:p=zip((-1,0,1),(-1,0,1))
    return [(matrix(row,b*c,b*d), (c,d)) for c,d in p]
def move(v,row,b,broad,a,sgn):
    return hull([(*advance(m,a,x,y),path+(ctrl,)) for m,ctrl in choices(row,b,broad)
                                       for x,y,path in v],sgn)
def detail(i,b,broad):
    data=C[i:i+60]; h=f=[(0,0,())]
    pre=0; n=1
    for t in range(24):
        pre=max(pre,max(x+y+1 for x,y,p in h))
        h=move(h,data[t],b,broad,1,1); n=max(n,len(h))
    low=0
    for t in range(24,36):
        low=max(low,min(x+y+1 for x,y,p in f))
        if t<35:f=move(f,data[t],b,broad,1,-1)
        n=max(n,len(f))
    common=pre/low
    high=max(x+y for x,y,p in h)
    return common,i,pre,high,low,n,len(h),len(f),max(sum(1 for a,b in p if a<1) for x,y,p in f),min(x+y+1 for x,y,p in f)
if __name__=="__main__":
    for b,broad in ((.62,True),(.8,False)):
        cases=sorted(detail(i,b,broad) for i in range(251))
        print(b,broad,max(cases),sum(x[3]>=4*x[4] for x in cases),max(x[3]/x[4] for x in cases),max(x[5] for x in cases),max(x[6] for x in cases),max(x[7] for x in cases),max(x[8] for x in cases))
