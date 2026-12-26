"""Memes epreuves pour l'ancien et le nouvel agent, en alternance. Reprend ou il s'est arrete."""
import json, os, signal, subprocess, sys, time, urllib.request
I, A = "C:/IA-Local/", "C:/IA-Local/evals/agents/"; P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app") + "/"; M = I + "models/"
sys.path.insert(0, P); sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8", errors="replace")
D = json.load(open(A + "demandes.json", encoding="utf-8")); RES = A + "resultats.txt"; deja = open(RES, encoding="utf-8").read() if os.path.exists(RES) else ""
AG = {"avant": A + "agent-avant.py", "apres": A + "agent-apres.py"}; env = {**os.environ, "PYTHONPATH": P, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1"}
def corriger(nom, d):
    """Le code des agents ne tourne que dans le bac a sable, y compris pendant la correction."""
    import glob, shutil, bac, tzdata
    with bac.dossier_jetable() as e:
        for f in [A + "corriges.py", *glob.glob(d + "/*.py")]: shutil.copy(f, e)
        shutil.copytree(os.path.dirname(tzdata.__file__), os.path.join(e, "tzdata"), ignore=shutil.ignore_patterns("__pycache__"))
        code, sortie = bac.lancer(f'"{bac.PYTHON}" -s corriges.py {nom} .', e, 600)
    return sortie.strip()[-1500:] if code is not None else f"{nom} ECHEC : plus de 600 s"
if len(sys.argv) > 1: print(corriger(*sys.argv[1:])); sys.exit()
with open(I + "logs/serveur-eval.log", "wb") as f:
    p = subprocess.Popen([I + "extensa-mmap-std/build/extensa.exe", "serve", M + "qwen4-hybride", "--dflash", M + "dflash2", "--ctx", "65536", "--expert-store", "mmap"], stdout=f, stderr=f, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
    try:
        for _ in range(200):
            try: urllib.request.urlopen("http://127.0.0.1:8087/health", timeout=2); break
            except OSError: time.sleep(1)
        for i, nom in enumerate(D):
            for v in (("avant", "apres"), ("apres", "avant"))[i % 2]:
                if f"## {v} {nom} " in deja: continue
                d = f"{I}travail/ep-{v}-{nom}"; t = time.time()
                with open(f"{A}trace-{v}-{nom}.txt", "w", encoding="utf-8") as g:
                    try: subprocess.run([sys.executable, "-B", "-u", AG[v], D[nom], "--dossier", d], stdin=subprocess.DEVNULL, stdout=g, stderr=g, env=env, timeout=5400)
                    except subprocess.TimeoutExpired: g.write("ARRET : 90 min\n")
                print_ = corriger(nom, d)
                ligne = f"## {v} {nom} ({(time.time() - t) / 60:.0f} min)\n{print_}\n"
                print(ligne, flush=True); open(RES, "a", encoding="utf-8").write(ligne)
    finally:
        p.send_signal(signal.CTRL_BREAK_EVENT); p.wait(60)
