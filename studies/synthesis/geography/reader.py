"""Emit one entirely offline scenario page. All endpoints are exact fractions."""
import json
from html import escape
from common import BASE, RESULTS, F, compare, dec, index, read, require
from certify import document
from exhibits import outcomes


def payload():
    bounds = outcomes()
    cases = {
        'partition': ('26 · Core totals', 'The core uses regions and the large-country subtractions, with rounding.'),
        'clubs': ('43 · International groups', 'Broader regions and international groups supplement the core.'),
        'regional': ('76 · Regions and incomes', 'Income splits within regions supplement the core without political memberships.'),
        'qualified': ('84 · Joint reconstruction', 'The paper combines income splits and group memberships inferred after the first analysis.')}
    piv= document('pivots')
    out={}
    for key,(name,caution) in cases.items():
        main = document(key)['cases']['0']
        out[key] = dict(name=name,caution=caution)
        for mask in ('AXTU','strict'):
            endpoints=[main[mask+'_'+side]['x'] for side in ('lo','hi')] if mask+'_lo' in main else [
                piv[key][mask+str(d)][0] for d in (-1,1)]
            for value,record in zip(endpoints,bounds[key,mask]):
                require(dec(100*F(value))==record['formal_share'],'reader endpoint mismatch')
            out[key][mask]=endpoints
    dates = {}
    for label,title in [('since'+str(y),str(y)+' onward') for y in range(2019,2025)]+[
            ('age_removed','Removed by the cutoff'),
            ('positive','Positive entries only'),('positive22','Positive since 2022')]:
        rows = bounds['qualified',label]
        n = int(rows[0]['n'])
        pair = [piv['qualified'][label+str(d)][0] for d in (-1,1)] if n else []
        for value,record in zip(pair,rows):
            require(dec(100*F(value))==record['formal_share'],'date endpoint mismatch')
        dates[label]=dict(label=title,n=n,bounds=pair)
    return dict(systems=out,dates=dates)


def page():
    data=payload()
    summary,results,labels,options,dates=[],[],[],[],[]
    coverage=index(read(RESULTS/'coverage.csv'),'mask')
    frame=index(read(RESULTS/'frame.csv'))
    for mask,ident,title,flag in [('AXTU','main','2019–24 records','main'),
                                  ('strict','recent','2022–24 records','strict')]:
        rec=coverage[mask]
        count=rec['labels']
        fields=[('population','Residents'),('employment','Workers'),('gdp','GDP')]
        values=''.join('<div><strong>'+dec(rec[k+'_world'],2)+'%</strong><span class="sub">'+v+'</span></div>'
                       for k,v in fields)
        heading=title+' · '+count+' places'
        summary.append('<div class="fact"><h3>'+heading+'</h3><div class="metrics">'+values+'</div></div>')
        metrics=[('share','Formal share of losses'),('reach','Reach gap'),('formal','Formal relief'),('portable','Portable relief')]
        entries=''.join(f'<div><dt>{name}</dt><dd id="{ident}-{k}"></dd></div>' for k,name in metrics)
        results.append(f"""<article>
<h3>{heading}</h3>
<p id="{ident}-lead" class="result"></p>
<p id="{ident}-gap" class="gap"></p>
<div class="track" aria-hidden="true"><div class="interval" id="{ident}-interval"></div></div>
<div class="axis" aria-hidden="true"><span id="{ident}-low"></span><span>0</span><span id="{ident}-high"></span></div>
<p class="sub" id="{ident}-size"></p>
<dl>{entries}</dl>
</article>""")
        names=[escape(r['name']) for key,r in frame.items() if r[flag]=='1']
        require(len(names)==int(count),'name coverage')
        labels.append('<p class="sub"><strong>'+heading+'</strong> · '+' · '.join(sorted(names))+'</p>')
    for key,row in data['systems'].items():
        selected=' selected' if key=='qualified' else ''
        options.append(f'<option value="{key}"{selected}>'+row['name']+'</option>')
    for key,row in data['dates'].items():
        cells=''.join(f'<td id="{key}-{field}"></td>' for field in ('reach','relief','direction')) if row['n'] else '<td>—</td><td>—</td><td>No sample</td>'
        dates.append('<tr><th scope="row">'+row['label']+'</th><td>'+str(row['n'])+'</td>'+cells+'</tr>')
    txt=(BASE/'reader.template.html').read_text(encoding='utf8')
    for tag,val in [('FACTS',''.join(summary)),('NAMES',''.join(labels)),('RESULTS',''.join(results)),
                    ('OPTIONS',''.join(options)),('DATES',''.join(dates)),
                    ('DATA',json.dumps(data,sort_keys=True,separators=(',',':')).replace('<',r'\u003c')),
                    ('SCRIPT',(BASE/'scenario.cjs').read_text(encoding='utf8'))]:
        marker='@@'+tag+'@@'
        require(txt.count(marker)==1,'template marker '+marker)
        txt=txt.replace(marker,val)
    require('@@' not in txt,'unfilled reader component')
    return txt.encode('utf8')


if __name__=='__main__':
    import argparse
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--write',action='store_true')
    compare(BASE/'scenarios.html',page(),p.parse_args().write)
