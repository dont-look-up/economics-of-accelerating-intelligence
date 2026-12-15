"""Read-only, independent checks. Python 3.10+, original files preserved."""
from bisect import bisect_left
import csv
import hashlib
from math import expm1, isclose, log
from pathlib import Path
import re
import subprocess
import sys


BASE=Path(__file__).resolve().parent


def historical_source():
    """Restore the one end-of-line TeX comment marker added for transport."""
    lines=(BASE/'archive'/'paper.tex').read_bytes().splitlines(keepends=True)
    if not lines[79].endswith(b' %\n'):
        raise ValueError('unexpected archived source')
    lines[79]=lines[79][:-2]+b'\n'
    return b''.join(lines)


def prior_files():
    total=0
    for name in ('archive/SHA256SUMS','archive/EXTRA.sha256',
                 'EXTENSION.sha256','FINANCE.sha256','TIMING.sha256'):
        for item in (BASE/name).read_text().splitlines():
            digest,file=item.split()
            path=(BASE/'archive'/file if file in ('paper.tex','DE.md') else BASE/file)
            body=historical_source() if file=='paper.tex' else path.read_bytes()
            if hashlib.sha256(body).hexdigest()!=digest:
                raise ValueError(f'inherited file changed: {file}')
            total+=1
    if total!=20:
        raise ValueError('unexpected inventory')
    return total


def review():
    if not __debug__:
        raise RuntimeError('use a standard Python build without -O')
    body=subprocess.run([sys.executable,'-B','review/cross.py','.'],cwd=BASE,
                        check=True,capture_output=True,text=True).stdout
    previous=(BASE/'review'/'checks.txt').read_text()
    # Numerical equality with allowances for platform math libraries.
    pattern=r'(?<![A-Za-z])[-+]?\d+(?:\.\d*)?(?:e[-+]?\d+)?'
    if re.sub(pattern,'#',body)!=re.sub(pattern,'#',previous):
        raise ValueError('referee output format changed')
    for v,w in zip(re.findall(pattern,body),re.findall(pattern,previous),strict=True):
        if not isclose(float(v),float(w),rel_tol=1e-9,abs_tol=1e-10):
            raise ValueError(f'referee output changed {v} vs {w}')
    return body


def finance_bounds(beta,rho,n=4096,T=40):
    """Endpoint envelopes for expenditure extension. No solver imports.
    x is monotone. A frozen B maps K monotonically into its next value.
    Its stationary value increases with B for beta between zero and one.
    """
    if not (0<=beta<=1 and rho>=0 and n>=1 and T>=25):
        raise ValueError('invalid enclosure request')
    def path(side):
        x,K=[1.],1.
        for i in range(T*n):
            B=x[max(0,i+side-2*n)]**1.25
            a=B**(-beta)
            stationary=(a*B+rho)/(a+rho)
            next_K=K+(stationary-K)*(-expm1(-(a+rho)/n))
            P=.4*x[max(0,i+side-n)]**1.5
            x.append(x[-1]+min(P,.2*(next_K if side else K))/n)
            K=next_K
            if i+1==25*n:
                K25=K
        return x,K25
    lower,klo=path(0)
    upper,khi=path(1)
    lo,hi=lower[25*n],upper[25*n]
    row=dict(beta=beta,rho=rho,lower_x=lo,upper_x=hi,lower_K=klo,upper_K=khi,
             width_log=log(hi/lo))
    for t in (0,5,10,20):
        # Just before the upper path reaches twice the lower origin, the true
        # crossing cannot have happened. The reverse pair gives the latest date.
        left=bisect_left(upper,2*lower[t*n])
        right=bisect_left(lower,2*upper[t*n])
        if left==0 or right>=len(lower) or left>right:
            raise ArithmeticError('unbracketed first passage')
        row[f'lower_H{t}']=(left-1)/n-t
        row[f'upper_H{t}']=right/n-t
    return row


def compare(path,body):
    """Allow negligible numerical variation in CSVs. TeX and metadata match exactly."""
    old=path.read_text()
    if old==body:
        return
    if path.suffix!='.csv' or path.name in ('synthetic_local.csv','synthetic_logplot.csv','synthetic_detection.csv'):
        raise ValueError(f'{path.name} stale')
    for row,(a,b) in enumerate(zip(csv.reader(old.splitlines()),csv.reader(body.splitlines()),strict=True)):
        for v,w in zip(a,b,strict=True):
            if v==w:
                continue
            if not isclose(float(v),float(w),rel_tol=1e-10,abs_tol=1e-13):
                raise ValueError(f'{path.name} row {row}: {v} vs {w}')
