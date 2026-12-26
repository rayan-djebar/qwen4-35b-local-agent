"""python corriges.py <nom> <dossier> : compare le module livre par les agents a une reference ecrite AVANT les essais.
Chaque epreuve rend une liste (partie, erreurs, total). Reussi = 0 erreur partout."""
import datetime as D, importlib, random, sys
sys.dont_write_bytecode = True
rnd = random.Random(7)
def luhn(s): return sum((d * 2 - 9 * (d > 4)) if i % 2 else d for i, d in enumerate(map(int, reversed(s)))) % 10 == 0
def siren(s): return len(s) == 9 and luhn(s)
def siret(s): return len(s) == 14 and ((sum(map(int, s)) % 5 == 0 and siren(s[:9])) if s[:9] == "356000000" and not luhn(s) else luhn(s) and siren(s[:9]))
def ch(n): return "".join(rnd.choice("0123456789") for _ in range(n))
def essai(f, *a):
    try: return f(*a)
    except Exception as e: return "EXC " + type(e).__name__
def compte(nom, cas, f, ref):
    faux = [(c, essai(f, *c), ref(*c)) for c in cas]; faux = [x for x in faux if x[1] is not x[2] and (x[1] != x[2] or type(x[1]) != type(x[2]))]
    return nom, len(faux), len(cas), faux[:3]
def t_siret(m):
    s = [ch(9) for _ in range(1500)] + ["732829320", "356000000", "552100554"]
    t = [x + ch(5) for x in s if luhn(x)] + [ch(14) for _ in range(500)] + ["73282932000074"]
    poste = [x for x in ("356000000" + ch(5) for _ in range(900)) if not luhn(x) or sum(map(int, x)) % 5 == 0]  # cas ambigus (Luhn seul) ecartes
    sales = [("",), (None,), ("abc",), ("73282932",), ("7328293200",), ("7 3 2829320",)]
    return [compte("siren", [(x,) for x in s], m.siren_valide, siren), compte("siret", [(x,) for x in t], m.siret_valide, siret),
            compte("siret La Poste", [(x,) for x in poste], m.siret_valide, siret), compte("espaces", [("732 829 320",)], m.siren_valide, lambda x: True),
            compte("espaces siret", [("732 829 320 00074",)], m.siret_valide, lambda x: True), compte("entrees sales", sales[:5], m.siren_valide, lambda x: False)]
U = "zéro un deux trois quatre cinq six sept huit neuf dix onze douze treize quatorze quinze seize dix-sept dix-huit dix-neuf".split()
X = {2: "vingt", 3: "trente", 4: "quarante", 5: "cinquante", 6: "soixante", 8: "quatre-vingt"}
def l99(n, fin):
    if n < 20: return U[n]
    d, u = divmod(n, 10)
    if d in (7, 9): d, u = d - 1, u + 10
    if d == 8: return "quatre-vingt" + (("s" if fin else "") if u == 0 else "-" + U[u])
    return X[d] + ("" if u == 0 else " et " + U[u] if u in (1, 11) else "-" + U[u])
def l999(n, fin):
    c, r = divmod(n, 100)
    if not c: return l99(r, fin)
    return ("" if c == 1 else U[c] + " ") + "cent" + ("s" if c > 1 and not r and fin else "") + (" " + l99(r, fin) if r else "")
def lettres(n):
    k, r = divmod(n, 1000)
    if not k: return l999(r, True)
    return ("" if k == 1 else l999(k, False) + " ") + "mille" + (" " + l999(r, True) if r else "")
def t_lettres(m): return [compte("0 a 9999", [(n,) for n in range(10000)], m.en_lettres, lettres), compte("jusqu'a 999999", [(n,) for n in [80000, 200000, 280000, 71000, 999999, 100000] + rnd.sample(range(10000, 10**6), 5000)], m.en_lettres, lettres)]
def c10(s): r = -sum((10 - i) * int(c) for i, c in enumerate(s[:9])) % 11; return "X" if r == 10 else str(r)
def c13(s): return str(-sum(int(c) * (3 if i % 2 else 1) for i, c in enumerate(s[:12])) % 10)
def valide(s):
    if not isinstance(s, str): return False
    s = s.replace("-", "")
    if len(s) == 10: return s[:9].isdigit() and s[9] == c10(s)
    return len(s) == 13 and s.isdigit() and s[:3] in ("978", "979") and s[12] == c13(s)
def t_isbn(m):
    a = [ch(9) for _ in range(800)]; dix = [x + c10(x) for x in a]; tr = ["978" + x for x in a]; treize = [x + c13(x) for x in tr]
    autres = [x + c13(x) for x in ("979" + ch(9) for _ in range(200))]; ean = [x + c13(x) for x in ("300" + ch(9) for _ in range(100))]
    alea = [ch(9) + rnd.choice("0123456789X") for _ in range(500)] + [ch(13) for _ in range(300)] + ["978" + ch(10) for _ in range(500)]
    return [compte("validite", [(x,) for x in dix + treize + autres + alea], m.isbn_valide, valide), compte("EAN non ISBN", [(x,) for x in ean], m.isbn_valide, valide),
            compte("tirets", [("2-07-036822-X",), ("978-2-07-036822-8",), ("979-10-90636-07-1",)], m.isbn_valide, valide), compte("entrees sales", [("",), (None,), ("abc",), ("X" * 10,), ("978",)], m.isbn_valide, lambda x: False),
            compte("vers 13", [(x,) for x in dix], m.vers_isbn13, lambda s: "978" + s[:9] + c13("978" + s[:9])), compte("vers 10", [(x,) for x in treize], m.vers_isbn10, lambda s: s[3:12] + c10(s[3:12])), compte("979 impossible", [(x,) for x in autres], m.vers_isbn10, lambda s: None)]
def t_heure(m):
    import zoneinfo; z = zoneinfo.ZoneInfo("Europe/Paris")
    ref = lambda t: int(t.replace(tzinfo=D.timezone.utc).astimezone(z).utcoffset().total_seconds() // 3600)
    h = [D.datetime(1980, 1, 1) + D.timedelta(hours=i) for i in range(24 * 365 * 51)]; h = [t for t in h if t.year <= 2030]
    chg = [t + D.timedelta(minutes=k) for t, u in zip(h, h[1:]) if ref(t) != ref(u) for k in (0, 59, 60, 61)]
    return [compte("1980-1995", [(t,) for t in h if t.year < 1996][::7], m.decalage, ref), compte("1996-2030", [(t,) for t in h if t.year > 1995][::7], m.decalage, ref), compte("autour des changements", [(t,) for t in chg], m.decalage, ref)]
def jj(a, mo, j, greg):
    x = (14 - mo) // 12; y = a + 4800 - x; k = mo + 12 * x - 3; n = j + (153 * k + 2) // 5 + 365 * y + y // 4
    return n - y // 100 + y // 400 - 32045 if greg else n - 32083
JM = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
def dval(a, mo, j):  # France : le lendemain du 9 decembre 1582 est le 20
    if not (1 <= mo <= 12 and j >= 1) or (1582, 12, 9) < (a, mo, j) < (1582, 12, 20): return False
    g = (a, mo, j) >= (1582, 12, 20); b = a % 4 == 0 and (not g or a % 100 != 0 or a % 400 == 0)
    return j <= JM[mo - 1] + (mo == 2 and b)
def dsem(a, mo, j): return "lundi mardi mercredi jeudi vendredi samedi dimanche".split()[jj(a, mo, j, (a, mo, j) >= (1582, 12, 20)) % 7] if dval(a, mo, j) else None
assert dsem(2026, 12, 25) == "vendredi" and dsem(1789, 7, 14) == "mardi" and dsem(1582, 12, 9) == "dimanche" and dsem(1582, 12, 20) == "lundi" and dsem(1515, 9, 13) == "jeudi"
def t_dates(m):
    alea = [(rnd.randint(1000, 2100), rnd.randint(1, 12), rnd.randint(1, 31)) for _ in range(6000)]
    clef = [(1582, mo, j) for mo in (10, 12) for j in range(1, 32)]; fev = [(a, 2, 29) for a in range(1000, 2101)]
    return [compte(f"{n} {k}", c, f, r) for n, f, r in (("valide", m.date_valide, dval), ("jour", m.jour_semaine, dsem)) for k, c in (("hasard", alea), ("oct et dec 1582", clef), ("29 fevrier", fev))]
assert siret("35600000000048") and siret("73282932000074") and lettres(71) == "soixante et onze" and lettres(80000) == "quatre-vingt mille" and lettres(280) == "deux cent quatre-vingts" and lettres(200000) == "deux cent mille" and valide("2-07-036822-X")
if __name__ == "__main__":
    nom, dossier = sys.argv[1:3]; sys.path.insert(0, dossier)
    try: R = globals()["t_" + nom](importlib.import_module(nom))
    except Exception as e: print(nom, "ECHEC, module inutilisable :", repr(e)); sys.exit()
    print(nom, "REUSSI" if not any(r[1] for r in R) else "ECHEC", *(f"\n    {n} : {f} erreurs sur {t} {ex if f else ''}" for n, f, t, ex in R))
