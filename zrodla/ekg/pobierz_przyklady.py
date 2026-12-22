#!/usr/bin/env python3
"""Pobiera zapisy z przyklady.py i zapisuje je do ekg/notatka/przyklady/ (JSON z sygnałem albo WebP).

Potrzebne: numpy, scipy, pillow, requests, wfdb. Uruchamiać tylko po zmianie listy zapisów;
bez argumentów robi brakujące pliki, z argumentami tylko podane (np. p209 PMC9981210).
"""
import io, json, os, re, sys, tempfile
from concurrent.futures import ThreadPoolExecutor
import numpy as np, requests, wfdb
from PIL import Image
from scipy.signal import butter, filtfilt, iirnotch, resample_poly
from przyklady import GRUPY, PUBLIKACJE

B = 'https://physionet-open.s3.amazonaws.com/'
WYJ = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'ekg', 'notatka', 'przyklady')
NAZWY = ['I', 'II', 'III', 'aVR', 'aVL', 'aVF', 'V1', 'V2', 'V3', 'V4', 'V5', 'V6']
STYM = {'JS14098', 'JS11810', 'JS11800'}   # impulsy stymulatora: bez filtra dolnoprzepustowego, 500 Hz
CHAPMAN = {'JS03041': '03/039', 'JS04915': '05/056', 'JS09577': '10/101', 'JS10189': '10/107', 'JS10332': '10/109',
           'JS11535': '12/121', 'JS11589': '12/121', 'JS11590': '12/121', 'JS11599': '12/121', 'JS11703': '12/123',
           'JS11800': '12/124', 'JS11810': '12/124', 'JS12440': '13/130', 'JS12467': '13/130', 'JS12470': '13/130',
           'JS12471': '13/130', 'JS14098': '14/146', 'JS19098': '19/196', 'JS45502': '46/461'}


def plik(ref):
    return re.sub(r'\W+', '-', ref) + ('.webp' if ref.startswith('PMC') else '.json')


def rekord(url, roz):
    """Rekord WFDB spod adresu bez rozszerzenia -> (nazwy, mV [n, kanały], fs)."""
    with tempfile.TemporaryDirectory() as d:
        n = os.path.basename(url)
        for e in ('hea',) + roz:
            r = requests.get(url + '.' + e, timeout=60); r.raise_for_status()
            open(os.path.join(d, n + '.' + e), 'wb').write(r.content)
        x = wfdb.read_record(os.path.join(d, n))
        return x.sig_name, x.p_signal, x.fs


def filtr(x, fs, siec, stym):
    x = np.nan_to_num(x)
    b, a = butter(2, .4 / (fs / 2), 'high'); x = filtfilt(b, a, x, axis=0, padlen=min(len(x) - 1, int(fs * 3)))
    if not stym:
        b, a = iirnotch(siec, 25, fs); x = filtfilt(b, a, x, axis=0)
        b, a = butter(3, min(80, .45 * fs) / (fs / 2)); x = filtfilt(b, a, x, axis=0)
    return x


def sygnal(ref, uklad):
    stym = ref in STYM
    if '/' in ref:
        baza, r = ref.split('/'); r, t = r.split('@')
        naz, x, fs = rekord(f'{B}{baza}/1.0.0/{r}', ('dat',))
        x = filtr(x, fs, 60, False)[int(int(t) * fs):int((int(t) + 10) * fs)]
        naz = ['II' if n in ('MLII', 'II') else n for n in naz]
        if uklad == 'EKG': naz, x = ['EKG'], x[:, :1]
    else:
        if ref[0] == 'p':
            i = int(ref[1:]); url = f'{B}ptb-xl/1.0.3/records500/{i // 1000 * 1000:05d}/{i:05d}_hr'
            naz, x, fs = rekord(url, ('dat',))
        else:
            naz, x, fs = rekord(f'{B}ecg-arrhythmia/1.0.0/WFDBRecords/{CHAPMAN[ref]}/{ref}', ('mat',))
        poz = {n.upper(): k for k, n in enumerate(naz)}
        x = filtr(x[:, [poz[n.upper()] for n in NAZWY]], fs, 50, stym); naz = NAZWY
    if not stym and fs != 250:
        x = resample_poly(x, 250, int(fs), axis=0); fs = 250
    return list(naz), x, int(fs)


def koduj(v):
    q = np.round(v * 200).astype(int)      # 5 µV
    return [int(q[0])] + [int(k) for k in np.diff(q)]


def zapis(ref, uklad):
    if ref.startswith('PMC'):
        p, *_, kadr = PUBLIKACJE[ref]
        r = requests.get('https://pmc-oa-opendata.s3.amazonaws.com/' + p, timeout=60); r.raise_for_status()
        im = Image.open(io.BytesIO(r.content)).convert('RGB')
        if kadr:
            w, h = im.size; im = im.crop((int(kadr[0] * w), int(kadr[1] * h), int(kadr[2] * w), int(kadr[3] * h)))
        im.thumbnail((1700, 1700), Image.LANCZOS)
        im.save(os.path.join(WYJ, plik(ref)), quality=80, method=6)
        return
    naz, x, fs = sygnal(ref, uklad); d = {}
    if uklad.startswith('12'):
        ryt = ['II'] + ([uklad[3:]] if ':' in uklad else [])
        n = int(2.5 * fs)
        d['k'] = {l: koduj(x[(i // 3) * n:(i // 3 + 1) * n + 1, i]) for i, l in enumerate(NAZWY)}
    else:
        ryt = uklad.split(',')
    d['r'] = {l: koduj(x[:10 * fs, naz.index(l)]) for l in ryt}
    json.dump({'fs': fs, **d}, open(os.path.join(WYJ, plik(ref)), 'w'), separators=(',', ':'))


if __name__ == '__main__':
    os.makedirs(WYJ, exist_ok=True)
    lista = [(z[0], z[1]) for g in GRUPY for z in g[4]]
    chce = sys.argv[1:]
    lista = [z for z in lista if (z[0] in chce if chce else not os.path.exists(os.path.join(WYJ, plik(z[0]))))]
    def rob(z):
        try: zapis(*z); return None
        except Exception as e: return f'{z[0]}: {e!r}'
    with ThreadPoolExecutor(8) as ex:
        bl = [b for b in ex.map(rob, lista) if b]
    print(len(lista) - len(bl), 'zapisanych;', *bl, sep='\n')
