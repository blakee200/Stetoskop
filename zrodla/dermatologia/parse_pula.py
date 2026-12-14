"""Parser puli dermatologicznej (Pula-dermatologiczna.pdf z Dysku) -> pula_raw.json
Użycie: python3 -I parse_pula.py <pula.pdf> <wynik.json>"""
import sys, re, json, pdfplumber
SEK = ['Semiotyka i definicje','Choroby bakteryjne skóry i przydatków','Trądzik','Borelioza, zoonozy','Łuszczyca','Choroby pęcherzowe','Kiła','HIV','Choroby nowotworowe skóry','Choroby alergiczne i AZS','Grzybice i inne grzyby drożdżopodobne','STD','Kolagenozy','Choroby wirusowe skóry','Pasożyty skórne','Cała reszta']
HEAD = ('semiotyka','choroby bakteryjne','trądzik','borelioza','łuszczyca','choroby pęcherzowe','kiła','hiv','choroby nowotworowe','choroby alergiczne','grzybice','std','kolagenozy','choroby wirusowe','pasożyty','cała reszta')
SEKMAP = {'semiotyka':SEK[0],'choroby bakteryjne':SEK[1],'trądzik':SEK[2],'borelioza,':SEK[3],'łuszczyca':SEK[4],'choroby pęcherzowe':SEK[5],'kiła':SEK[6],'hiv':SEK[7],'choroby nowotworowe':SEK[8],'choroby alergiczne':SEK[9],'grzybice':SEK[10],'std':SEK[11],'kolagenozy':SEK[12],'choroby wirusowe':SEK[13],'pasożyty':SEK[14],'cała reszta':SEK[15]}
OPT = re.compile(r'^([A-E])\.\s?(.*)$')
def lines(page):
    rows = {}
    for c in page.chars:
        if c['text'].isspace(): continue
        k = round(c['top']/2.5)
        rows.setdefault(k, []).append(c)
    # scal sąsiednie klucze (indeksy górne/dolne)
    out = []
    for k in sorted(rows):
        cs = sorted(rows[k], key=lambda c: c['x0'])
        def txt(sel):
            s = ''; prev = None
            for c in sel:
                if prev is not None and c['x0'] - prev['x1'] > 1.2: s += ' '
                s += c['text']; prev = c
            return s.strip()
        L = [c for c in cs if c['x0'] < 410]; R = [c for c in cs if c['x0'] >= 410]
        ans = None
        if R:
            last = R[-1]
            if last['x0'] >= 536 and re.fullmatch(r'[A-Ea-e]\??', last['text']) and (len(R) == 1 or R[-2]['x1'] < last['x0'] - 2):
                ans = last['text'].upper(); R = R[:-1]
        # odpowiedzi wielokrotne np. "A, C" lub "ACD" na prawo
        out.append(dict(x=L[0]['x0'] if L else None, t=txt(L), r=txt(R), a=ans, y=cs[0]['top']))
    return out
def main(src, dst):
    pdf = pdfplumber.open(src)
    st = dict(qs=[], cur=None, sek=None, state='stem')
    def handle(ln):
        qs, cur, sek, state = st['qs'], st['cur'], st['sek'], st['state']
        t = ln['t']
        if not t: return
        if re.fullmatch(r'\d{1,2}', t) and ln['x'] and 280 < ln['x'] < 310: return
        if ln['x'] is not None and ln['x'] > 150 and len(t) < 45 and t.lower().replace('ﬁ','fi').startswith(HEAD):
            w = t.lower().split()
            st['sek'] = SEKMAP[w[0] if w[0] not in ('choroby','cała') else ' '.join(w[:2])]; st['state'] = 'opts_done'; return
        m = OPT.match(t)
        if m and ln['x'] >= 45:
            if cur is None or state == 'stem' and not cur['q']: return
            cur['o'].append(m.group(2)); st['state'] = 'opts_done' if m.group(1) == 'E' else 'opts'; return
        if state in ('opts', 'opts_done') and ln['x'] > 55 and cur is not None and cur['o']:
            cur['o'][-1] = (cur['o'][-1] + ' ' + t).strip(); return
        if state in ('opts', 'opts_done') and ln['x'] <= 45:
            st['cur'] = dict(s=sek, q=t, o=[], p=pi+1); qs.append(st['cur']); st['state'] = 'stem'; return
        if state == 'stem':
            if cur is None: st['cur'] = dict(s=sek, q=t, o=[], p=pi+1); qs.append(st['cur'])
            else: cur['q'] = (cur['q'] + ' ' + t).strip()
    for pi, page in enumerate(pdf.pages):
        if pi == 0: continue
        for ln in lines(page):
            handle(ln)
            if ln['a'] and st['cur'] is not None: st['cur'].setdefault('ans', []).append(ln['a'])
    qs = st['qs']
    json.dump(qs, open(dst, 'w'), ensure_ascii=False, indent=1)
    from collections import Counter
    print(len(qs), Counter(len(q.get('ans', [])) for q in qs), Counter(len(q['o']) for q in qs))
    print(Counter(q['s'] for q in qs))
main(*sys.argv[1:3])
