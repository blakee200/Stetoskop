import re,html,sys
out=open('out_nowa.html').read()
def sec(nid):
    i=out.index(f'id="{nid}"'); j=out.find('<section class="nnote"',i+10); return out[i:j if j>0 else None]
for n in sys.argv[1:]:
    new=re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',sec('nw'+n)))).lower()
    src=open(f'src_n{n}.txt').read(); src=src[:src.find('## Źródła')].split('\n')
    print('=====',n)
    for i,l in enumerate(src):
        if l.startswith('[IMG') : continue
        ws=re.findall(r'[a-ząćęłńóśźż0-9]{5,}',l.lower())
        if len(ws)<2: continue
        miss=[w for w in ws if w not in new]
        if len(miss)/len(ws)>0.2: print(i+1, f'{len(miss)}/{len(ws)}', l[:200], '| MISS:',miss[:10])
