"""Optional reconstruction from three public Felten et al. files, Python 3.10+."""
import argparse
from collections import defaultdict
import csv
import hashlib
from pathlib import Path
import struct
import zipfile
import xml.etree.ElementTree as ET
from statistics import mean

HERE = Path(__file__).resolve().parent
DIGEST = {
    'abilities_2020.dta': 'de4a03fc4ba2cace7f80e5334746b0e7035cc776d8da2110117046969da9671a',
    'oes_4dig_naics.zip': '6720fe09a6cf581f2b88867690e25c8c85f016ac3da394f25bc1008284233766',
    'AIOE_DataAppendix.xlsx': 'c123b4c64840aff3568ae6c97256678719b88a74d45b6362dbefb5af34667b95',
}


def inputs(folder):
    files = {}
    for name, sha in DIGEST.items():
        p = folder/name
        if hashlib.sha256(p.read_bytes()).hexdigest() != sha:
            raise ValueError(f'Wrong edition or corrupted file: {name}')
        files[name] = p
    return files


def sheet(z, number):
    strings = [''.join(node.itertext()) for node in ET.fromstring(z.read('xl/sharedStrings.xml'))]
    xml = ET.fromstring(z.read(f'xl/worksheets/sheet{number}.xml'))
    rows = []
    for row in xml.findall('.//{*}row'):
        v = []
        for cell in row.findall('{*}c'):
            x = cell.findtext('{*}v','')
            v.append(strings[int(x)] if cell.get('t')=='s' else x)
        rows.append(v)
    return rows[1:]


def dta(raw, columns):
    """Minimal Stata reader for the two pinned little-endian v118 files only."""
    assert raw.startswith(b'<stata_dta><header><release>118</release><byteorder>LSF</byteorder>')
    def region(tag):
        a = b'<'+tag+b'>'
        return raw[raw.index(a)+len(a):raw.index(b'</'+tag+b'>')]
    def string(b):
        return b.split(b'\x00',1)[0].decode('utf-8')
    types = [x[0] for x in struct.iter_unpack('<H',region(b'variable_types'))]
    names = [string(x[0]) for x in struct.iter_unpack('129s',region(b'varnames'))]
    n = struct.unpack('<Q',region(b'N'))[0]
    assert len(names)==len(types)==len(set(names))
    fmt = {65526:'d',65527:'f',65528:'i',65529:'h',65530:'b'}
    fields = [fmt[t] if t in fmt else f'{t}s' for t in types]
    record = struct.Struct('<'+''.join(fields))
    indices = [names.index(k) for k in columns]
    body = memoryview(raw)[raw.index(b'<data>')+6:raw.index(b'</data>')]
    assert len(body)==n*record.size
    for row in record.iter_unpack(body):
        yield tuple(string(row[i]) if isinstance(row[i],bytes) else row[i] for i in indices)


def normalize(label):
    key = label.lower().replace(' ','').replace('-','')
    # Paper Table 6, p. 21: label differs, definition matches O*NET.
    return 'visualcolordiscrimination' if key=='visualcolordetermination' else key


def skills(path, published):
    with (HERE/'robot_weights.csv').open(encoding='utf-8') as f:
        robots = {normalize(r['ability']): float(r['score']) for r in csv.DictReader(f)}
    assert len(robots)==52
    detail = defaultdict(dict)
    for soc,ability,scale,score in dta(path.read_bytes(), ['onetsoccode','elementname','scaleid','datavalue']):
        key = normalize(ability)
        assert key in robots, key
        assert (key,scale) not in detail[soc]
        detail[soc][key,scale] = round(score, 2)
    by_base = defaultdict(list)
    for soc, scores in detail.items():
        assert len(scores)==104
        w = {k: scores[k,'IM']*scores[k,'LV'] for k in robots}
        assert sum(w.values()) > 0
        x = sum(robots[k]*w[k] for k in w)
        y = sum(robots[k]*scores[k,'IM'] for k in w)
        by_base[soc[:7]].append((x,sum(w.values()),y/sum(scores[k,'IM'] for k in w)))
    print('O*NET variants, six-digit codes, matched AI codes:', len(detail),len(by_base),
          len(by_base.keys() & published.keys()))
    # Reference ratios use the mean of variant ratios in the robotics paper.
    # Alternate 1 weights variants by the sum of within-variant importance*level.
    # Alternate 2 omits level. Neither variant changes the AI source scores.
    return {code: (mean(x/d for x,d,y in items),
                   sum(x for x,d,y in items)/sum(d for x,d,y in items),
                   mean(y for x,d,y in items)) for code,items in by_base.items()}


def ordered(scores):
    assert len(set(scores.values()))==len(scores)
    return {k:i+1 for i,k in enumerate(sorted(scores,key=scores.get))}


def reconstruct(folder):
    files = inputs(folder)
    with zipfile.ZipFile(files['AIOE_DataAppendix.xlsx']) as z:
        published = sheet(z,2)
        ai = {soc:float(v) for soc,_,v in published}
        benchmark = {k:float(v) for k,_,v in sheet(z,3)}
    assert len(ai)==774
    rob = skills(files['abilities_2020.dta'],ai)
    both = sorted(ai.keys() & rob.keys())
    aids = {soc:(ai[soc],rob[soc][0]) for soc in both}
    spans = [(min(x),max(x)) for x in zip(*aids.values())]
    seen = defaultdict(list)
    for soc,title,_ in published:
        if soc in aids:
            seen[title.casefold()].append(soc)
    with (HERE/'abs.csv').open(encoding='utf-8') as f:
        wanted = {r['code'] for r in csv.DictReader(f) if r['code'].isdigit()}
    with zipfile.ZipFile(files['oes_4dig_naics.zip']) as z:
        raw = z.read('oes_4dig_naics.dta')
    jobs = defaultdict(dict)
    total = {}
    suppressed = defaultdict(int)
    titles = {}
    occ_titles = {}
    for sector,title,soc,role,level,amount in dta(raw,['naics','naics_title','occ_code','occ_title','o_group','tot_emp']):
        label = sector[:4]
        if label not in wanted:
            continue
        assert sector == label+'00', sector
        if level=='total':
            assert label not in total
            total[label] = int(amount)
            titles[label] = title
        if level=='detailed':
            if not amount.isdigit():
                assert amount in ('**','')
                suppressed[label]+=1
            else:
                assert soc not in jobs[label]
                jobs[label][soc] = int(amount)
                assert occ_titles.setdefault(soc,role.casefold())==role.casefold()
    print('ABS codes missing from OES or AI appendix:', sorted(wanted-total.keys()),
          sorted(wanted-benchmark.keys()))
    use = sorted(wanted & total.keys() & benchmark.keys())
    panels, limits, mapped = {}, {}, {}
    proxy = tuple(mean(x) for x in zip(aids['15-1132'],aids['15-1133']))
    for code in use:
        employed = jobs[code]
        shared = sorted(employed.keys() & ai.keys() & rob.keys())
        def calc(values, keys):
            return sum(values[k]*employed[k] for k in keys)/sum(employed[k] for k in keys)
        def robot(which, keys):
            return calc({k:rob[k][which] for k in keys},keys)
        ais = sorted(employed.keys() & ai.keys())
        rs = sorted(employed.keys() & rob.keys())
        linked = {k:aids[k] for k in shared}
        for k in sorted(employed.keys()-aids.keys()):
            name = occ_titles[k]
            if 'all other' not in name and len(seen[name])==1:
                target = seen[name][0]
                mapped[k] = target
                linked[k] = aids[target]
        plus = linked.copy()
        assert '15-1256' not in linked
        if '15-1256' in employed:
            plus['15-1256'] = proxy
        def calc_linked(links,which):
            return calc({k:v[which] for k,v in links.items()},sorted(links))
        panels[code] = {
            'title_oes':titles[code], 'oes_jobs':total[code], 'published_detailed':sum(employed.values()),
            'suppressed_cells':suppressed[code], 'matched_jobs':sum(employed[k] for k in shared),
            'matched_soc':len(shared), 'title_jobs':sum(employed[k] for k in linked),
            'proxy_jobs':sum(employed[k] for k in plus),
            'ai':calc(ai,shared), 'robots':robot(0,shared), 'rob_variant':robot(1,shared),
            'rob_importance':robot(2,shared), 'rob_all_codes':robot(0,rs),
            'ai_all_codes':calc(ai,ais), 'ai_published':benchmark[code],
            'ai_equal_occ':mean(ai[k] for k in shared), 'rob_equal_occ':mean(rob[k][0] for k in shared),
            'ai_title':calc_linked(linked,0), 'rob_title':calc_linked(linked,1),
            'ai_proxy':calc_linked(plus,0), 'rob_proxy':calc_linked(plus,1)}
        p = panels[code]['matched_jobs']/total[code]
        assert 0 < p <= 1
        limits[code] = {}
        for tech,(lo,hi) in zip(('ai','robots'),spans):
            x = panels[code][tech]
            limits[code][tech] = (p*x+(1-p)*lo, p*x+(1-p)*hi)
    print('Title stress matches:', sorted(mapped.items()))
    columns = list(panels[use[0]])
    cut = columns.index('ai')
    ranks = {k:ordered({code:panels[code][k] for code in use}) for k in columns[cut:]}
    print('AI order changes from Appendix B, all codes, common codes:',
          [sum(v!=ranks['ai_published'][k] for k,v in ranks[s].items()) for s in ['ai_all_codes','ai']])
    assert ranks['ai']==ranks['ai_published']
    def below(code,tech):
        return ' '.join(j for j in use if limits[j][tech][1] < limits[code][tech][0])
    cols = ['code']+columns[:cut]+[k+'_rank' for k in ranks]+['ai_forced_below','robots_forced_below']
    return [cols]+[[code]+[panels[code][k] for k in columns[:cut]]+
                    [ranks[k][code] for k in ranks]+[below(code,t) for t in ('ai','robots')] for code in use]


if __name__=='__main__':
    if not __debug__:
        raise RuntimeError('Use Python with assertions enabled.')
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('source',type=Path)
    p.add_argument('output',type=Path)
    args=p.parse_args()
    table=reconstruct(args.source)
    with args.output.open('w',encoding='utf-8',newline='') as f:
        csv.writer(f,lineterminator='\n').writerows(table)
