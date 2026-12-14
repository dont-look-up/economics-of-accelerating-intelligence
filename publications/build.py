"""Compile one review volume from repository prose. Run from repository root."""
from pathlib import Path
import re, subprocess, sys
from figure import comparison
from urllib.parse import urljoin

target = Path(sys.argv[1] if len(sys.argv)>1 else 'build').resolve()
target.mkdir(parents=True,exist_ok=True)
root='https://github.com/dont-look-up/economics-of-accelerating-intelligence/blob/0ee17dff64d66270bd5cd2ff8a1f37aeaaa27fdb/'
def chapter(path):
    s=Path(path).read_text()
    if path.endswith('.tex'):
        s=s.split('\\begin{document}')[1].split('\\end{document}')[0]
        return r'\phantomsection\addcontentsline{toc}{section}{WP01 · US measurement paper}' + s
    def resolve(m):
        url=m[1]
        if url.startswith(('https:', 'http:', '#')):
            return m[0]
        return ']('+urljoin(root+path,url)+')'
    s=re.sub(r'\]\(([^)]+)\)', resolve, s)
    return s
paths=['synthesis/README.md','series/design/RD-01.md','series/data/README.md','series/evidence/README.md','series/replication/README.md']
for p in sorted(Path('studies').glob('wp*')):
    if p.name.startswith('wp01'):
        paths.append(str(p/'paper.tex'))
    paths.append(str(p/'README.md'))
    if p.name.startswith('wp02'):
        paths.append(str(p/'international/README.md'))
paths+=['series/reviews/RD01-review.md']
cover=r"""
\thispagestyle{empty}
\noindent{\color{sea}\rule{\linewidth}{2pt}}\par
\vspace{8mm}
{\sffamily\bfseries\color{sea} GLOBAL WORKING PAPER SERIES \hfill 01 / 2026}\par
\vspace{24mm}
{\sffamily\bfseries\fontsize{34}{40}\selectfont\color{ink} The Economics of\\Accelerating Intelligence\par}
\vspace{8mm}
{\Large\color{sea} Evidence, adjustment and ownership\par}
\vspace{12mm}
{\large Research design and eight exploratory studies on the path from AI adoption to employment, household income and public finance.\par}
\vfill
{\sffamily\bfseries\color{ink}RESEARCH DRAFT 0.1 \quad / \quad 14 DECEMBER 2026}\par
\medskip
AI-assisted research, pending human review. Descriptive evidence and synthetic mechanisms are distinguished throughout. No global forecast.\par
\medskip
\href{https://github.com/dont-look-up/economics-of-accelerating-intelligence}{Source code, data and current revision on GitHub}
\clearpage
"""
# Use a single Pandoc pass to include macros needed for long tables and lists.
parts=[]
for path in paths:
    if path.endswith('.tex'):
        parts.append('~~~{=latex}\n'+chapter(path)+'\n~~~')
    else:
        part=chapter(path)
        if path=='synthesis/README.md':
            part+="\n\n~~~{=latex}\n"+Path("publications/figure-caption.tex").read_text().replace('FIGURE',comparison())+"\n~~~"
        parts.append(part)
raw=lambda t:'~~~{=latex}\n'+t+'\n~~~\n'
doc=raw(cover+r'\setcounter{tocdepth}{1}\tableofcontents')+'\n'+('\n\n'+raw(r'\clearpage')+'\n').join(['']+parts)
doc=doc.replace('\n~~~{=latex}\n'+r'\clearpage'+'\n~~~\n\n# WP03', '\n# WP03')
(target/'volume.md').write_text(doc)
cmd=['pandoc',str(target/'volume.md'),'-f','markdown+pipe_tables+tex_math_dollars-simple_tables-multiline_tables-smart','-t','latex','-s','-H','publications/header.tex','--syntax-highlighting=none','-V','geometry:margin=25mm','-V','papersize:a4','-V','mainfont:Times New Roman','-V','sansfont:Arial','-V','monofont:Menlo','-V','colorlinks:true','-V','urlcolor:sea','-V','fontsize:11pt','-o',str(target/'Research.tex')]
subprocess.run(cmd,check=True)
tex = target/'Research.tex'
body = tex.read_text().replace('⁻¹',r'\textsuperscript{−1}').replace('{RPSGENAIUSAGESHARELWWORK}',r'{\footnotesize RPSGENAIUSAGESHARELWWORK}')
pieces = re.split(r'(\\begin\{verbatim\}.*?\\end\{verbatim\})',body,flags=re.S)
for i in range(0,len(pieces),2):
    for char, digit in zip('₀₁₂','012'):
        pieces[i] = pieces[i].replace(char,r'\textsubscript{'+digit+'}')
tex.write_text(''.join(pieces))
for _ in range(2):
    with (target/'log.txt').open('w') as log:
        subprocess.run(['xelatex','-no-shell-escape','-halt-on-error','-interaction=nonstopmode','Research.tex'],cwd=target,stdout=log,check=True)
