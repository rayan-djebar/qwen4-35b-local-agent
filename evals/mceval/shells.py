"""Epreuves Bash et PowerShell de McEval (github.com/MCEVAL/McEval) : enonces et tests d'origine, une seule reponse par epreuve.
Execution par ce script, dans un conteneur sans reseau, car le lanceur d'origine lit un champ inexistant (exit_code) et compte un depassement de temps comme reussi en Bash.
  python shells.py controle | vide | <nom>"""
import json, os, re, subprocess, sys, urllib.request
D = os.path.dirname(os.path.abspath(__file__)); L = {"Shell": ["bash", ".sh"], "PowerShell": ["pwsh", ".ps1"]}
STRICT = {"PowerShell": "$ErrorActionPreference = 'Stop'\n"}      # sinon une fonction absente ne fait pas echouer le test : une reponse vide avait 41/50
IMAGE = "mceval-shells"      # mcr.microsoft.com/powershell + bc gawk jq python3-minimal
cas = [(l, json.loads(x)) for l in L for x in open(f"{D}/{l}.jsonl", encoding="utf-8") if '"PowerShell/50"' not in x]   # PowerShell/50 : son test n'est jamais appele
def demander(c):
    corps = {"messages": [{"role": "user", "content": c["instruction"]}], "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "top_k": 20, "reasoning_effort": "high", "seed": 42}
    q = urllib.request.Request("http://127.0.0.1:8087/v1/chat/completions", json.dumps(corps).encode(), {"Content-Type": "application/json"})
    t = json.load(urllib.request.urlopen(q, timeout=3600))["choices"][0]["message"]["content"] or ""
    return max(re.findall(r"```[\w+-]*\n(.*?)```", t, re.S) or [t], key=len)        # le plus long bloc de code
def executer(l, code, test):
    exe, ext = L[l]
    s = f"cat > /tmp/t{ext}; timeout 60 {exe} /tmp/t{ext}"                            # chaque test sort en erreur des qu'un cas est faux
    p = subprocess.run(["docker", "run", "--rm", "-i", "--network", "none", "-m", "1g", IMAGE, "bash", "-c", s], input=(code + "\n" + STRICT.get(l, "") + test).encode(), capture_output=True)
    return p.returncode, (p.stdout + p.stderr).decode("utf-8", "replace")[-300:]
nom = sys.argv[1]; res, f = {}, f"{D}/{nom}.jsonl"
if os.path.exists(f): res = {r["id"]: r for r in map(json.loads, open(f, encoding="utf-8"))}     # reprise
for l, c in cas:
    if c["task_id"] in res: continue
    code = c["canonical_solution"] if nom == "controle" else "" if nom == "vide" else demander(c)
    if nom == "controle" and not re.search(r"(?im)^\s*(function\s+)?" + re.escape(c["entry_point"]) + r"\b", code): code = c["signature"] + "\n" + code
    r, sortie = executer(l, code, c["test"]); res[c["task_id"]] = {"id": c["task_id"], "langage": l, "niveau": c["level"], "ok": r == 0, "sortie": sortie, "code": code}
    with open(f, "a", encoding="utf-8") as g: g.write(json.dumps(res[c["task_id"]], ensure_ascii=False) + "\n")
for l in L:
    v = [r for r in res.values() if r["langage"] == l]; print(l, f"{sum(r['ok'] for r in v)}/{len(v)}", "| rates :", [r["id"] for r in v if not r["ok"]])
