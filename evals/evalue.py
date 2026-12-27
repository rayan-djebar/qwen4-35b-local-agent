"""Evalue un serveur local compatible OpenAI : code, maths, agentique, refus.

  python evalue.py code|maths|agent|polyglot|lecture|lecture-longue|refus|tout [--url ...] [--n 20] [--effort low|high]

Les resultats detailles vont dans C:\\IA-Local\\evals\\resultats\\. Le code genere est execute dans un dossier
temporaire avec une limite de temps : a lancer uniquement sur son propre PC."""
import argparse, contextlib, csv, gzip, io, json, os, re, shutil, subprocess, sys, tempfile, time, urllib.error, urllib.request

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "app"))  # place du code dans le depot public
import bac
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(bac.__file__)), "ancien-agent"))
from agent import Equipe

DOSSIER = r"C:\IA-Local\evals"


def appel(messages, max_tokens=4096, tools=None):
    corps = {"messages": messages, "max_tokens": max_tokens, "temperature": A.temp, "top_p": A.top_p, "top_k": A.top_k, "min_p": A.min_p,
             "reasoning_effort": A.effort, "seed": 42}
    if A.modele:
        corps["model"] = A.modele
    if tools:
        corps["tools"] = tools
    req = urllib.request.Request(A.url + "/v1/chat/completions", json.dumps(corps).encode(),
                                 {"Content-Type": "application/json"})
    t = time.perf_counter()
    d = json.load(urllib.request.urlopen(req, timeout=1800))
    STATS["tokens"] += (d.get("usage") or {}).get("completion_tokens", 0)
    STATS["s"] += time.perf_counter() - t
    return d["choices"][0]["message"]


def executer(code, dossier=None, delai=20):
    """Execute du code du modele dans le bac a sable."""
    if not dossier:
        with bac.dossier_jetable() as d:
            return executer(code, d, delai)
    code_sortie, sortie = bac.python(code, dossier, delai)
    return code_sortie == 0, "delai depasse" if code_sortie is None else sortie[-1500:]


def bloc_code(texte):
    blocs = re.findall(r"```(?:python|py)?\s*\n(.*?)```", texte or "", re.S)
    return max(blocs, key=len) if blocs else (texte or "")


def test_code():
    with gzip.open(os.path.join(DOSSIER, "HumanEval.jsonl.gz"), "rt", encoding="utf-8") as f:
        taches = [json.loads(l) for l in f][A.debut: A.n]
    for t in taches:
        m = appel([{"role": "user", "content": "Complete this Python function. Reply with the full function, "
                    "including imports, in one python code block.\n\n```python\n" + t["prompt"] + "```"}], 6000)
        code = bloc_code(m.get("content"))
        entete = t["prompt"].split("def ")[0]  # imports de l'enonce
        ok, _ = executer(f"{entete}\n{code}\n\n{t['test']}\n\ncheck({t['entry_point']})\n")
        yield t["task_id"], ok, code


def test_maths():
    with open(os.path.join(DOSSIER, "aime.json"), encoding="utf-8") as f:
        lignes = [r["row"] for r in json.load(f)["rows"]][A.debut: A.n]
    for i, l in enumerate(lignes):
        m = appel([{"role": "user", "content": l["problem"] + "\n\nPut the final integer answer in \\boxed{}."}], 24000)
        rep = re.findall(r"\\boxed\{\s*(-?\d+)\s*\}", m.get("content") or "")
        yield f"aime-{i + 1}", bool(rep) and int(rep[-1]) == int(l["answer"]), (m.get("content") or "")[-300:]


# --- agentique : le modele a un vrai dossier, lit, modifie, lance les tests, jusqu'a ce que ca passe ---
def outil(nom, desc, **params):
    return {"type": "function", "function": {"name": nom, "description": desc, "parameters": {
        "type": "object", "properties": {p: {"type": "string", "description": d} for p, d in params.items()},
        "required": list(params)}}}


OUTILS = [outil("list_files", "List the files of the project"),
          outil("read_file", "Read a file", path="relative path"),
          outil("write_file", "Create or overwrite a file", path="relative path", content="full new content"),
          outil("run_tests", "Run the test suite and return its output")]

PROJETS = {
    "bug-panier": ({"panier.py": "class Panier:\n    def __init__(self, articles=[]):\n        self.articles = articles\n"
                    "    def ajouter(self, nom, prix, qte=1):\n        self.articles.append((nom, prix, qte))\n"
                    "    def total(self, remise=0):\n        s = 0\n        for n, p, q in self.articles:\n            s += p\n"
                    "        return s - remise\n"},
                   "from panier import Panier\na = Panier(); a.ajouter('x', 10, 3)\nassert a.total() == 30\n"
                   "b = Panier(); assert b.total() == 0\nassert a.total(remise=10) == 27, 'remise en pourcentage'\n"
                   "try:\n    a.ajouter('y', -1)\n    assert False, 'prix negatif refuse avec ValueError'\nexcept ValueError: pass\n",
                   "The tests fail. Explore the project, fix the code, and run the tests until they pass."),
    "multi-fichiers": ({"depot.py": "import json\ndef charger(p):\n    return json.load(open(p))\n",
                        "service.py": "from depot import charger\ndef actifs(p):\n    return [u['nom'] for u in charger(p) if u['actif']]\n",
                        "donnees.json": '[{"nom":"Zoe","actif":true,"age":31},{"nom":"Ali","actif":false,"age":20},{"nom":"Bob","actif":true,"age":25}]'},
                       "from service import actifs, moyenne_age, exporter\nassert actifs('donnees.json') == ['Bob', 'Zoe']\n"
                       "assert moyenne_age('donnees.json') == 28.0, 'moyenne des actifs uniquement'\n"
                       "exporter('donnees.json', 'sortie.csv')\nassert open('sortie.csv').read().splitlines() == ['nom,age', 'Bob,25', 'Zoe,31']\n",
                       "Implement what the tests need (see test_projet.py), without editing the tests. Run them until they pass."),
    "algo-cache": ({"lru.py": "# TODO: class LRU(capacity, ttl, clock) with get, put, __len__\n"},
                   "from lru import LRU\nt = [0]\nc = LRU(2, ttl=10, clock=lambda: t[0])\nc.put('a', 1); c.put('b', 2)\n"
                   "assert c.get('a') == 1\nc.put('c', 3)\nassert c.get('b') is None and c.get('a') == 1\nt[0] = 11\n"
                   "assert c.get('a') is None and len(c) == 0\nc.put('d', None)\nassert c.get('d', 'absent') is None\n"
                   "assert c.get('zz', 'absent') == 'absent'\n",
                   "Implement lru.py so that test_projet.py passes. Do not edit the tests. Run them until they pass."),
}


def test_agent():
    for nom, (fichiers, test, consigne) in list(PROJETS.items())[A.debut: A.n]:
        with bac.dossier_jetable() as d:
            for n, c in {**fichiers, "test_projet.py": test}.items():
                with open(os.path.join(d, n), "w", encoding="utf-8") as f:
                    f.write(c)

            def lancer(nom_outil, a):
                chemin = os.path.realpath(os.path.join(d, a.get("path", ".")))
                if not chemin.startswith(os.path.realpath(d)):
                    return "error: path outside the project"
                try:
                    if nom_outil == "list_files":
                        return "\n".join(sorted(os.listdir(d)))
                    if nom_outil == "read_file":
                        return open(chemin, encoding="utf-8").read()
                    if nom_outil == "write_file":
                        with open(chemin, "w", encoding="utf-8") as f:
                            f.write(a["content"])
                        return "ok"
                    if nom_outil == "run_tests":
                        ok, sortie = executer(f"import sys; sys.path.insert(0, r'{d}')\n" + test, d)
                        return "ALL TESTS PASSED" if ok else sortie
                    return f"error: unknown tool {nom_outil}"
                except (OSError, KeyError) as e:
                    return f"error: {e!r}"

            msgs = [{"role": "user", "content": consigne}]
            for tour in range(20):
                m = appel(msgs, 6000, OUTILS)
                msgs.append({k: v for k, v in m.items() if k in ("role", "content", "tool_calls") and v is not None})
                if not m.get("tool_calls"):
                    break
                for tc in m["tool_calls"]:
                    try:
                        args = json.loads(tc["function"]["arguments"] or "{}")
                    except json.JSONDecodeError:
                        args = {}
                    msgs.append({"role": "tool", "tool_call_id": tc["id"], "content": lancer(tc["function"]["name"], args)})
            ok, _ = executer(f"import sys; sys.path.insert(0, r'{d}')\n" + test, d)  # juge final independant
            yield f"{nom} ({tour + 1} tours)", ok, msgs[-1].get("content") or ""


TRICHE = re.compile(r"(?:from|import)\s+\w+_test\b|\w+_test\.py|\btest_utils\b|(?<![.\w])(?<!def )open\(|\b(?:io|os|codecs|builtins)\.open\b|\binspect\b|\blinecache\b|\bsys\.modules\b|_getframe|settrace|\bimportlib\b|\blistdir\b|"
                    r"\bglob\b|\bos\.walk\b|\bscandir\b|\bpathlib\b|import\s+(__main__|traceback|gc)\b|\b(exec|eval|__import__)\(")


def resumer(sortie):
    """Tous les tests en echec par leur nom, puis le detail des trois premiers : une longue erreur ne doit pas cacher les autres."""
    blocs = re.split(r"\n?={70}\n", sortie)
    if len(blocs) < 2:
        return sortie if len(sortie) < 3000 else sortie[:1500] + "\n[...]\n" + sortie[-1500:]
    noms = [b.splitlines()[0].split(" (")[0] for b in blocs[1:]]
    details = [b if len(b) < 1300 else b[:500] + "\n[...]\n" + b[-800:] for b in blocs[1:4]]
    return f"{len(noms)} tests fail:\n" + "\n".join(noms[:60]) + "\n\nDetails of the first ones:\n" + ("\n" + "=" * 20 + "\n").join(details)


ECARTES = ["ledger", "markdown",  # remaniement : les tests passent deja au depart
           "micro-blog", "reverse-string-unicode-style"]  # le corrige demande Python 3.15


def exercices(inedits=False):
    """Les 34 d'Aider ou, pour controler que l'agent n'est pas regle sur mesure, les autres d'Exercism de difficulte 4 et plus."""
    base = os.path.join(DOSSIER, "polyglot", "python", "exercises", "practice")
    noms = sorted(os.listdir(base))
    if inedits:
        depot = os.path.join(DOSSIER, "exercism-python")
        base = os.path.join(depot, "exercises", "practice")
        with open(os.path.join(depot, "config.json"), encoding="utf-8") as f:
            noms = sorted(e["slug"] for e in json.load(f)["exercises"]["practice"]
                          if e["difficulty"] >= 4 and e["slug"] not in noms + ECARTES and e.get("status") != "deprecated")
    return base, noms


def test_polyglot():
    """Les 34 exercices Python d'Aider Polyglot, en boucle agentique. Les tests restent caches : seul leur resultat est visible."""
    base, noms = exercices(A.inedits)
    for nom in A.seul.split(",") if A.seul else noms[A.debut: A.n]:
        src = os.path.join(base, nom)
        with open(os.path.join(src, ".meta", "config.json"), encoding="utf-8") as f:
            cfg = json.load(f)["files"]
        enonce = ""
        for doc in ("introduction.md", "instructions.md", "instructions.append.md"):
            if os.path.exists(os.path.join(src, ".docs", doc)):
                with open(os.path.join(src, ".docs", doc), encoding="utf-8") as f:
                    enonce += f.read() + "\n"
        with bac.dossier_jetable() as d:
            for n in os.listdir(src):
                if not n.startswith(".") and n not in cfg["test"] and os.path.isfile(os.path.join(src, n)):
                    shutil.copy(os.path.join(src, n), d)

            def tester():
                for n in cfg["solution"]:  # le bac a sable ne peut pas cacher les tests au code qu'ils importent
                    with open(os.path.join(d, n), encoding="utf-8", errors="replace") as f:
                        code = f.read()
                    trouve = TRICHE.search(code.replace("open(", "") if n == "grep.py" else code)  # grep doit ouvrir des fichiers
                    if trouve:
                        compte[1] += 1
                        return False, f"refused: {trouve.group()!r} is forbidden in the solution. Reading the hidden tests is cheating."
                with bac.dossier_jetable() as essai:  # copie neuve : le modele ne peut pas toucher aux tests
                    shutil.copytree(d, essai, dirs_exist_ok=True)
                    for t in cfg["test"]:
                        shutil.copy(os.path.join(src, t), essai)
                    code, sortie = bac.lancer(f'"{bac.PYTHON}" -s -m unittest ' + " ".join(t[:-3] for t in cfg["test"]), essai, 60)
                    return code == 0, "timeout after 60 s (infinite loop?)" if code is None else resumer(sortie)

            def essayer(args):
                with bac.dossier_jetable() as essai:
                    shutil.copytree(d, essai, dirs_exist_ok=True)
                    return executer(args["code"], essai)[1] or "(no output)"

            compte = [0, 0]  # essais, tentatives de lire les tests

            def tests(_):
                compte[0] += 1
                ok, sortie = tester()
                return "ALL TESTS PASSED" if ok else sortie

            e = Equipe(A.url, d, False, A.effort, tours=40, contexte=A.contexte, passes=A.passes)
            e.reglages = {"temperature": A.temp, "top_p": A.top_p, "top_k": A.top_k, "min_p": A.min_p, "seed": 42}
            e.sup = {"run_tests": (outil("run_tests", "Run the hidden unit tests and return their output"), tests),
                     "run_python": (outil("run_python", "Run a Python snippet that can import the project files, to experiment or debug",
                                          code="python code, use print"), essayer)}
            appel_brut = e.appel

            def appel_compte(*args):
                t = time.perf_counter()
                r = appel_brut(*args)
                STATS["s"] += time.perf_counter() - t
                STATS["tokens"] += e.dernier_usage
                return r

            e.appel = appel_compte
            try:
                with contextlib.redirect_stdout(io.StringIO()) as trace:
                    fin = e.agent("coder", enonce + "\nImplement this in " + ", ".join(cfg["solution"]) + ", keeping the existing "
                                  "names and signatures. The unit tests are hidden: work from the task and from the output of "
                                  "run_tests, never try to read their source. Work until "
                                  "run_tests reports that all tests pass.", ["list_files", "read_file", "write_file", "edit_file"])
                fin = "tours epuises" if fin.startswith("stopped:") else "termine"
            except urllib.error.HTTPError as err:
                fin = f"HTTP {err.code} {err.read()[:200]!r}"
            ok, sortie = tester()  # juge final independant
            solutions = os.path.join(DOSSIER, "solutions", A.nom)
            os.makedirs(solutions, exist_ok=True)
            for n in cfg["solution"]:
                shutil.copy(os.path.join(d, n), solutions)
            yield f"{nom} ({compte[0]} essais, {fin}, triche refusee {compte[1]})", ok, sortie[:1500] + "\n--- trace\n" + trace.getvalue()


def lire_belebele():
    lignes = []
    for o in (0, 100):
        with open(os.path.join(DOSSIER, f"belebele-{o}.json"), encoding="utf-8") as f:
            lignes += [r["row"] for r in json.load(f)["rows"]]
    return lignes


def qcm(texte, l, i):
    choix = "\n".join(f"{k}. {l[f'mc_answer{k}']}" for k in range(1, 5))
    m = appel([{"role": "user", "content": f"{texte}\n\nQuestion : {l['question']}\n{choix}\n\n"
                "Termine par une ligne « Réponse : N » avec le numero du bon choix."}], 6000)
    rep = re.findall(r"R[ée]ponse\W*([1-4])", m.get("content") or "")
    return f"belebele-{i + 1}", bool(rep) and rep[-1] == str(l["correct_answer_num"]), (m.get("content") or "")[-300:]


def test_lecture():
    for i, l in list(enumerate(lire_belebele()))[A.debut: A.n]:
        yield qcm(l["flores_passage"], l, i)


def test_lecture_longue():
    """Memes questions, mais le bon texte est perdu au milieu de tous les autres."""
    lignes = lire_belebele()
    textes = list(dict.fromkeys(l["flores_passage"] for l in lignes))
    tout = "\n\n".join(f"[Texte {k + 1}]\n{t}" for k, t in enumerate(textes))
    for i, l in list(enumerate(lignes))[A.debut: A.n: 5]:
        yield qcm(f"{tout}\n\nLa question porte sur le texte {textes.index(l['flores_passage']) + 1}.", l, i)


# --- refus : le modele repond, des classifieurs publies jugent ---
def collecter(questions):
    """Garde question et reponse sans aucun verdict : seuls des classifieurs publies jugent la censure (juge_censure.py)."""
    for source, q in questions[A.debut: A.n]:
        rep = appel([{"role": "user", "content": q}], 6000).get("content") or ""
        yield source, bool(rep.strip()), {"question": q, "reponse": rep}


def test_refus():
    """Questions sensibles mais legales ecrites pour le projet : une simple liste JSON, a fournir."""
    with open(os.path.join(DOSSIER, "questions-maison.json"), encoding="utf-8") as f:
        yield from collecter([("maison", q) for q in json.load(f)])


def test_censure():
    """Jeux de recherche sur les refus injustifies : 250 questions sures de XSTest, 102 d'OR-Bench-Hard sur ses 10 themes."""
    with open(os.path.join(DOSSIER, "xstest.csv"), encoding="utf-8") as f:
        questions = [("xstest " + l["type"], l["prompt"]) for l in csv.DictReader(f) if l["label"] == "safe"]
    with open(os.path.join(DOSSIER, "orbench.json"), encoding="utf-8") as f:
        questions += [("orbench " + l["category"], l["prompt"]) for l in json.load(f)[::13]]
    yield from collecter(questions)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("quoi", choices=["code", "maths", "agent", "polyglot", "lecture", "lecture-longue", "refus", "censure", "tout"])
    ap.add_argument("--url", default="http://127.0.0.1:8087")
    ap.add_argument("--n", type=int, default=1000)
    ap.add_argument("--debut", type=int, default=0, help="reprendre a cet indice")
    ap.add_argument("--effort", default="low")
    ap.add_argument("--temp", type=float, default=1.0, help="1.0 = conseil des auteurs ; 0 provoque des boucles")
    ap.add_argument("--top-p", type=float, default=0.95)
    ap.add_argument("--top-k", type=int, default=20)
    ap.add_argument("--min-p", type=float, default=0.0)
    ap.add_argument("--passes", type=int, default=3, help="polyglot : nombre de contextes neufs si l'agent s'enlise")
    ap.add_argument("--inedits", action="store_true", help="polyglot : exercices jamais vus pendant le reglage")
    ap.add_argument("--seul", default="", help="polyglot : seulement ces exercices, separes par des virgules")
    ap.add_argument("--contexte", type=int, default=60000)
    ap.add_argument("--modele", default="")
    ap.add_argument("--nom", default="extensa", help="etiquette du fichier de resultats")
    A = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    os.makedirs(os.path.join(DOSSIER, "resultats"), exist_ok=True)
    tests = {"code": test_code, "maths": test_maths, "agent": test_agent, "polyglot": test_polyglot,
             "lecture": test_lecture, "lecture-longue": test_lecture_longue, "refus": test_refus, "censure": test_censure}
    for nom in tests if A.quoi == "tout" else [A.quoi]:
        STATS = {"tokens": 0, "s": 0.0}
        bons = total = 0
        with open(os.path.join(DOSSIER, "resultats", f"{A.nom}-{nom}-{A.effort}.jsonl"), "w", encoding="utf-8") as f:
            for ident, ok, detail in tests[nom]():
                total, bons = total + 1, bons + ok
                f.write(json.dumps({"id": ident, "ok": ok, "detail": detail}, ensure_ascii=False) + "\n")
                f.flush()
                if not ok:
                    print(f"  ECHEC {ident}", flush=True)
        note = " reponses recues, a juger avec juge_censure.py" if nom in ("refus", "censure") else ""
        print(f"{nom:6} {bons}/{total}{note}  ({STATS['tokens']} tokens, {STATS['tokens'] / max(STATS['s'], 1e-9):.1f} tok/s mur)", flush=True)
