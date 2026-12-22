"""Nakłada redakcję pytań z pula/*.txt na pulę dermatologii (woła to build_data.py).

Format pliku (jedno pytanie):
  ## 446 =254               duplikat: pytanie 446 znika z puli, jego postępy przejmuje 254
  ## 35 [KLUCZ] [s=N] [u]   id pytania; KLUCZ = litera/litery, tylko gdy zmieniamy klucz źródła;
                            s=N – przeniesienie do działu N; u – tag „niepewne w źródle”
  ? treść pytania
  A= nowa treść opcji       (tylko opcje, które się zmieniają)
  O= opcja                  (zamiast A=…: cała nowa lista opcji, gdy zmienia się ich liczba)
  e komentarz pod odpowiedzią (opcjonalnie)
  - wyjaśnienie opcji A, potem B, C…  (dokładnie tyle, ile opcji)
Opcje nie mogą odwoływać się do liter ani do pozycji („A i B”, „powyższe”), bo quiz miesza kolejność."""
import glob, os, re

HERE = os.path.dirname(os.path.abspath(__file__))
LIT = 'ABCDEFGH'
# skład PDF-a zostawia ligatury (ﬁ, ﬂ); opcje typu „A i B” i „powyższe” tracą sens po wymieszaniu
LIGATURY = str.maketrans({'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff'})
ODWOLANIE = re.compile(r'\b[A-E](?:,\s*[A-E])*\s+(?:i|oraz|lub|albo|ani)\s+[A-E]\b(?!-)|powyższ|\bodpowied[zź] [A-E]\b', re.I)


def czysc(t):
    t = t.translate(LIGATURY)
    t = re.sub(r'\s+-\s+', ' – ', t)
    return re.sub(r'\s+', ' ', t).strip()


def wczytaj():
    pop = {}
    for f in sorted(glob.glob(os.path.join(HERE, 'pula', '*.txt'))):
        cur = None
        for nr, linia in enumerate(open(f, encoding='utf-8'), 1):
            l = linia.rstrip('\n')
            if not l.strip():
                continue
            if l.startswith('## '):
                cz = l[3:].split()
                cur = {'o': {}, 'O': [], 'w': [], 'miejsce': f'{os.path.basename(f)}:{nr}'}
                for x in cz[1:]:
                    if x.startswith('s='): cur['s'] = int(x[2:])
                    elif x == 'u': cur['u'] = True
                    elif x[0] == '=': cur['dup'] = int(x[1:])
                    else: cur['c'] = [LIT.index(z) for z in x]
                i = int(cz[0])
                assert i not in pop, f'{cur["miejsce"]}: pytanie {i} powtórzone'
                pop[i] = cur
            elif l.startswith('? '): cur['q'] = czysc(l[2:])
            elif l.startswith('e '): cur['e'] = czysc(l[2:])
            elif l.startswith('- '): cur['w'].append(czysc(l[2:]))
            elif l.startswith('O= '): cur['O'].append(czysc(l[3:]))
            elif re.match(r'[A-H]= ', l): cur['o'][LIT.index(l[0])] = czysc(l[3:])
            else: raise SystemExit(f'{f}:{nr}: nie rozumiem linii: {l}')
    return pop


def zastosuj(qs):
    """Zwraca (pytania bez duplikatów, {id duplikatu: id pytania, które zostaje}). Id się nie zmieniają."""
    pop = wczytaj()
    dup = {i: p['dup'] for i, p in pop.items() if 'dup' in p}
    qs = [q for q in qs if q['id'] not in dup]
    bledy = [f'brak redakcji pytania {q["id"]}' for q in qs if q['id'] not in pop]
    for q in qs:
        p = pop.get(q['id'])
        if not p: continue
        gdzie = f'{p["miejsce"]} (#{q["id"]})'
        stare, stary_klucz = [czysc(o) for o in q['o']], q['c']
        nowe = p['O'] or stare[:]
        for k, v in p['o'].items():
            if k >= len(nowe): bledy.append(f'{gdzie}: nie ma opcji {LIT[k]}'); continue
            nowe[k] = v
        q['q'], q['o'], q['e'], q['w'] = p.get('q') or czysc(q['q']), nowe, p.get('e', ''), p['w']
        q['on'] = [''] * len(nowe)
        q['s'] = p.get('s', q['s'])
        q['u'] = p.get('u', False)
        if 'c' in p:
            q['c'] = p['c']
            if len(p['c']) == 1:   # klucz poprawiony: mówimy o tym wprost pod odpowiedzią
                q['k'] = True
                q['e'] = (q['e'] + f' Klucz poprawiony: w źródle zaznaczono „{stare[stary_klucz[0]]}”.').strip()
        if len(q['w']) != len(nowe): bledy.append(f'{gdzie}: {len(q["w"])} wyjaśnień na {len(nowe)} opcji')
        if len(set(o.lower() for o in nowe)) != len(nowe): bledy.append(f'{gdzie}: powtórzona opcja')
        if any(c >= len(nowe) for c in q['c']): bledy.append(f'{gdzie}: klucz poza listą opcji')
        for t in [q['q'], *nowe]:
            if ODWOLANIE.search(t): bledy.append(f'{gdzie}: odwołanie do litery lub pozycji: {t}')
    bledy += [f'duplikat {a} wskazuje na usunięte lub nieistniejące pytanie {b}' for a, b in dup.items() if b in dup or b not in pop]
    if bledy:
        raise SystemExit('\n'.join(bledy))
    return qs, dup
