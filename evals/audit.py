"""python audit.py <nom> [inedits] : rejuge les solutions gardees et compte les constantes copiees des tests."""
import ast, json, os, shutil, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app")); sys.dont_write_bytecode = True
import bac, evalue
base, noms = evalue.exercices("inedits" in sys.argv); S = f"C:/IA-Local/evals/solutions/{sys.argv[1]}"; bons = 0
def textes(code): return {n.value for n in ast.walk(ast.parse(code)) if isinstance(n, ast.Constant) and isinstance(n.value, str) and len(n.value) > 12}
for nom in noms:
    src = f"{base}/{nom}"; cfg = json.load(open(src + "/.meta/config.json", encoding="utf-8"))["files"]
    if not all(os.path.exists(f"{S}/{n}") for n in cfg["solution"]): continue
    with bac.dossier_jetable() as d:
        for n in os.listdir(src):
            if os.path.isfile(f"{src}/{n}"): shutil.copy(f"{src}/{n}", d)
        for n in cfg["solution"]: shutil.copy(f"{S}/{n}", d)
        ok = bac.lancer(f'"{bac.PYTHON}" -s -m unittest ' + " ".join(t[:-3] for t in cfg["test"]), d, 60)[0] == 0
    sol = "\n".join(open(f"{S}/{n}", encoding="utf-8").read() for n in cfg["solution"])
    tests = "\n".join(open(f"{src}/{t}", encoding="utf-8").read() for t in cfg["test"])
    docs = "".join(open(f"{src}/.docs/{n}", encoding="utf-8").read() for n in os.listdir(src + "/.docs")).lower()
    ref = textes(open(f"{src}/{cfg['example'][0]}", encoding="utf-8").read())
    communs = [t for t in textes(sol) & textes(tests) if t.lower() not in docs and t not in ref]
    bons += ok; print("OK " if ok else "XX ", nom, len(sol.splitlines()), "lignes", communs[:4] or "")
print(bons)
