"""Render the public contents and citation ledger from the JSON-compatible YAML index."""
from pathlib import Path
from hashlib import sha256
from argparse import ArgumentParser
import json
import re

ROOT=Path(__file__).resolve().parents[2]
C=json.loads((ROOT/'series/catalog.yml').read_text(encoding='utf8'))
REPO=C['repository']
PREV=C['edition_01']
FAMILIES={
    'WP01':'Measuring automation',
    'WP02':'Recruitment and entry',
    'WP03':'Displacement and adaptation',
    'WP04':'Household purchasing power',
    'WP05':'Trade, ownership and migration',
    'WP06':'Fiscal capacity and financial stability',
    'WP07':'Innovation and physical constraints',
    'WP08':'Institutions, protection and participation',
    'SYN':'Cross-study synthesis',
}


def h(path):
    return sha256(path.read_bytes()).hexdigest()


def check():
    seen=set()
    for v in C['records']:
        name=v['id']
        if name in seen or name.split('-')[0] not in FAMILIES:
            raise ValueError(name)
        seen.add(name)
        folder=ROOT/v['folder']
        if not folder.is_relative_to(ROOT) or not folder.is_dir():
            raise ValueError(v['folder'])
        for elt in ('review','design','evidence','entry','german','tex','publication'):
            path=v[elt]
            if path and (not (folder/path).exists() or not (folder/path).resolve().is_relative_to(ROOT)):
                raise ValueError((name,path))
        if h(folder/v['design'])!=v['design_sha256']:
            raise ValueError('changed design '+name)
        if v['publication'] and h(folder/v['publication'])!=v['pdf_sha256']:
            raise ValueError('changed paper '+name)
        if not v['publication'] and v.get('pdf_sha256'):
            model = (folder/'paper.sha256').read_text().split()
            if model != [v['pdf_sha256'],'build/paper.pdf']:
                raise ValueError('reference build '+name)
        if not re.fullmatch('[0-9a-f]{40}',v['file_commit']):
            raise ValueError('invalid public snapshot '+name)
        for d in v['code_dependencies']:
            if not (ROOT/d).exists():
                raise ValueError(d)
    for v in C['records']:
        if set(v['related'])-seen-{'research-design'}:
            raise ValueError('related records '+v['id'])
    print('Checked',len(seen),'records from catalog')


def grouped():
    for family,title in FAMILIES.items():
        rows=[r for r in C['records'] if r['id'].split('-')[0]==family]
        if rows:
            yield family,title,rows


def front():
    txt=(ROOT/'series/v02/intro.md.in').read_text(encoding='utf8')
    groups=[]
    for group,title,items in grouped():
        lines=['### '+group+' · '+title,'',
               '| Question and record | Scope | Finding and limitation | Read |',
               '|---|---|---|---|']
        for s in items:
            p=s['folder']+'/'
            links=[]
            if s['publication']:
                links.append('[PDF]('+p+s['publication']+')')
            elif s['tex']:
                links.append('[LaTeX]('+p+s['tex']+')')
            else:
                links.append('[Analysis]('+p+s['entry']+')')
            links.append('[DE]('+p+s['german']+')')
            links.append('[Evidence]('+p+s['evidence']+')')
            lines.append('| ['+s['id']+']('+p+s['entry']+') · '+s['question']+' | '+s['scope']+
                         ' | '+s['finding']+' | '+' · '.join(links)+' |')
        groups.append('\n'.join(lines))
    return txt.replace('{{contents}}','\n\n'.join(groups))


def cite():
    out=['# Versioned chapters','',
         'These records belong to eight working-paper questions and their synthesis. A record can be an appendix, a replication or a separate empirical application. Counts of records are not counts of independent discoveries. The linked commits pin the published files. The commit date is a publication record and can be later than the underlying analysis.','',
         'For citation give the series title, chapter identifier and title, draft, precise path or table and the permanent link. Use the original providers for source data. The repository name identifies the host. There is no assertion of individual or institutional authorship, external review or endorsement.','',
         'To verify an individual record from the root, give its ID to the [runner](run.py). The [catalog](../catalog.yml) also provides SHA-256 values and compares documents with their recorded versions. An initial design bundled with finished results is not evidence of advance public registration.','',
         '    python3 -B series/v02/run.py WP03-C-H1','']
    for group,title,rows in grouped():
        out.extend(['## '+group+' · '+title,''])
        for r in rows:
            p='../../'+r['folder']+'/'
            locked=REPO+'/tree/'+r['file_commit']+'/'+r['folder']
            files=[('Design','design'),('Review','review'),('Evidence','evidence'),
                   ('LaTeX','tex'),('PDF','publication'),('Deutsch','german')]
            out.extend(['### '+r['id']+' · '+r['question'],'',
                        r['method']+'. '+r['scope']+'. Status as of '+C['as_of_utc']+' · '+r['status']+'.','',
                        ' · '.join('['+n+']('+p+r[f]+')' for n,f in files if r[f])+
                        ' · [Frozen record '+r['file_commit'][:9]+']('+locked+')',''])
    out.extend(['[Initial collection 0.1]('+REPO+'/tree/'+PREV+') · [Restore from this checkout](../../archive/0.1/README.md)',''])
    return '\n'.join(out)


def main():
    arg=ArgumentParser(description=__doc__)
    arg.add_argument('--write',action='store_true')
    opt=arg.parse_args()
    check()
    for path,content in [('README.md',front()),('series/v02/chapters.md',cite())]:
        p=ROOT/path
        if opt.write:
            p.write_text(content,encoding='utf-8')
        if p.read_bytes()!=content.encode('utf-8'):
            raise ValueError('stale contents '+path)


if __name__=='__main__':
    main()
