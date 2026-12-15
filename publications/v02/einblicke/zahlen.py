"""Recreate plot inputs and check statements in the German interim report."""
import argparse
import csv
import hashlib
from math import fsum
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parent
ST = ROOT.parents[2]/'studies'
SOURCES = {}


def read(path):
    src = ST/path
    SOURCES[path] = hashlib.sha256(src.read_bytes()).hexdigest()
    with src.open(newline='') as file:
        return list(csv.DictReader(file))


def table(folder, name, header, values):
    with (folder/(name+'.dat')).open('w',newline='') as file:
        w = csv.writer(file, delimiter=' ',lineterminator='\n')
        w.writerow(header.split())
        w.writerows(values)


def rebuild(folder):
    folder.mkdir(parents=True, exist_ok=True)
    speed = 'wp03-speed/calendar/results/'
    data = read(speed+'primary.csv')
    assert len(data)==251 and all(float(row['gap_peak'])>0 for row in data)
    assert sum(float(row['gap_wait'])<0 for row in data)==145
    assert sum(float(row['gap_wait'])>0 for row in data)==106
    table(folder,'fenster','i kurz lang',
          ((i,min(0,float(row['gap_wait'])),max(0,float(row['gap_wait'])))
           for i,row in enumerate(data)))
    for date, vals in [('2004-10',(18.39,45.66,10.28,9.65)),('2006-12',(20.40,55.97,11.60,12.31))]:
        row, = (r for r in data if r['start']==date)
        assert tuple(round(float(row[k])*factor,2) for k,factor in
                     zip(['slow_peak','fast_peak','slow_wait','fast_wait'],[100,100,1,1]))==vals
    path = [r for r in read(speed+'paths.csv') if r['start']=='2004-10']
    assert len(path)>=60
    table(folder,'warten','monat lang kurz',
          ((r['index'],100*float(r['slow']),100*float(r['fast'])) for r in path if int(r['index'])<=60))

    source = 'wp03-speed/matching/calculated/challenges/'
    rows = read(source+'staffing.csv')
    def staffing(t):
        r, = (q for q in rows if q['case']=='tech_reference_10_3_10_'+str(t))
        return tuple(round(1000*float(r[k])) for k in ['displaced','diverted','net_reduction'])
    assert staffing(12)==(110,36,146) and staffing(60)==(0,146,146)
    rows = read(source+'access.csv')
    def access(mode):
        r, = (q for q in rows if q['rule']==mode and q['T']=='12')
        return tuple(round(1000*float(r[k])) for k in ['dX','dOrdinary','dW'])
    assert access('rank')==(-129,129,0)
    assert access('contacts')==(-149,53,-95)
    assert access('recruit')==(-162,-4,-166)

    ads = 'wp02-hiring/postings/results/'
    windows = [r for r in read(ads+'windows.csv') if r['series']=='new' and
               r['comparator']=='Installation & Maintenance' and r['weekday']=='all']
    for key, vals in [('main',(-56.3,-39.1,-28.3)), ('2023base',(-29.9,-36.0,9.6)),
                      ('pre',(-10.4,6.2,-15.6))]:
        line, = (r for r in windows if r['window']==key)
        assert tuple(round(float(line[n]),1) for n in
                     ['software_pct','comparator_pct','pct'])==vals
        assert line['n']=='6' and (key=='2023base' or line['negative']=='6')
    markets = {r['market']:r for r in read(ads+'markets.csv') if r['series']=='new'
               and r['comparator']=='Installation & Maintenance' and r['weekday']=='all'
               and r['window']=='main'}
    assert set(markets)==set("AU CA DE FR GB US".split())
    with (folder/'maerkte.tex').open('w') as f:
        for n,k in enumerate("AU CA DE FR GB US".split()):
            d = markets[k]
            names = ['Australien','Kanada','Deutschland','Frankreich','Vereinigtes Königreich','USA']
            vals = [float(d[col]) for col in ('software_pct','comparator_pct','pct')]
            f.write(r'\markt{%d}{%s}{%.7f}{%.7f}{%.7f}'%(n,names[n],*vals)+'\n')

    dist = 'wp04-distribution/income/baseline/'
    values = [r for r in read(dist+'decomposition.csv') if r['order']=='51234']
    assert len(values)==5
    r, = (r for r in read(dist+'rankings.csv') if r['order']=='51234')
    assert [round(float(r[k]),2) for k in ('ranked_pct','individual_pct')]==[13.68,-1.53]
    assert r['losses']=='4' and r['median_slot0']=='3' and r['median_slot1']=='1'
    for r in values:
        assert abs(100*(float(r['real'])/float(r['pre'])-1)-float(r['pct'])) < 1e-6
    assert [round(float(r['pct']),2) for r in values]==[14.88,-2.58,-2.26,-1.53,-1.02]

    countries = set((ROOT/'auswahl.txt').read_text().split())
    assert len(countries)==47
    tx = 'wp05-trade/input-output/results/'
    trade = []
    for yr in (2019,2022):
        nodes = read(tx+'nodes_'+str(yr)+'.csv')
        goals = {(r['year'],int(r['sigma'])):float(r['emp_covered']) for r in read(tx+'scenarios.csv')
                 if r['case']=='main'}
        for sig in (0,1,2,4,8,12):
            entries = [r for r in nodes if int(r['sigma'])==sig and r['emp'] and not r['node'].startswith('ROW_')]
            covered = {r['node'].split('_')[0] for r in entries}
            assert countries.issubset(covered) and len(covered)==68 and len(entries)==204
            get = lambda s:fsum(float(r['emp']) for r in entries if r['node'].split('_')[0] in s)
            all_e, sample, usa = get(covered),get(countries),get({'USA'})
            assert abs(goals[str(yr),sig]-all_e)<1e-8
            trade.append([yr,sig,all_e,sample,usa,all_e-sample])
            if (yr,sig)==(2022,1):
                assert [round(100*x,2) for x in [all_e,sample,all_e-sample]]==[1.89,-5.07,6.96]
                omitted = {k:get({k}) for k in sorted(covered-countries)}
                assert len(omitted)==21 and min(omitted.values())>=0
                assert sample+omitted['CHN']>0>all_e-omitted['CHN']
                assert [round(100*x,2) for x in [omitted['CHN'],sample+omitted['CHN'],
                                                all_e-omitted['CHN']]]==[5.18,.11,-3.29]
            if (yr,sig)==(2019,1):
                assert sample<0 and all_e<0
    table(folder,'handel','jahr sigma alle auswahl usa uebrige',trade)
    meter = read('wp07-innovation/power/results/blocks.csv')
    q, = (r for r in meter if r['id']=='IE25Q4' and r['clock']=='civil')
    annual, = (r for r in meter if r['id']=='IE25' and r['clock']=='civil')
    assert float(annual['slack_mwh'])==221000
    assert float(q['mwh'])-500-int(q['hours'])*900==2400

    metr = read('wp01-measurement/selective/tables/replication.csv')
    assert [round(float(r['recovered'])*100,2) for r in metr
            if r['quantity'] in ('log_transform','cluster_lo','cluster_hi')]==[18.84,1.63,38.96]
    with (folder/'quellen.sha256').open('w') as out:
        for k,v in sorted(SOURCES.items()):
            out.write(f'{v}  ../../../studies/{k}\n')


if __name__=='__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--write', action='store_true')
    args = parser.parse_args()
    if args.write:
        rebuild(ROOT/'daten')
    else:
        with TemporaryDirectory() as d:
            path = Path(d)
            rebuild(path)
            assert {f.name for f in path.iterdir()} == {f.name for f in (ROOT/'daten').iterdir()}
            for f in path.iterdir():
                assert f.read_bytes()==(ROOT/'daten'/f.name).read_bytes(),f
    print('German reading edition. Recomputed comparisons and verified', len(SOURCES), 'source tables.')
