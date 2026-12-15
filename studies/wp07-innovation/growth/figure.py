"""Exploratory post-design illustration with the declared parameterization."""
from pathlib import Path
import math
import sys
import vintage

lines = ['year,fixed,uncapped,rate_fixed,rate_uncapped']
a = vintage.solve(vintage.Model(1.25,8,1,2,1))[0]
b = vintage.solve(vintage.Model(1.25,math.inf,1,2,1))[0]
for i in range(48,len(a),4):
    row = (i/48,a[i],b[i],100*math.log(a[i]/a[i-48]),100*math.log(b[i]/b[i-48]))
    lines.append(','.join(f'{v:.10g}' for v in row))
out = Path(__file__).with_name('synthetic_figure.csv')
body = '\n'.join(lines)+'\n'
if sys.argv[1:]==['--write']:
    out.write_text(body)
elif body != out.read_text():
    raise ValueError('figure data mismatch')
print(*[lines[i] for i in (1,49,109,-1)],sep='\n')
