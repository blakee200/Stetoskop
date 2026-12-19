"""Pomocnicze konstruktory pytań quizu patofizjologii K1.
S(sekcja, źródło, treść, [(opcja, czy_prawdziwa, wyjaśnienie)], e='', u=False, ps=False, nr=None)
  – wielokrotny wybór: poprawne są opcje oznaczone True; w polu w[] dopisujemy „Prawda – ” / „Fałsz – ”.
  u  – klucz niepewny (znacznik „niepewne w źródle”);  ps – poza slajdami K1 (klucz orientacyjny).
"""
def S(sec, g, q, opts, e='', u=False, ps=False, nr=None, raw=False):
    """raw=True: wyjaśnienia są podane w całości (pytania „wskaż fałszywe / z wyjątkiem”), bez przedrostka Prawda/Fałsz."""
    return dict(s=sec, g=g, q=q, o=[x[0] for x in opts], c=[i for i, x in enumerate(opts) if x[1]],
                w=[x[2] if raw else ('Prawda – ' if x[1] else 'Fałsz – ') + x[2] for x in opts], e=e, u=u, ps=ps, nr=nr)
