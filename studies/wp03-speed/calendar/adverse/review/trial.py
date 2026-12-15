from support import *

def scan(i,b,broad,branch=False,law=None):
    data=C[i:i+60]; h=[(0,0,())]; hi=0
    for t in range(24):
        hi=max(hi,max(1+x+y for x,y,path in h))
        h=move(h,data[t],b,broad,1,1)
    upper24=max(x+y for x,y,path in h)
    f=(0.,0.); u=(0.,0.); fmins=[]; shifts=[]
    for t in range(24,35):
        row=data[t]
        m=matrix(row,b,b)
        prev=u
        u=advance(m,1,*u)
        if broad: shifts.append(row[3]-prev[0])
        else:
            for c in [-b,0]:
                alt=advance(matrix(row,c,c),1,*prev)
                shifts.extend((alt[0]-u[0],alt[1]-u[1]))
        h=[(*advance(m,0,x,y),p+((1,1),)) for x,y,p in h]
        f=advance(matrix(row,b,-b if broad else b),1,*f)
        fmins.append(1+sum(f))
    d=min(shifts)
    def aft(h,f):
        l=5*(1+sum(f))
        s=[(x+f[0],y+f[1],p) for x,y,p in h]
        best=(l-max(x+y+1 for x,y,p in s),35,max(s,key=lambda r:r[0]+r[1])[2])
        for t in range(35,59):
            s=move(s,data[t],b,broad,1,1)
            v=max(s,key=lambda r:r[0]+r[1])
            best=min(best,(l-1-v[0]-v[1],t+1,v[2]))
        return best
    lower=aft(h,f)
    if branch and broad:
        hh=detail(i,b,True)
        v=[(0,0,())]
        for t in range(24):
            v=move(v,data[t],b,True,1,1)
        def tree(v,f,t):
            if t==35:return aft(v,f)
            return min(tree([(*advance(matrix(data[t],b,c*b),0,x,y),p+((1,c),)) for x,y,p in v],
                advance(matrix(data[t],b,c*b),1,*f),t+1) for c in [-1,1])
        lower=tree(v,(0,0),24)
    return (min(lower[0],5*fmins[-1]-hi,4*fmins[-1]-upper24),i,lower[1],lower[2],hi,upper24,d,max(fmins)-fmins[-1])
def signs(ctrl):
    return ''.join({-1:'-',0:'0',1:'+'}[c] for c in ctrl)
def show(v):
    print(v[0],D[v[1]],v[2],*[signs(l) for l in zip(*v[3])],v[4:])
if __name__=="__main__":
    for b,broad in ((.618,True),(.79129,False)):
        a=sorted(scan(i,b,broad) for i in range(251))
        print(b,broad,len([v for v in a if v[0]<0]),min(v[-2] for v in a),max(v[-1] for v in a))
        for x in a[:6]:show(x)
        print([(D[i],round(x,5)) for _,i,_,_,_,_,x,_ in a if x<0][:8])
    show(scan(244,.618,True,True))
