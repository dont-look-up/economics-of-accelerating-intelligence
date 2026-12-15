"""Generate reproducible figure inputs and manuscript source links."""
import csv
from common import ROOT, mean, close
from months import History
from cycle import lm, predict
from timing import metrics, slope


def write(result, target):
    commands = []

    def emit(label, coordinates):
        values = ' '.join(f'({x:.7f},{y:.7f})' for x,y in coordinates)
        assert values
        commands.append(r'\def' + '\\'+label+'{'+values+'}\n')

    def take(table, **conditions):
        return [r for r in result.values[table]
                if all(str(r[k])==str(v) for k,v in conditions.items())]

    for weight, suffix in [('equal','Equal'), ('payroll','Jobs')]:
        series = take('mo_history',group='strict',weight=weight,series='vacancy',
                      screen='history',plan_year=2025)
        assert len(series)==27 and all(r['n']==11 for r in series)
        emit('vacancy'+suffix,enumerate([r['slope'] for r in series]))
        for sample, code in [('strict','Core'), ('broad','Full')]:
            data = {name: take('ca_transfer_cases',group=sample,screen='all',series='vacancy',
                               weight=weight, model=name) for name in ('history','history_plan')}
            base, both = data.values()
            ids = [r['naics'] for r in base]
            assert ids==[r['naics'] for r in both]
            w = History().base.weight(ids,weight)
            values=[]
            for i in range(51):
                errors = [(1-i/50)*b['residual']+i/50*a['residual'] for b,a in zip(base,both)]
                values.append((i*2,metrics(errors,w)[0]))
            emit('mixture'+code+suffix,values)

    for year, suffix in [(2024,'Early'),(2025,'Late')]:
        data = take('ca_forecast_cells',order='direct',level='sector',forecast='plan',origin=year)
        assert len(data)==16
        emit('forecast'+suffix,[(r['plan'],r['target']) for r in data])

    for weights, suffix, shift in [('equal','Equal',.13),('payroll','Jobs',-.13)]:
        points, segments = [], []
        for k, (window, year) in enumerate([('forward',2024),('forward',2025),
                                            ('acceleration',2024),('acceleration',2025)]):
            [r] = take('ca_slopes',order='direct',group='strict',weight=weights,series='payroll',
                       origin=year,predictor='plan',window=window)
            y=4-k+shift
            points.append((r['slope'],y))
            segments.append([(r['delete_min'],y),(r['delete_max'],y)])
        emit('point'+suffix,points)
        for j,line in enumerate(segments):
            emit('range'+suffix+'ABCD'[j],line)

    h = History()
    ids = h.base.groups['strict']
    levels = {(s,t): mean([h.data[s,f'{t}-{m:02}']['vacancy_pct'] for m in (7,8,9)])
              for s in ids for t in range(2023,2027)}
    x = [h.exposure[s,2025] for s in ids]
    y = [levels[s,2026]-levels[s,2025] for s in ids]
    w = [1.]*len(x)
    ctr = [[1.,levels[s,2024],levels[s,2023]] for s in ids]

    def residuals(v):
        beta = lm(ctr,v,w)
        return [a-predict(row,beta) for a,row in zip(v,ctr)]

    [estimate] = take('ca_projection',group='strict',screen='all',weight='equal',exposure='p25')
    for name,u,v,k in [('Unadjusted',x,y,'raw'),('Adjusted',residuals(x),residuals(y),'partial')]:
        coeff = slope(u,v,w)/10
        close(coeff*10,estimate[k])
        emit('cycle'+name,zip(u,v))
        emit('line'+name,[(t,mean(v)+coeff*(t-mean(u))) for t in (min(u),max(u))])

    for sample, suffix in [('balanced','Panel'),('paired','Paired')]:
        data = take('cn_switches',sample=sample)
        emit('prob'+suffix,[(r['discordant'],r['sign_probability']) for r in data])

    (target/'drawing.tex').write_text(''.join(commands),encoding='utf8')
    with (ROOT/'sources'/'references.tsv').open(encoding='utf8') as f:
        entries=list(csv.DictReader(f,delimiter='\t'))
    sources=[]
    for r in entries:
        url=r['url'].replace('%',r'\%').replace('#',r'\#').replace('&',r'\&')
        sources.append(r'\expandafter\def\csname source'+r['id']+r'\endcsname#1{\href{'+url+'}{#1}}\n')
    (target/'links.tex').write_text(''.join(sources),encoding='utf8')
