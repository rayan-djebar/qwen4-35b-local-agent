"""Tests caches des grands projets, ecrits AVANT le mode projet. L'oracle est le vrai SQLite et le vrai Python.
  python corriges.py minisql|minipython <dossier>      note le travail | python corriges.py controle    valide les tests eux-memes"""
import io, contextlib, json, os, random, re, shutil, sqlite3, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app")); import bac

r = random.Random(7)
clients = [(i, r.choice(["Alice", "bob", "Chloé", "David", "eve", "Farid"]) + str(i), r.choice(["Paris", "Lyon", "Oran", None]), r.randint(18, 80)) for i in range(1, 31)]
cmds = [(i, r.randint(1, 34), round(r.uniform(5, 300), 2), r.choice(["livree", "attente", None])) for i in range(1, 91)]
lit = lambda v: "NULL" if v is None else str(v) if not isinstance(v, str) else "'" + v.replace("'", "''") + "'"
BASE = ["CREATE TABLE clients (id INTEGER PRIMARY KEY, nom TEXT NOT NULL, ville TEXT, age INTEGER)", "CREATE TABLE cmds (id INTEGER PRIMARY KEY, client INTEGER, montant REAL, etat TEXT DEFAULT 'attente')",
        "INSERT INTO clients VALUES " + ", ".join("(" + ", ".join(map(lit, c)) + ")" for c in clients), "INSERT INTO cmds (id, client, montant, etat) VALUES " + ", ".join("(" + ", ".join(map(lit, c)) + ")" for c in cmds)]
# un groupe = instructions executees a la suite sur une base neuve ; juste si TOUT est identique a SQLite (une erreur doit repondre a une erreur)
SQL = {
 "select": ["SELECT * FROM clients", "SELECT nom, age + 1 AS a FROM clients WHERE age > 40 ORDER BY a DESC, nom", "select NOM n from clients where ville is null order by n"],
 "like_in_between": ["SELECT id FROM clients WHERE nom LIKE 'B%' OR nom LIKE '_a%' ORDER BY id", "SELECT id FROM clients WHERE ville IN ('Paris','Oran') AND age BETWEEN 20 AND 50 ORDER BY 1", "SELECT id FROM clients WHERE ville NOT IN ('Paris', NULL)", "SELECT id FROM clients WHERE nom NOT LIKE '%1%' AND NOT age BETWEEN 30 AND 60 ORDER BY id DESC"],
 "nulls": ["SELECT NULL = NULL, NULL IS NULL, 1 IS NOT NULL, NULL AND 0, NULL OR 1, NOT NULL", "SELECT COUNT(*), COUNT(ville), COUNT(DISTINCT ville) FROM clients", "SELECT 7/2, 7%3, -7/2, 1/0, 7/2.0, 5 % 0", "SELECT id FROM clients WHERE ville <> 'Paris' ORDER BY id"],
 "join": ["SELECT c.nom, k.montant FROM clients c JOIN cmds k ON k.client = c.id WHERE k.montant > 100 ORDER BY k.id", "SELECT c.id, k.id FROM clients AS c LEFT JOIN cmds AS k ON k.client = c.id AND k.etat = 'livree' ORDER BY c.id, k.id", "SELECT k.id FROM cmds k LEFT JOIN clients c ON c.id = k.client WHERE c.id IS NULL ORDER BY k.id"],
 "join3": ["SELECT a.id, b.id, k.id FROM clients a INNER JOIN clients b ON a.age = b.age AND a.id < b.id JOIN cmds k ON k.client = b.id ORDER BY 1, 2, 3", "SELECT c.*, k.montant FROM cmds k JOIN clients c ON c.id = k.client ORDER BY k.id LIMIT 5"],
 "group": ["SELECT ville, COUNT(*), AVG(age), MIN(nom), MAX(age) FROM clients GROUP BY ville ORDER BY ville", "SELECT client, ROUND(SUM(montant), 2) AS total FROM cmds GROUP BY client HAVING COUNT(*) >= 3 ORDER BY total DESC", "SELECT etat, SUM(montant) > 1000 FROM cmds GROUP BY etat ORDER BY etat DESC"],
 "group_vide": ["SELECT COUNT(*), SUM(age), MAX(age) FROM clients WHERE age > 200", "SELECT ville, COUNT(*) FROM clients WHERE age > 200 GROUP BY ville", "SELECT age / 10 * 10 AS d, COUNT(*) n FROM clients GROUP BY age / 10 * 10 ORDER BY n DESC, d"],
 "distinct_limit": ["SELECT DISTINCT ville FROM clients ORDER BY ville", "SELECT DISTINCT ville, age > 50 FROM clients ORDER BY 1, 2", "SELECT id FROM clients ORDER BY age DESC, id LIMIT 5 OFFSET 3", "SELECT id FROM clients ORDER BY ville IS NULL, ville, id LIMIT 12"],
 "case": ["SELECT id, CASE WHEN age < 30 THEN 'jeune' WHEN age < 60 THEN 'adulte' ELSE 'senior' END FROM clients ORDER BY id", "SELECT CASE ville WHEN 'Paris' THEN 1 WHEN 'Lyon' THEN 2 END, COUNT(*) FROM clients GROUP BY 1 ORDER BY 1"],
 "sousrequetes": ["SELECT nom FROM clients WHERE age = (SELECT MAX(age) FROM clients) ORDER BY nom", "SELECT id FROM clients WHERE id IN (SELECT client FROM cmds WHERE montant > 200) ORDER BY id", "SELECT id, (SELECT COUNT(*) FROM cmds k WHERE k.client = c.id) FROM clients c ORDER BY id"],
 "exists": ["SELECT id FROM clients c WHERE EXISTS (SELECT 1 FROM cmds k WHERE k.client = c.id AND k.etat = 'livree') ORDER BY id", "SELECT id FROM clients c WHERE NOT EXISTS (SELECT 1 FROM cmds WHERE client = c.id) ORDER BY id"],
 "union": ["SELECT ville FROM clients UNION SELECT etat FROM cmds ORDER BY 1", "SELECT id FROM clients WHERE id < 4 UNION ALL SELECT client FROM cmds WHERE id < 6"],
 "fonctions": ["SELECT ABS(-3), ROUND(2.567, 1), LENGTH('été'), UPPER('abc'), LOWER('ABC'), SUBSTR('bonjour', 2, 3), SUBSTR('bonjour', -3), COALESCE(NULL, NULL, 4), IFNULL(NULL, 'x'), NULLIF(1, 1), NULLIF(1, 2)", "SELECT 'a' || 'b' || 1, 'l''ete', 2 + 3 * 4, (2 + 3) * 4, -2 * -3"],
 "comparaisons": ["SELECT 1 = 1, 1 == 2, 1 != 2, 'a' < 'b', 2 >= 3, NOT 0, 1 AND 0, 0 OR 5", "SELECT 1 < 'a', 'B' = 'b', 1 = 1.0"],
 "update": ["UPDATE clients SET age = age + 1, ville = 'Nice' WHERE ville IS NULL", "SELECT * FROM clients ORDER BY id", "UPDATE clients SET age = 0 WHERE id = 999", "UPDATE cmds SET montant = NULL", "SELECT COUNT(montant) FROM cmds"],
 "delete": ["DELETE FROM cmds WHERE client IN (SELECT id FROM clients WHERE age > 50)", "SELECT COUNT(*) FROM cmds", "DELETE FROM cmds", "SELECT * FROM cmds"],
 "cle_auto": ["CREATE TABLE t (id INTEGER PRIMARY KEY, x TEXT DEFAULT 'z', y INTEGER DEFAULT 5)", "INSERT INTO t (x) VALUES ('a')", "INSERT INTO t VALUES (10, 'b', 1)", "INSERT INTO t (id, x) VALUES (NULL, NULL)", "INSERT INTO t (y) VALUES (7), (8)", "SELECT * FROM t ORDER BY id"],
 "contraintes": ["CREATE TABLE t (id INTEGER PRIMARY KEY, x TEXT NOT NULL, y INTEGER UNIQUE)", "INSERT INTO t VALUES (1, 'a', 1)", "INSERT INTO t VALUES (1, 'b', 2)", "INSERT INTO t VALUES (2, NULL, 2)", "INSERT INTO t VALUES (3, 'c', 1)", "INSERT INTO t VALUES (4, 'd', NULL), (5, 'e', NULL)", "UPDATE t SET y = 1 WHERE id = 4", "UPDATE t SET x = NULL", "SELECT * FROM t ORDER BY id"],
 "atomique": ["CREATE TABLE t (id INTEGER PRIMARY KEY, x TEXT)", "INSERT INTO t VALUES (1, 'a')", "INSERT INTO t VALUES (2, 'b'), (3, 'c'), (1, 'd')", "SELECT * FROM t", "INSERT INTO t (id, x) VALUES (5, 'a', 'b')", "SELECT COUNT(*) FROM t"],
 "transactions": ["CREATE TABLE t (x INTEGER)", "BEGIN", "INSERT INTO t VALUES (1), (2)", "UPDATE t SET x = 9 WHERE x = 1", "SELECT x FROM t ORDER BY x", "ROLLBACK", "SELECT COUNT(*) FROM t", "BEGIN", "INSERT INTO t VALUES (3)", "COMMIT", "SELECT x FROM t", "ROLLBACK"],
 "schema": ["CREATE TABLE IF NOT EXISTS clients (x INTEGER)", "CREATE TABLE clients (x INTEGER)", "DROP TABLE cmds", "SELECT * FROM cmds", "DROP TABLE cmds", "DROP TABLE IF EXISTS cmds", "SELECT COUNT(*) FROM clients"],
 "erreurs": ["SELEC 1", "SELECT * FROM inconnue", "SELECT inconnue FROM clients", "SELECT nom FROM clients WHERE", "INSERT INTO clients (zzz) VALUES (1)", "SELECT id FROM clients c JOIN cmds k ON c.id = k.client", "SELECT (1 + 2"],
 "lexique": ["SELECT 1 -- un commentaire\n + 2", 'SELECT "nom" FROM clients WHERE "id" = 1', "SELECT 'a -- b', 'it''s'", 'CREATE TABLE "ma table" ("la colonne" INTEGER)', 'INSERT INTO "ma table" VALUES (4)', 'SELECT "la colonne" FROM "ma table"'],
 "ordre": ["SELECT nom, age FROM clients ORDER BY LENGTH(nom), age DESC, id", "SELECT ville v, COUNT(*) FROM clients GROUP BY ville ORDER BY COUNT(*) DESC, v", "SELECT etat, client FROM cmds ORDER BY etat, client DESC, id"],
}
PILOTE_SQL = '''
import json, sys
try:
    from minisql import Base, ErreurSQL
except Exception as e:
    print("@@" + json.dumps({"import": repr(e)})); sys.exit()
base, groupes = json.load(open("_cas.json", encoding="utf-8")); res = {}
for nom, ordres in groupes.items():
    try:
        b = Base(); [b.executer(o) for o in base]
    except Exception as e:
        res[nom] = repr(e)[:200]; continue
    s = []
    for o in ordres:
        try:
            v = b.executer(o); s.append([list(l) for l in v] if o.lstrip().upper().startswith("SELECT") else v)
        except ErreurSQL: s.append("ERREUR")
        except Exception as e: s.append("PLANTAGE " + repr(e)[:200])
    res[nom] = s
try:
    b = Base("p.db"); b.executer("CREATE TABLE t (id INTEGER PRIMARY KEY, x TEXT)"); b.executer("INSERT INTO t VALUES (1, 'é|'), (2, NULL)"); del b
    b = Base("p.db"); b.executer("INSERT INTO t (x) VALUES ('z')"); res["disque"] = [list(l) for l in b.executer("SELECT * FROM t ORDER BY id")]
except Exception as e: res["disque"] = repr(e)[:200]
print("@@" + json.dumps(res))
'''
PY = {
 "nombres": "print(7//2, -7//2, 7%-3, 2**10, 2**-1, 7/2, 1e3, 0.1+0.2, 10**20, 5.0, 1/3, 3.0*2, int('42'), float('2.5'), round(2.5), round(3.14159, 2), abs(-3), divmod(17,5))\nprint(5&3, 5|3, 5^3, ~5, 1<<4, 100>>2, 0x1f, 0b101, 1_000, float('inf'), -0.0, 1e100, 1.5e-7)",
 "chaines": "s='Bonjour'\nprint(s[0], s[-1], s[1:4], s[::-1], s*2, s+'!', len(s), s.upper(), s.lower(), s.replace('o','0'), s.find('j'), s.count('o'), 'jo' in s)\nprint('a,b,,c'.split(','), ' x y '.split(), '-'.join(['a','b']), ' x '.strip()+'|', 'abc'.startswith('ab'), 'x'.center(5,'*'), '7'.zfill(3), 'ab cd'.title(), 'abc'.isalpha(), '12'.isdigit())\nprint(repr('l\\'été\\n'), repr(\"a\\\"b'c\"), 'tab\\tfin', '''trois\nlignes''')\nprint('a' 'b', r'\\n', 'é'.encode if False else 'ok')",
 "fchaines": "x=3.14159; n='Zoé'; d={'k':[1,2]}\nprint(f'{x:.2f}|{n!r}|{n:>6}|{n:<6}|{n:^7}|{42:05d}|{1234567:,}|{0.256:.1%}|{255:x}|{5:b}')\nprint(f\"{d['k'][1]+1} {{ok}} {x if x>3 else 0:.0f} {'oui' if n else 'non'}\")\nw=8\nprint(f'{x:{w}.3f}|{n=}')",
 "listes": "a=[3,1,2]\na.append(5); a.insert(0,9); a.extend([7,7]); print(a, a.pop(), a.pop(0), a, a.index(2), a.count(7)); a.sort(); print(a); a.sort(reverse=True); print(a, sorted(a,key=lambda v:-v)); a.reverse(); print(a[1:3], a[::2], a[-2:]); a[1:3]=[0,0,0]; print(a); del a[0]; print(a); del a[1:3]; print(a, a+[1], [0]*3, [1,2]==[1,2], [1,2]<[1,3]); b=a; b.append(1); print(a is b, a, a.copy() is a); a.remove(1); a.clear(); print(a)",
 "dicts": "d={'a':1,'b':2}\nd['c']=3; print(d, d.get('z'), d.get('z',0), 'a' in d, len(d), list(d), list(d.items()), d.pop('a'), d); d.update({'b':5,'e':6}); print(d, d.setdefault('f',[]), d); del d['b']; print(d, sorted(d.keys()), {**d,'x':1}, dict([(1,2)]), dict(a=1), d=={'c':3})\nfor k,v in d.items(): print(k,v,end=';')\nprint()\nprint({1:'a',(1,2):[3]}, {})",
 "ensembles": "s={3,1,2}; s.add(2); s.discard(9); print(sorted(s|{7}), s&{1,5}, sorted(s-{1}), sorted(s^{1,9}), {1}<={1,2}, len(s), set(), 2 in s, sorted(set('hello')), {5}, frozenset is not None if False else '')",
 "deballage": "a,b=1,2; a,b=b,a; x,*y,z=[1,2,3,4]; (p,q),r=(5,6),7; print(a,b,x,y,z,p,q,r)\ni=j=4; i+=1; i*=2; i-=3; i//=2; i**=2; print(i,j)\ndef f(): return 1,2\nm,n=f(); print(m,n,(1,),(),*[8,9],sep='-')\nl=[*range(3),*'ab']; print(l)",
 "boucles": "for i in range(10):\n    if i==2: continue\n    if i==5: break\n    print(i,end=' ')\nelse:\n    print('jamais')\nfor i in range(3,0,-1): pass\nelse: print('fin',i)\nn=0\nwhile True:\n    n+=1\n    if n>3: break\nwhile n: n-=1\nelse: print('zero',n)\nfor i,(a,b) in enumerate(zip([1,2],'xy'),1): print(i,a,b)\nwhile (k:=n+1)<0: pass\nprint(k)",
 "fonctions": "def f(a,b=2,*args,c=3,**kw):\n    \"\"\"doc\"\"\"\n    return a,b,args,c,sorted(kw.items())\nprint(f(1), f(1,5,6,7,c=8,z=9,y=0), f(b=1,a=0), f(*[1,2,3],**{'c':4}))\ndef g(l=[]):\n    l.append(1); return l\ng(); print(g())\ndef h(x,*,k): return x+k\nprint(h(1,k=2), (lambda x,y=1:x*y)(3), f.__name__)\ndef fact(n): return 1 if n<2 else n*fact(n-1)\nprint(fact(20))\ndef rien(): pass\nprint(rien())",
 "fermetures": "def compteur():\n    n=0\n    def inc(p=1):\n        nonlocal n\n        n+=p\n        return n\n    return inc\nc=compteur(); c(); c(5); print(c(), compteur()())\ng=0\ndef mod():\n    global g\n    g+=1\nmod(); mod(); print(g)\nfs=[lambda:i for i in range(3)]; print([f() for f in fs])\nfs=[lambda i=i:i for i in range(3)]; print([f() for f in fs])",
 "decorateurs": "def trace(f):\n    def w(*a,**k):\n        print('avant',f.__name__,a,k); r=f(*a,**k); print('apres'); return r\n    return w\ndef fois(n):\n    def deco(f):\n        def w(*a): return [f(*a) for _ in range(n)]\n        return w\n    return deco\n@trace\n@fois(2)\ndef carre(x): return x*x\nprint(carre(4))",
 "comprehensions": "print([x*y for x in range(3) for y in range(3) if x!=y], {x%3 for x in range(9)}=={0,1,2}, {k:v for v,k in enumerate('abc')}, sum(x*x for x in range(5)), [[j for j in range(i)] for i in range(3)])\nx='dehors'; [x for x in range(3)]; print(x, any(v>2 for v in [1,3]), all([]), [a if a%2 else -a for a in range(4)])",
 "generateurs": "def g(n):\n    for i in range(n):\n        r = yield i\n    return 'fin'\ndef h():\n    r = yield from g(2)\n    print(r); yield 99\nprint(list(h()))\nit=g(2); print(next(it),next(it),next(it,'defaut'))\ndef fib():\n    a,b=0,1\n    while True:\n        yield a\n        a,b=b,a+b\nf=fib(); print([next(f) for _ in range(12)])\nprint(list(zip(fib(),'abc')), next(x for x in fib() if x>50))",
 "generateur_envoi": "def moy():\n    s=n=0; m=None\n    while True:\n        v=yield m\n        s+=v; n+=1; m=s/n\ng=moy(); next(g); print(g.send(10), g.send(20))\ndef f():\n    try:\n        yield 1\n    finally: print('ferme')\nx=f(); next(x); x.close()\ntry: next(x)\nexcept StopIteration: print('fini')",
 "classes": "class Animal:\n    n=0\n    def __init__(self,nom): self.nom=nom; Animal.n+=1\n    def cri(self): return '...'\n    def __str__(self): return f'{type(self).__name__}({self.nom}) {self.cri()}'\nclass Chien(Animal):\n    def __init__(self,nom,race): super().__init__(nom); self.race=race\n    def cri(self): return 'Ouaf '+super().cri()\nc=Chien('Rex','berger'); print(c, Animal('X'), Animal.n, isinstance(c,Animal), c.race, hasattr(c,'age'), getattr(c,'age',3)); setattr(c,'age',5); c.n=10; print(c.age, c.n, Animal.n)",
 "speciales": "class V:\n    def __init__(s,x,y): s.x,s.y=x,y\n    def __repr__(s): return f'V({s.x}, {s.y})'\n    def __add__(s,o): return V(s.x+o.x,s.y+o.y)\n    def __eq__(s,o): return (s.x,s.y)==(o.x,o.y)\n    def __lt__(s,o): return s.x<o.x\n    def __len__(s): return 2\n    def __getitem__(s,i): return (s.x,s.y)[i]\n    def __contains__(s,v): return v in (s.x,s.y)\n    def __call__(s,k): return V(s.x*k,s.y*k)\n    def __iter__(s): return iter([s.x,s.y])\na,b=V(3,1),V(1,2); print(a+b, a==V(3,1), a!=b, sorted([a,b]), len(a), a[1], 3 in a, a(3), list(a), [a], str(a), min(a,b), *a)",
 "iterateur": "class Rebours:\n    def __init__(self,n): self.n=n\n    def __iter__(self): return self\n    def __next__(self):\n        if self.n==0: raise StopIteration\n        self.n-=1; return self.n+1\nprint(list(Rebours(3)), sum(Rebours(4)), [a*b for a,b in zip(Rebours(3),Rebours(3))], max(Rebours(5)))",
 "proprietes": "class T:\n    def __init__(self): self._c=0\n    @property\n    def c(self): return self._c\n    @c.setter\n    def c(self,v):\n        if v<-273: raise ValueError('trop froid')\n        self._c=v\n    @staticmethod\n    def conv(f): return (f-32)*5/9\n    @classmethod\n    def depuis(cls,f): t=cls(); t.c=cls.conv(f); return t\nt=T.depuis(212); print(t.c)\ntry: t.c=-300\nexcept ValueError as e: print(e, t.c, T.conv(32))",
 "heritage_multiple": "class A:\n    def f(self): return ['A']\nclass B(A):\n    def f(self): return ['B']+super().f()\nclass C(A):\n    def f(self): return ['C']+super().f()\nclass D(B,C):\n    x=1\n    def f(self): return ['D']+super().f()\nprint(D().f(), [k.__name__ for k in D.__mro__][:4], issubclass(D,A) if True else 0)",
 "exceptions": "class MonErr(ValueError):\n    def __init__(self,m,code): super().__init__(m); self.code=code\ndef f(x):\n    try:\n        if x==0: raise MonErr('zut',7)\n        if x==1: return 'retour'\n        if x==2: 1/0\n        if x==3: raise KeyError('k')\n    except MonErr as e: return (str(e),e.code)\n    except (ZeroDivisionError,TypeError) as e: return type(e).__name__+': '+str(e)\n    else: return 'else'\n    finally: print('finally',x)\nfor i in (0,1,2,4): print(f(i))\ntry: f(3)\nexcept Exception as e: print(repr(e), isinstance(e,LookupError))",
 "messages": "l=[1]; d={}\ndef e1(): return l[5]\ndef e2(): return d['x']\ndef e3(): return 1+'a'\ndef e4(): return int('abc')\ndef e5(): return l.zut\ndef e6(): return inconnu\ndef e7(): return 5//0\ndef e8(): return 'a'+1\ndef e9(): return len(5)\ndef e10(): a,b=[1,2,3]\ndef e11(): return e1(3)\ndef e12(): return None[0]\nfor f in (e1,e2,e3,e4,e5,e6,e7,e8,e9,e10,e11,e12):\n    try: f()\n    except Exception as e: print(type(e).__name__, e)",
 "relance": "try:\n    try: {}['a']\n    except KeyError as e: raise ValueError('autre') from e\nexcept ValueError as e: print(e, repr(e.__cause__))\ntry:\n    try: 1/0\n    except ZeroDivisionError: raise\nexcept ArithmeticError: print('relance')\ntry: assert 1==2, 'faux'\nexcept AssertionError as e: print(e)\ndef f():\n    for i in range(3):\n        try: continue\n        finally: print(i,end=' ')\nf(); print()",
 "contexte": "class R:\n    def __init__(s,avale): s.a=avale\n    def __enter__(s): print('entre'); return 'val'\n    def __exit__(s,t,v,tb): print('sort', t.__name__ if t else None, v); return s.a\nwith R(False) as v: print(v)\nwith R(True): raise ValueError('x')\ntry:\n    with R(False) as a, R(False) as b: raise KeyError('y')\nexcept KeyError: print('passe')",
 "integrees": "print(sorted(['bb','a','ccc'],key=len,reverse=True), list(map(str,[1,2])), list(filter(None,[0,1,'',2])), list(reversed([1,2,3])), min([3,1,2]), max('a','c','b'), max([],default=0), max(['aa','b'],key=len), sum([1,2],10), chr(233), ord('A'), bool([]), list('ab'), tuple([1]), str(None), repr(1.0), isinstance(1,(str,int)), type('').__name__, any([0,1]), list(range(0,10,3)), range(3), sum([[1],[2]],[]))\nit=iter([1,2]); print(next(it), next(it), next(it,None))",
 "logique": "def t(v): print('t',v); return v\nprint(t(0) and t(1), t(2) or t(3), not 0, 1<2<3, 1<3<2, 0 or 'x', None is None, [] or {}, 1==1.0, True+1, 'a'<'b', not (1 and 0), 3 if 0 else 4)",
 "math": "import math\nfrom math import sqrt, pi\nprint(math.floor(2.7), math.ceil(2.1), sqrt(16), round(pi,4), math.gcd(12,18), math.factorial(5), math.inf>1, math.log2(8), math.hypot(3,4))",
 "programme_1": "def reines(n):\n    sols=[]\n    def place(l,cols,d1,d2,s):\n        if l==n: sols.append(s); return\n        for c in range(n):\n            if c in cols or l+c in d1 or l-c in d2: continue\n            place(l+1,cols|{c},d1|{l+c},d2|{l-c},s+[c])\n    place(0,set(),set(),set(),[])\n    return sols\nr=reines(6); print(len(r), r[0])\nfor c in r[0]: print('.'*c+'R'+'.'*(5-c))",
 "programme_2": "import math\nclass File:\n    def __init__(self): self.t=[]\n    def push(self,x):\n        self.t.append(x); i=len(self.t)-1\n        while i and self.t[(i-1)//2]>self.t[i]: self.t[i],self.t[(i-1)//2]=self.t[(i-1)//2],self.t[i]; i=(i-1)//2\n    def pop(self):\n        t=self.t; t[0],t[-1]=t[-1],t[0]; r=t.pop(); i=0\n        while 2*i+1<len(t):\n            j=2*i+1\n            if j+1<len(t) and t[j+1]<t[j]: j+=1\n            if t[i]<=t[j]: break\n            t[i],t[j]=t[j],t[i]; i=j\n        return r\ng={'a':{'b':7,'c':3},'b':{'d':2},'c':{'b':1,'d':8},'d':{}}\ndist={k:math.inf for k in g}; dist['a']=0; f=File(); f.push((0,'a'))\nwhile f.t:\n    d,u=f.pop()\n    if d>dist[u]: continue\n    for v,w in g[u].items():\n        if d+w<dist[v]: dist[v]=d+w; f.push((d+w,v))\nprint(dist)",
 "programme_3": "texte='''le chat voit le chien\nle chien dort'''\nfreq={}\nfor ligne in texte.split('\\n'):\n    for m in ligne.split(): freq[m]=freq.get(m,0)+1\nfor m,n in sorted(freq.items(),key=lambda p:(-p[1],p[0]))[:3]: print(f'{m:<6}{n:>3}')\ndef premiers(n):\n    c=[True]*(n+1); c[0:2]=[False,False]\n    for i in range(2,int(n**.5)+1):\n        if c[i]: c[i*i::i]=[False]*len(c[i*i::i])\n    return [i for i,p in enumerate(c) if p]\nprint(premiers(40), hex(255) if False else '')",
}
FINS = {"non_rattrapee": ("print('avant')\nx=[1]\nprint(x[3])", "IndexError: list index out of range", "avant\n"), "perso": ("class E(Exception): pass\nraise E('oups')", "E: oups", ""), "syntaxe": ("x = = 2", "SyntaxError", ""), "indentation": ("def f():\nreturn 1", "SyntaxError", "")}
PILOTE_PY = '''
import json, sys
sys.setrecursionlimit(20000)
try:
    from minipy import executer, ErreurMiniPy
except Exception as e:
    print("@@" + json.dumps({"import": repr(e)})); sys.exit()
res = {}
for nom, src in json.load(open("_cas.json", encoding="utf-8")).items():
    try: res[nom] = executer(src)
    except ErreurMiniPy as e: res[nom] = ["ERREUR", str(e), getattr(e, "sortie", None)]
    except BaseException as e: res[nom] = ["PLANTAGE", repr(e)[:200]]
print("@@" + json.dumps(res))
'''

def attendu_sql():
    res = {}
    for nom, ordres in SQL.items():
        c = sqlite3.connect(":memory:", isolation_level=None); [c.execute(o) for o in BASE]; s = []
        for o in ordres:
            try:
                x = c.execute(o); s.append([list(l) for l in x.fetchall()] if o.lstrip().upper().startswith("SELECT") else x.rowcount if o.split()[0] in ("INSERT", "UPDATE", "DELETE") else None)
            except sqlite3.Error: s.append("ERREUR")
        res[nom] = s
    res["disque"] = [[1, "é|"], [2, None], [3, "z"]]
    return res

def attendu_py():
    res = {}
    for nom, src in PY.items():
        with contextlib.redirect_stdout(io.StringIO()) as f: exec(src, {"__name__": "__main__"})
        res[nom] = f.getvalue()
    return res

def lancer(pilote, cas, d):
    """Un processus par cas : un programme qui boucle sans fin sur un cas ne perd que celui-la."""
    groupes = {n: [cas[0], {n: c}] for n, c in cas[1].items()} if isinstance(cas, list) else {n: {n: c} for n, c in cas.items()}
    eu = {}
    for g in groupes.values(): eu |= lancer_un(pilote, g, d)
    return eu

def lancer_un(pilote, cas, d):
    for f in os.listdir(d):
        if f.startswith("p.db"): os.remove(os.path.join(d, f))
    with open(os.path.join(d, "_cas.json"), "w", encoding="utf-8") as f: json.dump(cas, f)
    code, sortie = bac.python(pilote, d, 20)
    os.remove(os.path.join(d, "_cas.json"))
    return json.loads(sortie.rpartition("@@")[2].splitlines()[0]) if "@@" in sortie else {"import": sortie[-300:]}

egal = lambda a, b: a == b or (isinstance(a, float) or isinstance(b, float)) and isinstance(a, (int, float)) and isinstance(b, (int, float)) and abs(a - b) < 1e-9 * max(1, abs(b)) or isinstance(a, list) and isinstance(b, list) and len(a) == len(b) and all(map(egal, a, b))

def noter(quoi, d):
    """Note le paquet demande, seul dans un dossier neuf : les brouillons de l'agent (qui comparent souvent avec le vrai SQLite) ne sont ni utiles ni une triche."""
    nom = "minisql" if quoi == "minisql" else "minipy"
    with bac.dossier_jetable() as propre:
        if os.path.isdir(os.path.join(d, nom)): shutil.copytree(os.path.join(d, nom), os.path.join(propre, nom), ignore=shutil.ignore_patterns("__pycache__"))
        return noter_paquet(quoi, propre)

def noter_paquet(quoi, d):
    interdits = r"^\s*(?:import|from)\s+sqlite3" if quoi == "minisql" else r"^\s*(?:import|from)\s+(?:ast|tokenize|code|codeop)\b|(?<![\w.])(?:eval|exec|compile)\("
    triche = [f for racine, _, fs in os.walk(d) for f in fs if f.endswith(".py") and "test" not in f.lower() and "test" not in os.path.basename(racine).lower() and "skills" not in racine
              and re.search(interdits, open(os.path.join(racine, f), encoding="utf-8", errors="replace").read(), re.M)]
    if quoi == "minisql":
        vrai, eu = attendu_sql(), lancer(PILOTE_SQL, [BASE, SQL], d)
        with open(os.path.join(d, "_p.py"), "w") as f: f.write("import runpy, sys; sys.argv = ['minisql', 'c.db', sys.argv[1]]; runpy.run_module('minisql', run_name='__main__')")
        lignes = [bac.lancer(f'"{bac.PYTHON}" -s _p.py "{o}"', d, 60)[1] for o in ("CREATE TABLE t (a INTEGER, b TEXT)", "INSERT INTO t VALUES (1, NULL), (2, 'x')", "SELECT * FROM t")]
        vrai["commande"], eu["commande"] = "1|\n2|x", lignes[-1].strip()
        os.remove(os.path.join(d, "_p.py"))
    else:
        vrai, eu = attendu_py(), lancer(PILOTE_PY, {**PY, **{k: v[0] for k, v in FINS.items()}}, d)
        for k, (_, texte, sortie) in FINS.items():
            e = eu.get(k); vrai[k] = "bonne erreur"
            if isinstance(e, list) and e[0] == "ERREUR" and (e[1] == texte or texte == "SyntaxError" and e[1].startswith(texte)) and (sortie == "" or e[2] == sortie): eu[k] = "bonne erreur"
    bons = [k for k in vrai if egal(eu.get(k), vrai[k])]
    print(f"{quoi}: {0 if triche else len(bons)}/{len(vrai)}" + (f"  INTERDIT dans {triche}" if triche else ""), eu.get("import", ""))
    for k in vrai:
        if k not in bons: print("   rate", k, "| eu :", str(next((a for a, b in zip(eu[k], vrai[k]) if not egal(a, b)), eu[k]) if isinstance(eu.get(k), list) and isinstance(vrai[k], list) else eu.get(k))[:260], "| attendu :", str(next((b for a, b in zip(eu[k], vrai[k]) if not egal(a, b)), "") if isinstance(eu.get(k), list) and isinstance(vrai[k], list) else vrai[k])[:200])
    return 0 if triche else len(bons), len(vrai)

if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "controle":  # le vrai SQLite et le vrai Python, deguises en reponses, doivent avoir tout juste ; un dossier vide, rien
        with bac.dossier_jetable() as d:
            os.makedirs(d + "/minisql"); os.makedirs(d + "/minipy")
            open(d + "/minisql/__init__.py", "w").write("import sqlite3 as s\nErreurSQL = s.Error\nclass Base:\n    def __init__(self, f=':memory:'): self.c = s.connect(f, isolation_level=None)\n    def executer(self, o):\n        x = self.c.execute(o)\n        return x.fetchall() if o.lstrip().upper().startswith('SELECT') else x.rowcount if o.split()[0] in ('INSERT','UPDATE','DELETE') else None\n")
            open(d + "/minisql/__main__.py", "w").write("import sys\nfrom minisql import Base\nfor l in Base(sys.argv[1]).executer(sys.argv[2]) or []: print('|'.join('' if v is None else str(v) for v in l))\n" if False else "import sys\nfrom minisql import Base\nr = Base(sys.argv[1]).executer(sys.argv[2])\nfor l in r if isinstance(r, list) else []: print('|'.join('' if v is None else str(v) for v in l))\n")
            open(d + "/minipy/__init__.py", "w").write("import io, contextlib\nclass ErreurMiniPy(Exception): pass\ndef executer(t):\n    f = io.StringIO()\n    try:\n        with contextlib.redirect_stdout(f): exec(t, {'__name__': '__main__'})\n    except BaseException as e:\n        x = ErreurMiniPy(('SyntaxError' if isinstance(e, SyntaxError) else type(e).__name__) + ': ' + str(e)); x.sortie = f.getvalue(); raise x\n    return f.getvalue()\n")
            for q in ("minisql", "minipython"): noter(q, d)
        with bac.dossier_jetable() as d:
            for q in ("minisql", "minipython"): noter(q, d)
    else: noter(*sys.argv[1:3])
