"""Generate vector figures from the frozen aggregate tables, using stdlib only."""
from pathlib import Path
import csv
import sys
ROOT = Path(__file__).resolve().parent
LANG = dict(ara='Arabic', nld='Dutch', ita='Italian', tur='Turkish',
            ukr='Ukrainian', vie='Vietnamese')
ENG = dict(pe1='PE1', pe2='PE2')
COL = dict(pe1='sea', pe2='blue')

def rows(path, **kw):
    with (ROOT / (path+'.csv')).open(encoding='utf8', newline='') as f:
        return [r for r in csv.DictReader(f) if all(r[k] == v for k,v in kw.items())]

def one(path, **kw):
    r, = rows(path, **kw)
    return r

def line(x,y,u,v,style='faint'):
    out.append(r'\draw[%s] (%.5f,%.5f) -- (%.5f,%.5f);' % (style,x,y,u,v))

def dot(x,y,color,shape='circle'):
    if shape == 'circle':
        out.append(r'\fill[%s] (%.5f,%.5f) circle (2.25pt);' % (color,x,y))
    else:
        out.append(r'\draw[%s,line width=.8pt,fill=white] (%.5f,%.5f) rectangle (%.5f,%.5f);' %
                   (color,x-.065,y-.065,x+.065,y+.065))

def label(x,y,text,style=''):
    out.append(r'\node[%s] at (%.5f,%.5f) {%s};' % (style,x,y,text))

def start():
    out.append(r'\begin{tikzpicture}[x=1cm,y=1cm,every node/.style={font=\sffamily\footnotesize,text=slate,inner sep=1.8pt}]')

def end():
    out.append(r'\end{tikzpicture}')

def wage():
    start()
    for j,(e,name) in enumerate(ENG.items()):
        def X(x): return 2.5+6.8*j+5.9*x/60
        label(X(0),3.97,r'\textbf{'+name+r'} \quad '+('Google Translate' if not j else 'mBART-50'),'anchor=west,text='+COL[e])
        for tick in range(0,61,10):
            line(X(tick),0,X(tick),3.6)
            label(X(tick),-.31,str(tick))
        for i,(l,n) in enumerate(LANG.items()):
            r = one('tables/timing',sample='B',engine=e,lang=l)
            a,b = X(float(r['printed_release'])), X(float(r['fixed_release']))
            y = 3.3-.6*i
            if not j: label(2.08,y,n,'anchor=east')
            line(a,y,b,y,'slate,line width=.9pt')
            dot(a,y,'coral','square')
            dot(b,y,COL[e])
    end()

def changed():
    start()
    for j,(e,name) in enumerate(ENG.items()):
        def X(x): return 2.5+6.8*j+5.9*x/60
        label(X(0),4.5,r'\textbf{'+name+'}', 'anchor=west,text='+COL[e])
        for tick in range(0,61,10):
            line(X(tick),0,X(tick),4.12)
            label(X(tick),-.3,str(tick))
        for i,(l,n) in enumerate([*LANG.items(),('all','Pooled')]):
            r = one('tables/acceptance',engine=e,group=l)
            a,b = float(r['release_same']), float(r['release_changed'])
            assert -2 < a and b>0
            y = 3.83-.59*i
            if j==0: label(2.08,y,n,'anchor=east')
            line(X(0),y,X(a),y,'coral,line width=7pt')
            line(X(max(a,0)),y,X(max(a,0)+b),y,COL[e]+',line width=7pt')
            if i==5: line(X(0),y-.29,X(60),y-.29,'slate!50')
    end()

def gate():
    start()
    def X(x): return 1.1+x*.133
    def Y(y): return y*.047
    for y in range(0,101,20):
        line(X(0),Y(y),X(100),Y(y))
        label(X(0)-.16,Y(y),str(y),'anchor=east')
    for x in range(0,101,10):
        line(X(x),Y(0),X(x),Y(100))
        label(X(x),-.32,str(x))
    out.append(r'\fill[sea!20] (%.5f,0) rectangle (%.5f,%.5f);' % (X(10),X(100),Y(5)))
    line(X(10),0,X(10),Y(100),'slate,densely dotted')
    line(X(0),Y(5),X(100),Y(5),'sea,densely dashed')
    label(X(0),5.12,'Disagreement among bypassed hours (\\%)','anchor=west')
    label(X(50),-.88,'Share of unaided hours bypassed (\\%)')
    label(X(97),Y(10),'Feasible region below the dashed line, right of 10\\%','anchor=east,text=sea')
    for j,(e,name) in enumerate(ENG.items()):
        pts = {(float(r['coverage']),float(r['mismatch'])) for r in
               rows('tables/curve_'+e,fold='test',loss='same') if r['mismatch']}
        for x,y in sorted(pts):
            dot(X(x),Y(y),COL[e],'square' if j==0 else 'circle')
        x = X(59+13*j)
        dot(x,Y(45),COL[e],'square' if j==0 else 'circle')
        label(x+.18,Y(45),name,'anchor=west,text='+COL[e])
    end()

def panel():
    start()
    def X(x): return 3.6+(x-40)*.177
    for x in range(40,101,10):
        line(X(x),0,X(x),5.23)
        label(X(x),-.3,str(x))
    line(X(95),0,X(95),5.23,'slate,densely dashed')
    for i,(mode,name) in enumerate(zip('NHUS',['No marks','Prior editors','Unsupervised','Supervised'])):
        for j,n in enumerate([2,3]):
            y=4.94-i*1.36-j*.56
            r=one('validation/output/panels',basket='pooled',criterion='problem',**{mode:str(n)},panel=str(n))
            a,b,c=(float(r[k]) for k in ('low_pct','high_pct','iid_pct'))
            label(3.25,y,name+r' $\times$ '+str(n),'anchor=east')
            line(X(a),y,X(b),y,'sea,line width=3.3pt')
            dot(X(a),y,'sea');dot(X(b),y,'sea');dot(X(c),y,'coral','square')
    end()

def discount():
    start()
    def X(x): return 1+x*.227
    for j in range(0,9,2):
        line(X(0),.48*j,X(60),.48*j)
        label(X(0)-.12,.48*j,str(j),'anchor=east')
    label(X(0),4.29,'Reported count','anchor=west')
    for t in range(0,61,5): label(X(t),-.35,str(t))
    label(X(30),-.86,'Reduction in price (\\%)')
    for r in rows('data/discounts'):
        if not int(r['companies']):continue
        a,b,c=map(float,(r['bottom_percent'],r['top_percent'],r['companies']))
        out.append(r'\fill[blue!75] (%.5f,0) rectangle (%.5f,%.5f);'%(X(a)+.022,X(b)-.022,.48*c))
    for i,l in enumerate(('ara','vie')):
        v=float(one('tables/tariff',group=l,service='TP',statistic='median',percentile='p50',sample='B')['maximum_pct'])
        line(X(v),0,X(v),3.65-.66*i,'coral,line width=.85pt')
        line(X(v),3.65-.66*i,X(8),3.65-.66*i,'coral,line width=.85pt')
        label(X(8.2),3.65-.66*i,LANG[l]+' %.2f\\%%'%v,'anchor=west,text=coral')
    end()

def run(dest):
    global out
    dest.mkdir(parents=True,exist_ok=True)
    for chart in (wage,changed,gate,panel,discount):
        out = ['% Generated by graphics.py from the numerical archive.']
        chart()
        (dest/(chart.__name__+'.tex')).write_text('\n'.join(out)+'\n',encoding='utf8')

if __name__=='__main__':
    run(Path(sys.argv[1]))
