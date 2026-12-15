"""Render the intervals and tables in the manuscript directly from the result files."""
from common import F, RESULTS, require, read, index, dec


def data(table):
    return read(RESULTS/(table+'.csv'))


def fmt(v,places=2,signed=False):
    if v is None or v=='':
        return r'\textemdash'
    t = dec(v,places)
    return '$'+('+' if signed and F(t)>0 else '')+t+'$'


def label(row):
    return row['selected']+' / '+row['n']


def table(cols,headers,rows,rule=()):
    lines = [r'\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}'+cols+'@{}}',
             r'\toprule',' & '.join(headers)+r' \\',r'\midrule']
    for j,row in enumerate(rows):
        if j in rule:
            lines.append(r'\midrule')
        require(len(row)==len(headers),'column count')
        lines.append(' & '.join(row)+r' \\')
    return '\n'.join(lines+[r'\bottomrule',r'\end{tabular*}'])+'\n'


def band(samples,field,places=2):
    a,b = (row[field] for row in samples)
    if not a:
        return r'\textemdash'
    return (r'$['+dec(a,places)+r',\, '+dec(b,places)+']$' if dec(a,places)!=dec(b,places)
            else fmt(a,places))


def outcomes():
    values = {}
    for row in data('certified')+data('dates'):
        if row['method'] in ('latest','strict'):
            continue
        v = values.setdefault((row['method'],row['sample']),{})
        v[row['endpoint']] = row
    return {key:(v['lo'],v['hi']) for key,v in values.items()}


def chart():
    out = outcomes()
    cases = [
        ('partition','AXTU','47, basic margins','slate'),
        ('qualified','AXTU','47, linked studies','sea'),
        ('qualified','strict','27, recent records','coral'),
        ('qualified','age_removed','20, removed by date','sea'),
        ('qualified','outside','142, outside the 47','coral'),
        ('qualified','all','189, whole model','blue')]
    lines = [r'\begin{tikzpicture}[x=.472cm,y=.58cm,font=\small\sffamily]',
             r'\foreach \x in {-12,-9,-6,-3,0,3,6}{',
             r'  \draw[faint] (\x,-.45)--(\x,5.5);',
             r'  \node[below,text=slate] at (\x,-.48) {$\x$};}',
             r'\draw[ink,line width=.65pt] (0,-.45)--(0,5.5);',
             r'\node[anchor=east,text=slate,font=\footnotesize\sffamily] at (-12.35,5.95) {Reporting group};',
             r'\node[anchor=west,text=coral,font=\footnotesize\sffamily\bfseries] at (-12,5.95) {Portable restores more};',
             r'\node[anchor=east,text=sea,font=\footnotesize\sffamily\bfseries] at (6,5.95) {Formal restores more};',
             r'\node[anchor=east,text=slate,font=\footnotesize\sffamily] at (12.5,5.95) {Difference in points};']
    for y,(method,key,name,color) in enumerate(reversed(cases)):
        a,b = [r['relief_pp'] for r in out[method,key]]
        lines += [
            r'\node[anchor=east,text=ink] at (-12.35,'+str(y)+') {'+name+'};',
            r'\draw['+color+',line width=2pt] ('+a+','+str(y)+')--('+b+','+str(y)+');',
            r'\fill['+color+'] ('+a+','+str(y)+') circle (2.25pt);',
            r'\fill['+color+'] ('+b+','+str(y)+') circle (2.25pt);',
            r'\node[anchor=east,text='+color+'] at (12.5,'+str(y)+') {'+
            (fmt(a,2,True) if dec(a,2)==dec(b,2) else fmt(a,2,True)+' to '+fmt(b,2,True))+'};']
    return '\n'.join(lines+[r'\end{tikzpicture}'])+'\n'


def attribution():
    detail = {(r['gate'],r['mass']):r for r in data('attribution')}
    cols = ['population','employment','gdp']
    rows = []
    for x,name in zip('AXTU',['AI use','Occupations','Production','Benefits']):
        counts = detail[x,'count']
        rows.append([name,fmt(counts['avg_removed'],1),
            fmt(counts['min_removed'],0)+' to '+fmt(counts['max_removed'],0)] +
            [fmt(detail[x,y]['avg_pct_world']) for y in cols])
    return table('lrrrrr',['Requirement','Count','Range','Residents','Workers','GDP'],rows)


def masks():
    cover = index(data('coverage'),'mask')
    rows = []
    for mask, name in [('all','Named frame'),('A','AI use'),('X','Occupational exposure'),
                       ('T','Production and labor'),('U','Benefit records'),('H','Historical windows'),
                       ('AX','Use and exposure'),('AXT','Add production'),('AXTU','Add benefits'),
                       ('AXTUH','Add history'),('strict','Recent, four studies')]:
        r = cover[mask]
        rows.append([name, '-' if mask=='all' else mask, r['labels']]+[
            fmt(r[v+'_world']) for v in ('population','employment','gdp','old')])
    return table('llrrrrr',['Reporting set','Key','Units','Residents','Workers','GDP','Earlier issue'],rows,(1,6,10))


def regions():
    g = {(r['mask'],r['level']):r for r in data('groups') if r['axis'] in ('region','overlap')}
    names = {'USA':'United States','CHN':'China','DEU':'Germany','EU_other':'Other EU members',
             'GBR':'United Kingdom','JPN':'Japan','KOR':'South Korea','IND':'India',
             'SEA':'South-Eastern Asia','LAC':r'Latin America \& Caribbean',
             'SSA':'Sub-Saharan Africa','ME':'Middle East','rest':'Other labels',
             'EU27':'EU27','G7':'G7','ME_wide':'Wider Middle East'}
    rows = []
    for key,name in names.items():
        a,t = (g[k,key] for k in ('AXTU','strict'))
        rows.append([name,label(a),fmt(a['employment_pct'],1),fmt(a['gdp_pct'],1),
                     t['selected'],fmt(t['employment_pct'],1),a['largest_out'] or '---'])
    return table('lrrrrrr',['Area','Kept','Work','GDP','Recent','Work','Largest out'], rows, (8,13))


def profile():
    cuts = [('income','Low, high','Low income','High income'),
            ('income','Lower, upper middle','Lower middle income','Upper middle income'),
            ('informal',r'Informal jobs $\geq 50\%$','half_or_more','under_half'),
            ('age',r'Young, older','young','older'),
            ('services',r'Service exports $\geq 25\%$','quarter_or_more','under_quarter'),
            ('ip','Net IP payer','payer','other'),
            ('stocks','Inward stock larger','inward','outward'),
            ('power',r'Power access below $99\%$','below_99','near_universal'),
            ('benefits',r'Benefit ratio below $10\%$','below_ten','ten_or_more'),
            ('ict',r'ICT exports $\geq 10\%$','ten_or_more','below_ten'),
            ('flow','Net FDI inflow positive','positive','nonpositive'),
            ('outages',r'Outages $\geq 50\%$','half_or_more','under_half'),
            ('injury',r'Injury cover $\geq 50\%$','half_or_more','under_half'),
            ('insurance',r'Insurance $\geq 25\%$','quarter_or_more','under_quarter'),
            ('youthE','Youth job share at least world','world_or_more','below_world')]
    g = {(r['axis'],r['level']):r for r in data('groups') if r['mask']=='AXTU'}
    rows = []
    for k,name,m,n in cuts:
        a,b,u = (g[k,q] for q in (m,n,'?'))
        rows.append([name,label(a),fmt(a['employment_pct'],1),label(b),
                     fmt(b['employment_pct'],1),label(u)])
    return table('lrrrrr',['Split','First','Work','Second','Work','Unknown'], rows, (2,9))


def layers():
    values = outcomes()
    rows = []
    for key,name,n in [('partition','Core restrictions','26'),('clubs','With groupings','43'),
                       ('regional','Regions and incomes','76'),('qualified','Joint reconstruction','84'),
                       ('geographic','Plus two inferred areas','86'),('arithmetic','All, algebraic only','87')]:
        a,b = [values[key,mask] for mask in ('AXTU','strict')]
        rows.append([name,n,band(a,'formal_share'),band(a,'relief_pp'),
                     band(b,'formal_share'),band(b,'relief_pp')])
    return table('lrrrrr',['Restrictions','Rows',r'$x_{47}$',r'$D_{47}$',r'$x_{27}$',r'$D_{27}$'],rows,(3,4))


def dates():
    values = outcomes()
    rows = []
    for key,name in [('since'+str(y),str(y)+' onward') for y in range(2019,2025)]+[
                    ('age_removed','Removed by 2022 cutoff'),
                    ('strict_noIND','Recent without India'),('positive','Positive entries'),
                    ('positive22','Recent positive entries'),('Xwide','Wider occupation file'),
                    ('informal','National informal rate'),('informal24','Rate for 2024 only')]:
        v = values['qualified',key]
        rows.append([name,v[0]['n']]+[band(v,q) for q in ('formal_share','reach_pp','relief_pp')])
    return table('lrrrr',['Reporting requirement','Units','Formal share','Reach gap','Relief gap'],rows,(6,10))


def tolerance():
    rates = {(r['movable'],r['sample'],r['target_pp']):r for r in data('slack')}
    rows=[]
    for typ,chg in [('supplement','Extra 58'),('all','All 84')]:
        for scenario,name in [('AXTU','All 47'),('strict','Recent 27')]:
            a,b = [rates[typ,scenario,p] for p in ('0','1')]
            rows.append([chg,name,fmt(a['minimum_pp'],4),fmt(b['minimum_pp'],4)])
    return table('llrr',['Margins allowed to move','Sample','Tie','One-point boundary'],rows,(2,))


def chain():
    net = {(r['year'],r['outcome'],r['sigma']):r for r in data('network')}
    rows=[]
    for year in ('2019','2022'):
        for s in ('0','1','2','4','8','12'):
            row=[year,s]
            for label,unit in [('emp',1),('pay',1000)]:
                r = net[year,label,s]
                for field in ('US','all_change','selected_change'):
                    text = fmt(F(r[field])*unit,4 if unit==1 else 3)
                    if r['flip']=='1' and field=='selected_change':
                        text = r'\textcolor{coral}{'+text+r'\rlap{$^{\ast}$}}'
                    row.append(text)
            rows.append(row)
    return table('lrrrrrrr',['Year',r'$\sigma$','US work','68 work','47 work','US pay','80 pay','47 pay'],rows,(6,))


def all_tables():
    return {k:v().encode('utf8') for k,v in [('intervals',chart),('gates',masks),('loss',attribution),
             ('regions',regions),('strata',profile),('bounds',layers),('dates',dates),
             ('slack',tolerance),('chain',chain)]}
