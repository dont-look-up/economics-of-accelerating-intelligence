from checks import F, HERE, encode, verify
from itertools import product
import csv


def rows(base,name,keys):
    with (base/(name+".csv")).open(newline="",encoding="utf-8") as stream:
        for r in csv.DictReader(stream):
            yield {k:(v if k in keys.split() else F(v) if v else None)
                   for k,v in r.items()}


def mean(xs):
    xs=list(xs)
    return sum(xs)/len(xs)


def table(output,name,labels,data):
    output[name+".csv"]=encode(labels,data)


def split(u,v,c,d):
    # Difference of percentages u*c/100, v*d/100. Cross-effects shared equally.
    partial=(v-u)*(d+c)/200
    other=(d-c)*(v+u)/200
    delta=(v*d-u*c)/100
    verify(delta==partial+other,"Midpoint identity")
    return [delta,partial,other]


def hull(items):
    xs=list(items)
    return [min(xs),max(xs)]


def percent_band(x,digits=0):
    r=F(1,2*10**digits)
    return (max(F(0),x-r),min(F(100),x+r))


def change_range(a,b):
    return [b[0]-a[1],b[1]-a[0]]
