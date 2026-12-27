"""Assemble Swift-Qwen4-35B Uncensored Heretic au format lu par Extensa (disposition RadixArk NVFP4).
Sources, sans aucune modification des poids : TheWanderer1981 (NVFP4), OS-Software (120 matrices shared_expert en BF16),
RadixArk (table n-gram FP8, identique a celle du modele de base).
Puis deux correctifs de langue publies (LoRA) sont fusionnes, aux dosages de CreeJee/Swift-...-Heretic-Multilingual-Fix :
Baguvics langleak-fix (1.0) et LPFchan Multilingual-Fix (0.8)."""
import hashlib, json, os, struct, time, urllib.request
import numpy as np
from concurrent.futures import ThreadPoolExecutor
M = "C:/IA-Local/models"; VIEUX, NEUF, TEL = M + "/qwen4-hybride", M + "/swift-nvfp4", M + "/swift-telecharge"
HF = "https://huggingface.co/"; W = "TheWanderer1981/Swift-Qwen4-35B-A3B-Uncensored-Heretic-NVFP4"; O = "OS-Software/Swift-Qwen4-35B-A3B-Uncensored-Heretic"
def api(r): return json.load(urllib.request.urlopen(f"{HF}api/models/{r}?blobs=true"))
def rng(url, a, n):
    for essai in range(30):
        try:
            d = urllib.request.urlopen(urllib.request.Request(url, headers={"Range": f"bytes={a}-{a+n-1}"}), timeout=120).read()
            if len(d) == n: return d
        except OSError as e: print("attente", e, flush=True); time.sleep(60 if "429" in str(e) else 5)
    raise RuntimeError("telechargement impossible " + url)
def entete(lire):
    n = struct.unpack("<Q", lire(0, 8))[0]; h = json.loads(lire(8, n)); h.pop("__metadata__", None)
    return {k: (v["dtype"], v["shape"], 8 + n + v["data_offsets"][0], v["data_offsets"][1] - v["data_offsets"][0]) for k, v in h.items()}
def blocs(lire, h, noms):                             # lit d'un coup les tenseurs voisins : Hugging Face limite le nombre de requetes
    pl = []
    for a, n in sorted((h[k][2], h[k][3]) for k in noms):
        if pl and a - pl[-1][1] < 1 << 20: pl[-1][1] = a + n
        else: pl.append([a, a + n])
    b = [(a, lire(a, z - a)) for a, z in pl]
    return lambda a, n: next(d[a-x:a-x+n] for x, d in b if x <= a and a + n <= x + len(d))
def fichier(p):
    def lire(a, n):
        with open(p, "rb") as f: f.seek(a); return f.read(n)
    return lire
def sha(p):
    with open(p, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()

w, o = api(W), api(O); src = {}                       # nom du tenseur -> (lecteur, dtype, forme, position, taille)
taille = {s["rfilename"]: (s["size"], (s.get("lfs") or {}).get("sha256")) for s in w["siblings"]}
for i in range(1, 14):
    f = f"model-{i:05d}-of-00013.safetensors"; p = f"{TEL}/{f}"
    if i > 1:
        assert os.path.getsize(p) == taille[f][0] and sha(p) == taille[f][1], "fichier incomplet ou faux : " + f
        print("SHA-256 OK", f, flush=True)
    lire = fichier(p) if i > 1 else (lambda a, n, u=f"{HF}{W}/resolve/{w['sha']}/{f}": rng(u, a, n))
    h = entete(lire)
    if i == 1: lire = blocs(lire, h, [k for k in h if "ngram_embedding" not in k])
    for k, v in h.items(): src[k] = (lire, *v)
idx = json.loads(urllib.request.urlopen(f"{HF}{O}/resolve/{o['sha']}/model.safetensors.index.json").read())["weight_map"]
for f in sorted({idx[k] for k in idx if ".shared_expert." in k}):
    lire = lambda a, n, u=f"{HF}{O}/resolve/{o['sha']}/{f}": rng(u, a, n)
    h = {k: v for k, v in entete(lire).items() if ".shared_expert." in k}; lire = blocs(lire, h, h)
    for k, v in h.items(): src[k] = (lire, *v)
print("sources pretes", flush=True)

def f32(b, d="BF16"): return np.frombuffer(b, "<f4") if d == "F32" else (np.frombuffer(b, "<u2").astype("<u4") << 16).view("<f4")
def bf16(x):                                          # arrondi au plus proche, pair en cas d'egalite
    u = x.astype("<f4").view("<u4"); return ((u + 0x7FFF + ((u >> 16) & 1)) >> 16).astype("<u2").tobytes()
assert bf16(f32(b"\x80\x3f\x33\xc0")) == b"\x80\x3f\x33\xc0" and bf16(np.float32([1 + 2**-9])) == b"\x80\x3f"
lora = {}
for nom, dose in (("baguvics", 1.0), ("lpfchan", 0.8)):
    lire = fichier(f"{M}/correctifs-langue/{nom}/adapter_model.safetensors"); h = entete(lire)
    for k in h:
        if ".lora_A." in k:
            A, B = (f32(lire(h[q][2], h[q][3]), h[q][0]).reshape(h[q][1]) for q in (k, k.replace(".lora_A.", ".lora_B.")))
            lora[k.removeprefix("base_model.model.").replace(".lora_A.weight", ".weight")] = (A, B, dose)     # alpha = r : facteur 1
assert len(lora) == 191; faits = set()
def fusion(k, octets, forme):
    if k not in lora: return octets
    A, B, dose = lora[k]; w = np.frombuffer(octets, "<u2").reshape(forme); assert (B.shape[0], A.shape[1]) == tuple(forme), k
    faits.add(k); return b"".join(bf16(f32(w[i:i+8192].tobytes()).reshape(-1, forme[1]) + dose * (B[i:i+8192] @ A)) for i in range(0, forme[0], 8192))

os.makedirs(NEUF, exist_ok=True); garde = []
for f in sorted(os.listdir(VIEUX)):
    a, b = f"{VIEUX}/{f}", f"{NEUF}/{f}"
    if f.startswith(".") or f == "GREFFE_OK" or os.path.exists(b) or not os.path.isfile(a): continue
    if not f.endswith(".safetensors") or f[6:11] <= "00005": os.link(a, b); continue   # table et reglages : memes octets, sans copie
    h = entete(fichier(a)); ordre = sorted(h, key=lambda k: h[k][2]); lire0 = fichier(a)
    def donnees(k):
        d, s, pos, n = h[k]
        if "ngram_embedding" in k: garde.append(k); return lire0(pos, n)
        l, d2, s2, pos2, n2 = src[k]; assert (d, s, n) == (d2, s2, n2), k
        return fusion(k, l(pos2, n2), s)
    with open(b + ".tmp", "wb") as g, ThreadPoolExecutor(8) as pool:
        g.write(lire0(0, h[ordre[0]][2]))
        for i in range(0, len(ordre), 256):
            for k, d in zip(ordre[i:i+256], pool.map(donnees, ordre[i:i+256])): assert g.tell() == h[k][2], k; g.write(d)
    assert os.path.getsize(b + ".tmp") == os.path.getsize(a); os.replace(b + ".tmp", b); print("assemble", f, flush=True)
print("gardes de l'ancien :", garde); assert faits == set(lora), "correctifs non appliques : relancer dans un dossier vide"; print("SWIFT_PRET")
