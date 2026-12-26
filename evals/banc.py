"""Compare des reglages d'Extensa : lance le serveur, mesure avec chat.py --bench, l'arrete, passe au suivant.

  python banc.py nom1 nom2 ...     (noms : voir CONFIGS ; sans argument = liste)
"""
import ctypes, os, shutil, signal, subprocess, sys, threading, time, urllib.request
from pathlib import Path

R = Path("C:/IA-Local")
M, URL = R / "models", "http://127.0.0.1:8087"
BASE = ["--dflash", str(M / "dflash2"), "--ctx", "32768"]
MMAP = ["--expert-store", "mmap"]
# nom : (dossier du moteur, options, variables d'environnement)
CONFIGS = {
    "origine-ram": ("extensa", BASE, {}),
    "zen5-ram": ("extensa-zen5", BASE, {}),
    "zen5-mmap": ("extensa-zen5", BASE + MMAP, {}),
    "zen5-ram-s8": ("extensa-zen5", BASE, {"EXTENSA_MOE_STREAM8": "1"}),
    "zen5-ram-sansdraft": ("extensa-zen5", BASE[2:], {}),
    **{f"zen5-ram-t{t}": ("extensa-zen5", BASE, {"EXTENSA_CPU_THREADS": str(t)}) for t in (4, 6, 8, 12)},
    **{f"zen5-mmap-t{t}": ("extensa-zen5", BASE + MMAP, {"EXTENSA_CPU_THREADS": str(t)}) for t in (4, 6, 8, 12)},
    "std-mmap": ("extensa-mmap-std", BASE + MMAP, {}),
    "zen5-mmap-s8": ("extensa-zen5", BASE + MMAP, {"EXTENSA_MOE_STREAM8": "1"}),
    "zen5-mmap-v5": ("extensa-zen5", BASE + MMAP + ["--spec-window", "5"], {}),
    "zen5-mmap-sansdraft": ("extensa-zen5", BASE[2:] + MMAP, {}),
}

E, V3 = R / "engines", str(M / "gguf-v3/Qwen4-35B-A3B-Uncensored-Heretic-v3-GSQ-RCO-IQ3_S-00001-of-00002.gguf")
LLAMA = [str(E / "llama/llama-server.exe"), "-m", V3, "--fit", "on", "-c", "32768", "--port", "8087"]
G, NANO = str(M / "glimmer") + "/", str(M / "nano/Mistral-5-Nano-95B-A7B-Unbound-IQ2_M.gguf")
SERVEUR = [LLAMA[0], "--fit", "on", "-c", "32768", "--port", "8087", "--jinja", "-np", "1"]
DRAFT = ["-md", G + "dflash-Muse-Glimmer-1.5-30B-Q4_0.gguf", "--spec-type", "draft-dflash2"]
IQ4, IQ2 = ["-m", G + "Muse-Glimmer-1.5-30B-Uncensored-IQ4_XS.gguf"], ["-m", G + "Muse-Glimmer-1.5-30B-Uncensored-GSQ-RCO-7950M-IQ2_XXS_S.gguf"]
AUTRES = {  # autres moteurs : commande complete
    "glimmer-iq4": SERVEUR + IQ4,
    "glimmer-iq4-draft": SERVEUR + IQ4 + DRAFT,
    "glimmer-iq2": SERVEUR + IQ2,
    "glimmer-iq2-draft": SERVEUR + IQ2 + DRAFT,
    "glimmer-iq4-ram": SERVEUR + IQ4 + ["-lm", "none", "-fitt", "150", "-ctk", "q8_0", "-ctv", "q8_0", "-ub", "128"],
    "glimmer-iq2-gpu": [LLAMA[0], "-ngl", "99", "-c", "32768", "--port", "8087", "--jinja", "-np", "1", *IQ2, "-lm", "none",
                        "-ctk", "q8_0", "-ctv", "q8_0", "-ub", "128"],
    "nano-cache": [LLAMA[0], "-m", NANO, "-c", "32768", "--port", "8087", "--jinja", "-np", "1", "--moe-cache-fit"],
    "nano": SERVEUR + ["-m", NANO],
    **{f"nano-c{mib}-p{part}": [LLAMA[0], "-m", NANO, "-ngl", "99", "--cpu-moe", "--moe-cache-mib", str(mib), "--moe-cache-cpu-share", part,
                                "-c", "32768", "--port", "8087", "--jinja", "-np", "1", "-ctk", "q8_0", "-ctv", "q8_0", "-ub", "256",
                                "--spec-type", "ngram-mod"] for mib in (1000, 1500) for part in ("0.5", "1")},
    "llama": LLAMA,
    "llama-mtp": LLAMA + ["--spec-type", "draft-mtp"],
    "atomic": [str(E / "venv/Scripts/python.exe"), str(E / "src/terminal/serve/server.py"), "--engine", "strata",
               "--config", str(E / "atomic-v3.json"), "--port", "8087", "--no-api-key"],
}


class Mem(ctypes.Structure):
    _fields_ = [("taille", ctypes.c_ulong), ("charge", ctypes.c_ulong)] + [
        (n, ctypes.c_ulonglong) for n in ("tot", "libre", "ptot", "plibre", "vtot", "vlibre", "ext")]


def ram_libre():
    m = Mem(taille=ctypes.sizeof(Mem))
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    return m.libre / 2**30


def plafonner(p):
    """Plafond strict de RAM pour un moteur qui projette un gros fichier : le surplus reste en cache, mais recuperable."""
    k = ctypes.windll.kernel32
    k.SetProcessWorkingSetSizeEx.argtypes = [ctypes.c_void_p, ctypes.c_size_t, ctypes.c_size_t, ctypes.c_ulong]
    if not k.SetProcessWorkingSetSizeEx(int(p._handle), 1 << 20, int(max(ram_libre() - float(os.environ.get("RESERVE", 3)), 1) * 2**30), 0x2 | 0x4):
        print("plafond de RAM refuse")


def veiller(p, fini, mini, chaud):
    """Protege le PC : coupe NOTRE serveur si la RAM ou la temperature deborde."""
    def veille():
        while not fini.wait(2):
            mini[0] = min(mini[0], ram_libre())
            t = subprocess.run(["nvidia-smi", "--query-gpu=temperature.gpu", "--format=csv,noheader"],
                               capture_output=True, text=True).stdout.strip()
            chaud[0] = max(chaud[0], int(t) if t.isdigit() else 0)
            if ram_libre() < 0.5 or chaud[0] >= 88:
                print("ARRET DE SECURITE", round(ram_libre(), 2), "Gio,", chaud[0], "C", flush=True)
                p.kill()
                return

    threading.Thread(target=veille, daemon=True).start()


def mesurer(nom):
    if nom in AUTRES:
        commande, env = AUTRES[nom], {}
    else:
        dossier, options, env = CONFIGS[nom]
        commande = [str(R / dossier / "build/extensa.exe"), "serve", str(M / "qwen4-hybride"), *options]
    chaud0, chaud1 = M / "warm-reference.bin", M / "qwen4-hybride/.extensa-warm-cache.bin"
    if chaud0.exists():  # meme cache de depart pour tous les reglages
        shutil.copy(chaud0, chaud1)
    log = R / "logs" / f"serveur-{nom}.log"
    mini, chaud, fini = [ram_libre()], [0], threading.Event()
    with open(log, "wb") as f:
        p = subprocess.Popen(commande, stdout=f, stderr=f, env={**os.environ, **env},
                             creationflags=subprocess.CREATE_NEW_PROCESS_GROUP)

        if nom in AUTRES and nom != "atomic":
            plafonner(p)

        veiller(p, fini, mini, chaud)
        try:
            debut = time.time()
            while True:
                if p.poll() is not None:
                    raise RuntimeError(f"serveur arrete, code {p.returncode}, voir {log}")
                try:
                    urllib.request.urlopen(URL + "/health", timeout=2)
                    break
                except OSError:
                    if time.time() - debut > 900:
                        raise RuntimeError(f"demarrage trop long, voir {log}")
                    time.sleep(1)
            pret = time.time() - debut
            r = subprocess.run([sys.executable, str(Path(__file__).with_name("chat.py")), "--bench"],
                               capture_output=True, text=True, encoding="utf-8",
                               errors="replace", timeout=1800, env={**os.environ, "PYTHONUTF8": "1"})
            print(f"== {nom} (pret en {pret:.0f} s)\n{r.stdout}{r.stderr[-800:]}", end="")
            try:
                (R / "logs" / f"metrics-{nom}.json").write_bytes(urllib.request.urlopen(URL + "/metrics", timeout=5).read())
            except OSError:
                pass
        except RuntimeError as e:
            print(f"== {nom} ECHEC : {e}")
        finally:
            fini.set()
            try:  # arret propre : le moteur enregistre ses experts les plus utilises
                p.send_signal(signal.CTRL_BREAK_EVENT)
                p.wait(30)
            except (OSError, subprocess.TimeoutExpired):
                p.kill()
                p.wait()
            print(f"   RAM libre mini {mini[0]:.1f} Gio, GPU max {chaud[0]} C", flush=True)
    time.sleep(5)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if not sys.argv[1:]:
        print("\n".join([*CONFIGS, *AUTRES]))
    for n in sys.argv[1:]:
        mesurer(n)
