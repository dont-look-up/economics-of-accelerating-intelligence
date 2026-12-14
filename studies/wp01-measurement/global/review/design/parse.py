from pathlib import Path
import zipfile,xml.etree.ElementTree as ET
import csv,sys
BASE=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parents[2]
UP=Path(sys.argv[2]) if len(sys.argv)>2 else BASE/'build/upstream'
def read(table):
    with (BASE/'data'/table).open() as f:return list(csv.DictReader(f))

def wb(key):
    with zipfile.ZipFile(UP/('eu_'+key+'.xlsx')) as z:
        lookup={s.get('Id'):s.get('Target') for s in ET.fromstring(z.read('xl/_rels/workbook.xml.rels'))}
        texts=[''.join(t.text or '' for t in s.iterfind('.//{*}t')) for s in ET.fromstring(z.read('xl/sharedStrings.xml'))]
        sheets={}
        for s in ET.fromstring(z.read('xl/workbook.xml')).findall('.//{*}sheet'):
            file=lookup[next(v for k,v in s.items() if k.endswith('}id'))]
            xml=ET.fromstring(z.read('xl/'+file))
            cells={}
            for c in xml.iterfind('.//{*}c'):
                val=c.findtext('{*}v')
                if val:cells[c.attrib['r']]=texts[int(val)] if c.get('t')=='s' else val
            sheets[s.get('name')]=cells
        return sheets

if __name__=='__main__':
    import collections
    for key in ['firms','persons']:
        for name,c in wb(key).items():
            print(key,name, list(c.items())[:3].__str__()[:180])
    data=read('frame.csv')
    print(collections.Counter(d['status'] for d in data))
    for g in sorted(set(d['repeated'] for d in data)):
        if g:print(g,[(d['code'],d['age'],d['status']) for d in data if d['repeated']==g])
