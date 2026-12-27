"""Vitesse de chaque couple modele + brouillonneur, en alternance, contexte 128k. Arret propre entre deux : le cache d'experts est memorise."""
import os, re, signal, subprocess, sys, threading, time, urllib.request
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app"); sys.path.insert(0, P); import banc
M = "C:/IA-Local/models/"
for modele, brouillon in [c.split("+") for c in sys.argv[1:]]:
    libre = banc.ram_libre()
    with open(r"C:\IA-Local\logs\vitesse.log", "wb") as f:
        p = subprocess.Popen([r"C:\IA-Local\extensa-mmap-std\build\extensa.exe", "serve", M + modele, "--dflash", M + brouillon, "--ctx", "131072", "--expert-store", "mmap", "--temp", "1.0", "--top-p", "0.95", "--top-k", "20", "--effort", "high"],
                             stdout=f, stderr=f, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        mini, chaud, fini = [99], [0], threading.Event(); banc.veiller(p, fini, mini, chaud)
        try:
            for _ in range(300):
                try: urllib.request.urlopen("http://127.0.0.1:8087/health", timeout=2).close(); break
                except OSError: time.sleep(1)
            moy = []
            for _ in range(4):
                r = subprocess.run([sys.executable, "chat.py", "--bench"], cwd=P, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"}).stdout
                moy.append(re.search(r"MOYENNE\s+([\d.]+)", r)[1])
            acc = [float(x) for x in re.findall(r"dflash2=([\d.]+)", open(r"C:\IA-Local\logs\vitesse.log", encoding="utf-8", errors="replace").read())]
            print(modele, brouillon, "| RAM libre", round(libre, 1), "| 4 passages :", *moy, "tok/s | acceptation", round(sum(acc) / max(1, len(acc)), 2), "| RAM mini", round(mini[0], 1), "| GPU max", chaud[0], flush=True)
        finally:
            fini.set()
            if p.poll() is None: p.send_signal(signal.CTRL_BREAK_EVENT); p.wait(90)
    time.sleep(8)
