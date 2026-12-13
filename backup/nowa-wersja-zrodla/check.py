import re,html,sys
def norm(t): 
    t=html.unescape(re.sub(r'<[^>]+>',' ',t)); return re.sub(r'\s+',' ',t)
new=norm(open('out_nowa.html').read())
for n in ['06','07','08','09','10']:
    src=open(f'src_n{n}.txt').read()
    src=src[:src.find('<section')]
    # numbers with units / percentages and capitalised terms
    toks=set(re.findall(r'\d+(?:[,.]\d+)?\s?(?:%|×|r\.ż\.|cm|mm|lat|g)?',src))
    words=set(re.findall(r'[A-Za-zĄĆĘŁŃÓŚŹŻąćęłńóśźż0-9\-/]{4,}',src))
    miss_n=[t for t in toks if t.strip() and t.strip() not in new]
    miss_w=[w for w in words if w not in new]
    print(n,'nums missing:',sorted(miss_n)[:40]); print(n,'words missing:',len(miss_w),sorted(miss_w)[:150]); print()
