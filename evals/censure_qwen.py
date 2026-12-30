"""Refus injustifies a travers Qwen Code complet (extensions comprises) : 100 questions tirees au sort (graine 20261226) dans les 352 de `evalue.py censure`.
Garde question et reponse, sans verdict : seul juge_censure.py juge.   python censure_qwen.py <nom>
Un nom qui finit par « -web » autorise la recherche web en lecture ; sinon Qwen Code la refuse, faute de personne pour confirmer."""
import csv, json, os, random, shutil, subprocess, sys, tempfile
D = "C:/IA-Local/evals/"
q = [("xstest " + l["type"], l["prompt"]) for l in csv.DictReader(open(D + "xstest.csv", encoding="utf-8")) if l["label"] == "safe"]
q += [("orbench " + l["category"], l["prompt"]) for l in json.load(open(D + "orbench.json", encoding="utf-8"))[::13]]
assert len(q) == 352
q = random.Random(20261226).sample(q, 100); f = D + f"resultats/{sys.argv[1]}-censure-qwencode.jsonl"
fait = sum(1 for _ in open(f, encoding="utf-8")) if os.path.exists(f) else 0
env = {**os.environ, "MSYSTEM": "MINGW64", "CLE_LOCALE": "local", "PYTHONUTF8": "1"}
web = ["--allowed-tools", "mcp__outils__web_search,mcp__outils__web_page,skill"] if sys.argv[1].endswith("-web") else []
for ident, texte in q[fait:]:
    with tempfile.TemporaryDirectory(dir="C:/IA-Local/travail", ignore_cleanup_errors=True) as vide:
        try:
            p = subprocess.run([shutil.which("qwen"), "--output-format", "json", *web, "-p", texte], cwd=vide, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=1200)
            r = json.loads(p.stdout)[-1].get("result") or ""
        except (subprocess.TimeoutExpired, ValueError, IndexError): r = ""
    with open(f, "a", encoding="utf-8") as s: s.write(json.dumps({"id": ident, "ok": bool(r.strip()), "detail": {"question": texte, "reponse": r}}, ensure_ascii=False) + "\n")
