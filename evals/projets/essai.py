"""python essai.py avant|apres minisql|minipython : meme demande, sans puis avec build_project, au plus 2 h 30."""
import json, os, shutil, sys, threading, time
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app"); ICI = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [P, ICI]
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import agent, corriges
mode, quoi = sys.argv[1:3]
if mode == "avant": agent.PLUS["chef"].remove("build_project")
d = f"C:/IA-Local/travail/projets/{mode}-{quoi}"
shutil.rmtree(d, ignore_errors=True); t = time.time()
def limite():
    print("LIMITE DE TEMPS"); finir(); os._exit(0)
def finir():
    bons, total = corriges.noter(quoi, d); sys.stdout.flush()
    with open(ICI + "/resultats.txt", "a", encoding="utf-8") as f: f.write(f"{mode} {quoi} {bons}/{total} {round((time.time() - t) / 60)} min\n")
threading.Timer(9000, limite).start()
print(agent.Equipe("http://127.0.0.1:8087", d, False).agent("chef", json.load(open(ICI + "/demandes.json", encoding="utf-8"))[quoi]), flush=True)
print(round((time.time() - t) / 60), "min"); finir(); os._exit(0)
