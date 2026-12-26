"""Vitesse selon les options du moteur ; la reference revient au debut, au milieu et a la fin."""
import os, re, signal, subprocess, sys, threading, time, urllib.request
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app"); sys.path.insert(0, P); import banc
M = "C:/IA-Local/models/"
CAS = [[], ["--ctx", "32768"], ["--spec-window", "5"], [], ["--spec-window", "16"], ["--vram-headroom", "0"], ["--kv-mode", "int8", "--ctx", "24576"], []]
for cas in CAS:
    libre = banc.ram_libre()
    with open(r"C:\IA-Local\logs\options.log", "ab") as f:
        p = subprocess.Popen([r"C:\IA-Local\extensa-mmap-std\build\extensa.exe", "serve", M + "qwen4-hybride", "--dflash", M + "dflash2", *([] if "--ctx" in cas else ["--ctx", "65536"]),
                              "--expert-store", "mmap", "--effort", "high", *cas], stdout=f, stderr=f, creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)
        mini, chaud, fini = [99], [0], threading.Event(); banc.veiller(p, fini, mini, chaud)
        try:
            for _ in range(200):
                try: urllib.request.urlopen("http://127.0.0.1:8087/health", timeout=2).close(); break
                except OSError: time.sleep(1)
            moy = []
            for _ in range(2):
                r = subprocess.run([sys.executable, "chat.py", "--bench"], cwd=P, capture_output=True, text=True, encoding="utf-8", env={**os.environ, "PYTHONUTF8": "1"}).stdout
                moy.append((re.search(r"MOYENNE\s+([\d.]+)", r) or ["", "echec"])[1])
            m = urllib.request.urlopen("http://127.0.0.1:8087/metrics").read().decode()
            print(" ".join(cas) or "reference", "| libre", round(libre, 1), "|", *moy, "tok/s | tokens/tour", re.search(r'per_round":([\d.]+)', m)[1], "| experts sur GPU", re.search(r'decode_hit_rate_pct":([\d.]+)', m)[1],
                  "% | RAM mini", round(mini[0], 1), "| GPU max", chaud[0], flush=True)
        except Exception as e: print(cas, "ECHEC", e, flush=True)
        finally:
            fini.set()
            if p.poll() is None: p.send_signal(signal.CTRL_BREAK_EVENT); p.wait(60)
    time.sleep(8)
