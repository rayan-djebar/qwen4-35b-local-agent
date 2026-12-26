"""Assemble notre modele : experts NVFP4 fideles (RadixArk) + 44 matrices decensurees (Heretic v3).
Les fragments 1 a 5 (table n-gram) sont reconstruits depuis les fichiers AtomicChat s'ils sont presents, sinon telecharges ; tout est verifie par SHA-256.
--gguf ajoute la version GGUF, qui a servi a comparer les moteurs."""
import hashlib, json, os, struct, subprocess, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

M = "C:/IA-Local/models"; OUT = M + "/qwen4-hybride"; ATO = M + "/qwen4-uncensored-nvfp4"
os.makedirs(OUT, exist_ok=True); os.makedirs(M + "/dflash2", exist_ok=True); os.makedirs(M + "/gguf-v3", exist_ok=True)
H = json.load(open("C:/IA-Local/evals/entetes.json")); MOD = json.load(open("C:/IA-Local/evals/mod44.json"))

def api(repo): return json.load(urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true"))
def rng(url, a, n):
    for essai in range(8):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{a+n-1}"}), timeout=120).read()
            if len(d) == n: return d
        except OSError as e: err = e
    raise RuntimeError(f"telechargement impossible {url}")
def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while c := f.read(1 << 22): h.update(c)
    return h.hexdigest()
def dl(url, dest, size, digest):
    if not (os.path.exists(dest) and os.path.getsize(dest) == size):
        subprocess.run(["curl", "-sfL", "--retry", "20", "--retry-all-errors", "-C", "-", "-o", dest, url], check=True)
    if digest: assert sha(dest) == digest, f"SHA-256 faux {dest}"
    print("ok", os.path.basename(dest), flush=True)

rx = api("RadixArk/Qwen4-35B-A3B-NVFP4"); base = f"https://huggingface.co/RadixArk/Qwen4-35B-A3B-NVFP4/resolve/{rx['sha']}/"
S = {s["rfilename"]: (s["size"], (s.get("lfs") or {}).get("sha256")) for s in rx["siblings"]}
R = H["radix"]
def rebuild(name):
    dest, (size, digest) = f"{OUT}/{name}", S[name]
    if os.path.exists(dest) and os.path.getsize(dest) == size: return print("deja", name, flush=True)
    if not os.path.isdir(ATO): return dl(base + name, dest, size, digest)
    items = sorted(((v[1], v[2], k) for k, v in R.items() if v[0].endswith(name)))
    with open(dest + ".tmp", "wb") as f:
        f.write(rng(base + name, 0, items[0][0]))
        for off, n, k in items:
            a = H["atomic"][k]; assert a[2] == n and f.tell() == off, k
            src = ATO + "/" + a[0].split("/")[-1]
            with open(src, "rb") as g:
                g.seek(a[1])
                while n: c = g.read(min(n, 1 << 24)); assert c, src; f.write(c); n -= len(c)
    assert os.path.getsize(dest + ".tmp") == size and sha(dest + ".tmp") == digest, "reconstruction differente de l'original"
    os.replace(dest + ".tmp", dest); print("reconstruit et verifie", name, flush=True)

shards = sorted(n for n in S if n.endswith(".safetensors"))
fait = OUT + "/GREFFE_OK"
pool = ThreadPoolExecutor(4)
autres = [n for n in S if n not in shards]
jobs = [pool.submit(dl, base + n, f"{OUT}/{n}", *S[n]) for n in autres if n != ".gitattributes"]
if not os.path.exists(fait): jobs += [pool.submit(dl, base + n, f"{OUT}/{n}", *S[n]) for n in shards[5:]]
df = api("RadixArk/Qwen4-35B-A3B-Dflash2")
jobs += [pool.submit(dl, f"https://huggingface.co/RadixArk/Qwen4-35B-A3B-Dflash2/resolve/{df['sha']}/{s['rfilename']}", f"{M}/dflash2/{s['rfilename']}", s["size"], (s.get("lfs") or {}).get("sha256")) for s in df["siblings"] if "/" not in s["rfilename"]]
for n in shards[:5]: rebuild(n)
for j in jobs: j.result()
if not os.path.exists(fait):
    for k in MOD:                       # greffe : meme type, meme forme, on ecrase les octets en place
        v, r = H["v3"][k], R[k]; assert v[2:] == r[2:], k
        d = rng(v[0], v[1], v[2])
        with open(f"{OUT}/{r[0].split('/')[-1]}", "r+b") as f: f.seek(r[1]); f.write(d)
    open(fait, "w").write(f"{len(MOD)} matrices Heretic v3\n")
print("HYBRIDE_PRET", flush=True)
if "--gguf" not in sys.argv: sys.exit()
g = api("OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF")
for s in g["siblings"]:
    if "v3-GSQ-RCO-IQ3_S-" in s["rfilename"] and "/" not in s["rfilename"]:
        dl(f"https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3-GGUF/resolve/{g['sha']}/{s['rfilename']}", f"{M}/gguf-v3/{s['rfilename']}", s["size"], s["lfs"]["sha256"])
print("TERMINE", flush=True)
