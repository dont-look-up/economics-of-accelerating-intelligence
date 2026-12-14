"""Generate the volume's paired comparison from the exact published simulation."""
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'studies/wp03-speed'))
from speed import simulate


def comparison():
    lines=[r'\begin{tikzpicture}[x=1cm,y=1cm]']
    for k,b in enumerate((-.4,.4)):
        lines.append(r'\begin{scope}[xshift='+str(k*8.15)+'cm]')
        lines.append(r'\node[anchor=west,font=\sffamily\bfseries\small,ink] at (0,4.2) {'+('Slower matching' if k==0 else 'Faster matching')+' when crowded};')
        for y in range(0,9,2):
            lines.append(r'\draw[ink!18] (0.55,'+str(.45*y)+') -- (7.4,'+str(.45*y)+');')
            lines.append(r'\node[font=\scriptsize,ink,anchor=east] at (.55,'+str(.45*y)+') {'+str(y)+r'\%};')
        for t in (0,24,48,72,96):
            lines.append(r'\node[font=\scriptsize,ink] at ('+str(.55+6.85*t/96)+',-.3) {'+str(t)+'};')
        for n,color in [(12,'sea'),(60,'ochre')]:
            x=simulate(n,.1,.1,b,(60-n)//2)
            points=' '.join(f'({.55+6.85*t/96:.4f},{v*45:.5f})' for t,v in enumerate(x[:97]))
            lines.append(r'\draw[very thick,'+color+'] plot coordinates {'+points+'};')
        lines.append(r'\end{scope}')
    lines.append(r'\end{tikzpicture}')
    return '\n'.join(lines)
