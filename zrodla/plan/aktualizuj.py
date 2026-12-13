"""Sprawdza harmonogramy PUM i, jeśli jest nowy PDF dla III roku lekarskiego,
pobiera go i przebudowuje /kalendarz/plan.json (przez build_plan.py).

Uruchamiane 2× dziennie przez GitHub Actions (.github/workflows/plan.yml); ręcznie:
    python3 aktualizuj.py            # pobierz i przebuduj, jeśli PDF się zmienił
    python3 aktualizuj.py --sprawdz  # tylko pokaż, co jest na stronie (nic nie zapisuje)

Skąd PDF:
1. strona z harmonogramami -> podstrony semestrów -> link „3 rok” / plik Lekarski_III_*.pdf,
2. gdy to zawiedzie: lista plików z plan.pum.edu.pl (/api/semesters, /api/files).

www.pum.edu.pl wysyła niepełny łańcuch certyfikatów (brak certyfikatu pośredniego Certum),
więc dokładamy go z pliku certum-dv-tls-g2-r39.pem. Weryfikacja TLS dalej jest pełna –
certyfikat pośredni musi i tak prowadzić do zaufanego głównego certyfikatu z systemu.
"""
import datetime, hashlib, html, json, os, re, ssl, subprocess, sys, urllib.parse, urllib.request

STRONA = os.environ.get('PLAN_STRONA', 'https://www.pum.edu.pl/studenci/dziekanaty/wydzial_medycyny_i_stomatologii/kierunek_lekarski/harmonogramy_kierunek_lekarski/')
ROK = os.environ.get('PLAN_ROK', 'III')          # rok rzymskimi
ROK_NR = {'I': 1, 'II': 2, 'III': 3, 'IV': 4, 'V': 5, 'VI': 6}[ROK]
PLAN_PUM = 'https://plan.pum.edu.pl'
BASE = os.path.dirname(os.path.abspath(__file__))
UA = {'User-Agent': 'Mozilla/5.0 (compatible; Stetoskop-plan/1.0; +https://stetoskop.vercel.app)'}


def ssl_ctx():
    ctx = ssl.create_default_context()
    try:
        import certifi
        ctx.load_verify_locations(certifi.where())
    except ImportError:
        pass
    ctx.load_verify_locations(os.path.join(BASE, 'certum-dv-tls-g2-r39.pem'))
    return ctx


CTX = ssl_ctx()


def get(url):
    req = urllib.request.Request(url, headers=UA)
    with urllib.request.urlopen(req, timeout=60, context=CTX) as r:
        return r.read()


def linki(url):
    """[(pełny url, tekst linku)] ze strony."""
    s = get(url).decode('utf-8', 'replace')
    out = []
    for m in re.finditer(r'<a\s[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', s, re.S | re.I):
        tekst = re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', m.group(2)))).strip()
        out.append((urllib.parse.urljoin(url, html.unescape(m.group(1))), tekst))
    return out


def pasuje(url, tekst):
    plik = os.path.basename(urllib.parse.urlparse(url).path)
    if not plik.lower().endswith(('.pdf', '.xlsx', '.xls')):
        return False
    if re.match(rf'^{ROK_NR}\s*rok\b', tekst, re.I):
        return True
    return bool(re.search(rf'(^|_)(rok_)?{ROK}_', plik))


def semestr_teraz(nazwa):
    """Czy semestr o tej nazwie („semestr zimowy 2026/2027”) trwa / zaraz się zacznie."""
    m = re.search(r'(zimowy|letni)\D*(\d{4})/(\d{4})', nazwa, re.I)
    if not m:
        return 0
    d = datetime.date.today()
    rok_ak = d.year if d.month >= 9 else d.year - 1          # rok akademicki zaczyna się we wrześniu
    if int(m.group(2)) != rok_ak:
        return 0
    letni = m.group(1).lower() == 'letni'
    w_letnim = (d.month, d.day) >= (2, 10) and d.month < 9
    return 2 if letni == w_letnim else 1


def z_listy_pum():
    kandydaci = []  # (priorytet, url pliku, semestr)
    for url, tekst in linki(STRONA):
        if not url.startswith(STRONA) or url.rstrip('/') == STRONA.rstrip('/') or 'semestr' not in tekst.lower():
            continue
        for plik, t in linki(url):
            if pasuje(plik, t):
                kandydaci.append((semestr_teraz(tekst), plik, tekst))
    return kandydaci


def z_plan_pum():
    kandydaci = []
    for sem in json.loads(get(PLAN_PUM + '/api/semesters?program_id=lekarski')):
        q = urllib.parse.urlencode({'semester_url': sem['url'], 'program_id': 'lekarski'})
        for f in json.loads(get(PLAN_PUM + '/api/files?' + q)):
            if pasuje(f['url'], f.get('name', '')):
                kandydaci.append((semestr_teraz(sem['name']), f['url'], sem['name']))
    return kandydaci


def znajdz():
    for zrodlo in (z_listy_pum, z_plan_pum):
        try:
            k = zrodlo()
        except Exception as e:  # noqa: BLE001 – przechodzimy do zapasowego źródła
            print(f'{zrodlo.__name__}: błąd {e!r}')
            continue
        if k:
            for p, u, s in k:
                print(f'  [{s}] {u}')
            naj = {}
            for p, u, s in k:  # ten sam plik bywa podlinkowany kilka razy – bierzemy najwyższy priorytet
                naj[u] = max(naj.get(u, -1), p)
            return max(naj, key=lambda u: naj[u])  # przy remisie pierwszy na stronie
        print(f'{zrodlo.__name__}: brak pliku dla {ROK} roku')
    sys.exit('Nie znaleziono harmonogramu dla roku ' + ROK)


def main():
    url = znajdz()
    print('Wybrany:', url)
    if '--sprawdz' in sys.argv:
        return
    name = os.path.basename(urllib.parse.urlparse(url).path)
    if not name.lower().endswith('.pdf'):
        sys.exit(f'Nowy harmonogram nie jest PDF-em ({name}) – build_plan.py czyta tylko PDF. Plan zostaje bez zmian.')
    pdf = get(url)
    if not pdf.startswith(b'%PDF'):
        sys.exit('Pobrany plik nie jest PDF-em: ' + url)
    path = os.path.join(BASE, name)
    if os.path.exists(path) and hashlib.sha256(open(path, 'rb').read()).digest() == hashlib.sha256(pdf).digest():
        print('Bez zmian:', name)
        return
    plan = os.path.normpath(os.path.join(BASE, '..', '..', 'kalendarz', 'plan.json'))
    stary = open(plan, 'rb').read() if os.path.exists(plan) else None
    tmp = os.path.join(BASE, 'nowy.pdf.tmp')
    open(tmp, 'wb').write(pdf)
    try:
        subprocess.run([sys.executable, os.path.join(BASE, 'build_plan.py'), tmp], check=True,
                       env={**os.environ, 'PLAN_URL': url})
        d = json.load(open(plan))
        if len(d.get('zajecia', [])) < 50:
            raise RuntimeError(f'podejrzanie mało zajęć ({len(d.get("zajecia", []))})')
    except Exception as e:  # noqa: BLE001 – zostawiamy poprzedni, działający plan
        if stary is not None:
            open(plan, 'wb').write(stary)
        os.remove(tmp)
        sys.exit(f'Nowy harmonogram {name} nie dał się przetworzyć: {e}. Plan zostaje bez zmian.')
    d['zrodlo'] = name
    json.dump(d, open(plan, 'w'), ensure_ascii=False, separators=(',', ':'))
    # podmień PDF w repo (stary usuwamy, żeby repo nie puchło)
    for f in os.listdir(BASE):
        if f.lower().endswith('.pdf') and f != name:
            os.remove(os.path.join(BASE, f))
    os.replace(tmp, path)
    print('Zaktualizowano plan z', url)


if __name__ == '__main__':
    main()
