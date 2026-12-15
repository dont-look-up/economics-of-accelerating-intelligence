"""Integer sign certificates for the eta=tau=1, a=1/5 experiment.

Floating point is used only to propose an approximate solution. A positive
slack witness, rational residuals and directed square roots bound the final
signs for the printed input numbers. This does not bound economic uncertainty.
"""
from math import isqrt
from itertools import product
from ledger import check, dot

S = 10**34
BITS = 23
D = 2**BITS
TOP = 12 * D


def up(a, b):
    return -(-a // b)


def mul(x, y):
    v = [a*b for a in x for b in y]
    return min(v)//S, up(max(v), S)


def weighted(x, weights):
    total = sum(weights)
    return (sum(w*a for w,(a,b) in zip(weights,x))//total,
            up(sum(w*b for w,(a,b) in zip(weights,x)), total))


def text(x):
    whole,rest = divmod(abs(x),S)
    return ("-" if x<0 else "") + f"{whole}.{rest:034d}"


class Witness:
    def __init__(self, table):
        self.t = t = table
        self.cols = list(zip(*t.base.Z))
        self.slack = [x-sum(col) for x,col in zip(t.base.X,self.cols)]
        check(t.method == "full" and min(self.slack) > 0 and
              min(map(min, t.base.Z)) >= 0, "positive slack")
        self.b = [t.base.gfcf[j] for j in t.E]
        self.pay = [(w or 0)*1000 for w in t.base.pay]
        self.emp = [(n or 0)*1000000 for n in t.base.emp]
        self.maxerr = 0
        # payroll is in USD100. A fifth of US C26 payroll is an integer here.
        saving = self.pay[t.D]
        check(saving % 5 == 0, "unhandled fractional numerator")
        self.cut = [saving//5 if i == t.D else 0 for i in t.N]
        prices = [(S-b, min(S,S-a)) for a,b in self.solve(self.cut)]
        check(all(0 < lo <= hi <= S for lo,hi in prices), "price")
        self.price = prices
        self.powers = []
        for lo,hi in prices:
            b = [(S*S//hi, up(S*S,lo))]
            for _ in range(BITS):
                u,v = b[-1]
                b.append((isqrt(S*u), isqrt(S*v)+1))
            self.powers.append(b)
        self.end = self.values(TOP)

    def solve(self, totals):
        """Enclose L'*(totals/X), exact integer numerator by node."""
        t = self.t
        X = t.base.X
        coeff = [a/b for a,b in zip(totals,X)]
        guess = [round(S * dot(row,coeff)) for row in t.Lt]
        def residual():
            return [totals[j]*S - X[j]*guess[j] + sum(a*b for a,b in zip(col,guess))
                    for j,col in enumerate(self.cols)]
        for _ in range(2):
            err = [e / y for e,y in zip(residual(),X)]
            guess = [a+round(dot(row,err)) for a,row in zip(guess,t.Lt)]
        radius = max(up(abs(r),w) for r,w in zip(residual(),self.slack))
        check(radius < 10**7, "residual too large for certificate")
        self.maxerr = max(self.maxerr,radius)
        return [(guess[j]-radius,guess[j]+radius) for j in t.E]

    def values(self, k):
        """Outward enclosures of p^(-k/D) at every E source."""
        check(0 <= k <= TOP, "sigma domain")
        m, frac = divmod(k, D)
        bits = [k for k in range(1,BITS+1) if (frac >> (BITS-k)) & 1]
        out = []
        for powers in self.powers:
            p = (S,S)
            for _ in range(m):
                p = mul(p,powers[0])
            for k in bits:
                p = mul(p,powers[k])
            out.append(p)
        return out

    def bounds(self, totals, cut):
        old = self.solve(totals)
        base = weighted(old,self.b)
        new = old if not any(cut) else self.solve([a-b for a,b in zip(totals,cut)])
        co, ds = [], []
        for (u,v),price,last in zip(new,self.price,self.end):
            lo,hi = mul(price,base)
            co.append((u-hi,v-lo))
            low,high = price
            # -ln(p) is between 1-p and (1-p)/p for 0<p<=1.
            ell = (S-high,up((S-low)*S,low))
            ds.append(mul(co[-1],mul(ell,(S,last[1]))))
        dlo,dhi = weighted(ds,self.b)
        check(dlo>0 or dhi<0, "derivative bound inconclusive")
        f0 = weighted(co,self.b)
        last = weighted([mul(a,y) for a,y in zip(co,self.end)],self.b)
        def sign(pair):
            a,b = pair
            check(a>0 or b<0, "sign unresolved")
            return 1 if a>0 else -1
        s0,s1 = sign(f0),sign(last)
        out = [text(x) for x in (*base,*f0,*last,dlo,dhi)]
        if s0 == s1:
            return out + ["positive" if s0>0 else "negative"] + [""]*6
        check((s0<0)==(dlo>0), "incompatible signs")
        l,r = 0,TOP
        fl,fr = f0,last
        while r-l > 1:
            m = (l+r)//2
            fm = weighted([mul(a,y) for a,y in zip(co,self.values(m))],self.b)
            if sign(fm)==s0:
                l,fl = m,fm
            else:
                r,fr = m,fm
        return out + ["up" if s0<0 else "down",l,r,*[text(x) for x in (*fl,*fr)]]

    def cases(self):
        t = self.t
        blocks = dict(USA=t.US, E=[t.D], suppliers=t.US[1:],
                      foreign=[i for i in t.N if i not in t.US], covered=t.N)
        for name,totals in [("pay",self.pay),("emp",self.emp),("va",t.base.va)]:
            for block,idx in blocks.items():
                u = [v if i in idx else 0 for i,v in enumerate(totals)]
                target = self.emp if name=="emp" else self.pay
                check(target[t.D]%5==0, "fractional cut")
                cut = [target[i]//5 if i==t.D and i in idx else 0 for i in t.N]
                yield name,block,self.bounds(u,cut)
        unknown = [i for i in t.N if t.base.pay[i] is None]
        check([t.base.node[i] for i in unknown] == ["ROW_E","ROW_M","ROW_R"], "ROW")
        for bits in product((0,1),repeat=3):
            totals = self.pay[:]
            for i,b in zip(unknown,bits):
                totals[i] = b*t.base.va[i]
            yield "ROW_pay","".join(map(str,bits)),self.bounds(totals,self.cut)
        for i in t.N:
            if t.base.emp[i] is None or t.base.node[i].startswith("MAR_"):
                xrow = [v if i==j else 0 for j,v in enumerate(t.base.X)]
                yield "output", t.base.node[i], self.bounds(xrow,[0]*len(t.N))
        emp67 = [0 if t.base.node[i].startswith("MAR_") else v for i,v in enumerate(self.emp)]
        ncut = [self.emp[i]//5 if i==t.D else 0 for i in t.N]
        yield "emp","ex_MAR",self.bounds(emp67,ncut)


HEADER = ["year","measure","block","base_lo","base_hi","F0_lo","F0_hi","F12_lo","F12_hi",
          "dF_lo","dF_hi","crossing","sigma_lo_ticks","sigma_hi_ticks",
          "left_F_lo","left_F_hi","right_F_lo","right_F_hi"]


def certificate(table):
    w = Witness(table)
    rows = [[table.base.year,m,block,*pair] for m,block,pair in w.cases()]
    return rows,w.maxerr


if __name__=="__main__":
    from ledger import Accounts,Table
    from extract import YEARS
    for year in YEARS:
        rows, err = certificate(Table(Accounts.load(year)))
        print(year, "error radius scaled",err)
        for r in rows:
            if r[1] in ("emp","pay","va"):
                print(*r[:3],r[11],"" if r[12]=="" else r[12]/D)
        missing = [(r[12]/D,r[2]) for r in rows if r[1]=="output" and not r[2].startswith("MAR")]
        print("omitted roots",min(missing),max(missing))
