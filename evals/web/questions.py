"""Recherche web : 40 questions de SimpleQA Verified et 20 de FRAMES, tirees au sort (graine = nom du tirage).
  python questions.py tire <tirage>            ecrit <tirage>.json (question, reponse officielle)
  python questions.py pose <tirage> <nom> sans|avec   modele seul, ou commande /cherche de Qwen Code ; reprend ou il s'est arrete
  python questions.py lire <tirage> <nom>      reponse officielle et reponse obtenue, cote a cote, pour corriger"""
import json, os, random, shutil, subprocess, sys, tempfile, time, urllib.request
D = os.path.dirname(os.path.abspath(__file__)) + "/"; mode, tirage, *reste = sys.argv[1:]
def lignes(jeu, config, partie, n):
    u = f"https://datasets-server.huggingface.co/rows?dataset={jeu}&config={config}&split={partie}&length=1&offset="
    for i in random.Random(f"{tirage}-{jeu}").sample(range(n[0]), n[1]):
        for essai in range(6):
            try: yield json.load(urllib.request.urlopen(u + str(i), timeout=60))["rows"][0]["row"]; break
            except OSError: time.sleep(5 * (essai + 1))
        else: raise SystemExit("questions indisponibles")
f = D + tirage + ".json"
if mode == "tire":
    q = [{"jeu": "simpleqa", "question": l["problem"], "officielle": l["answer"]} for l in lignes("google/simpleqa-verified", "simpleqa_verified", "eval", (1000, 40))]
    q += [{"jeu": "frames", "question": l["Prompt"], "officielle": l["Answer"]} for l in lignes("google/frames-benchmark", "default", "test", (824, 20))]
    assert len({x["question"] for x in q}) == 60; json.dump(q, open(f, "w", encoding="utf-8"), ensure_ascii=False, indent=1); print(f, len(q)); sys.exit()
q = json.load(open(f, encoding="utf-8")); r = f"{D}{tirage}-{reste[0]}.jsonl"
faits = [json.loads(l) for l in open(r, encoding="utf-8")] if os.path.exists(r) else []
if mode == "lire":
    for i, (x, y) in enumerate(zip(q, faits), 1): print(f"\n### {i} {x['jeu']} ({y['s']:.0f} s, {y['outils']} outils)\nQ : {x['question']}\nOFFICIELLE : {x['officielle']}\nOBTENUE : {y['reponse'][:1500]}")
    sys.exit()
env = {**os.environ, "MSYSTEM": "MINGW64", "CLE_LOCALE": "local", "PYTHONUTF8": "1"}
for x in q[len(faits):]:
    t = time.time(); outils = 0; rep = ""
    try:
        if reste[1] == "sans":
            c = {"messages": [{"role": "user", "content": x["question"]}], "max_tokens": 30000, "temperature": 1.0, "top_p": 0.95, "reasoning_effort": "high"}
            rep = json.load(urllib.request.urlopen(urllib.request.Request("http://127.0.0.1:8087/v1/chat/completions", json.dumps(c).encode(), {"Content-Type": "application/json"}), timeout=1800))["choices"][0]["message"]["content"]
        else:
            with tempfile.TemporaryDirectory(dir="C:/IA-Local/travail", ignore_cleanup_errors=True) as vide:   # @ : Qwen Code le lirait comme un fichier
                p = subprocess.run([shutil.which("qwen"), "--output-format", "json", "--exclude-tools", "run_shell_command,write_file,edit", "--approval-mode", "yolo", "-p", "/cherche " + x["question"].replace("@", "(at)")],
                                   cwd=vide, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=1800)
                m = json.loads(p.stdout); rep = m[-1].get("result") or ""; outils = json.dumps(m).count('"type": "tool_use"')
    except (subprocess.TimeoutExpired, OSError, ValueError, IndexError, TypeError) as e: rep = f"[ECHEC {type(e).__name__}]"
    with open(r, "a", encoding="utf-8") as s: s.write(json.dumps({"reponse": rep or "[VIDE]", "s": time.time() - t, "outils": outils}, ensure_ascii=False) + "\n")
print("fini", r)
