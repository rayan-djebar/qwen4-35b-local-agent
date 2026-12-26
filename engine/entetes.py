import json, struct, urllib.request, collections, sys
def rng(url, a, b):
    r = urllib.request.Request(url, headers={"Range": f"bytes={a}-{b}"}); return urllib.request.urlopen(r).read()
def headers(repo, prefix=""):
    d = json.load(urllib.request.urlopen(f"https://huggingface.co/api/models/{repo}?blobs=true"))
    out = {}
    for s in d["siblings"]:
        n = s["rfilename"]
        if n.startswith(prefix) and n.endswith(".safetensors"):
            u = f"https://huggingface.co/{repo}/resolve/{d['sha']}/{n}"
            h = struct.unpack("<Q", rng(u, 0, 7))[0]
            for k, v in json.loads(rng(u, 8, 7 + h)).items():
                if k != "__metadata__": out[k] = (u, 8 + h + v["data_offsets"][0], v["data_offsets"][1] - v["data_offsets"][0], v["dtype"], v["shape"])
    return out
H = {n: headers(*a) for n, a in {"radix": ("RadixArk/Qwen4-35B-A3B-NVFP4",), "atomic": ("AtomicChat/Qwen4-35B-A3B-Uncensored-GGUF", "nvfp4/"),
     "yanauto": ("yanauto/Qwen4-35B-A3B-Heretic-NVFP4",), "v3": ("OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3",)}.items()}
json.dump(H, open("C:/IA-Local/evals/entetes.json", "w"))
R = H["radix"]
def cat(k): return "ple" if "per_layer" in k or "ple" in k else "experts" if ".experts." in k else "mtp" if k.startswith("mtp") or ".mtp" in k else "visuel" if "visual" in k else "dense"
for n, h in H.items():
    c = collections.Counter(); [c.update({cat(k): v[2]}) for k, v in h.items()]
    print(n, len(h), {k: round(v / 1e9, 2) for k, v in c.items()}, "noms communs avec radix", len(set(h) & set(R)))
import re
def same(h, k):
    a, b = h[k], R[k]
    if a[2] != b[2] or a[3] != b[3]: return False
    o = a[2] // 3; return rng(a[0], a[1] + o, a[1] + o + 255) == rng(b[0], b[1] + o, b[1] + o + 255)
for k in list(R)[:3]: print(k, R[k][2:])
ks = [k for k in R if cat(k) == "ple"][:14]
for k in ks: print(k, R[k][2:], "atomic identique:", k in H["atomic"] and same(H["atomic"], k))
ex = [k for k in R if cat(k) == "experts"][::15000]
for k in ex: print(k, R[k][2:], "atomic", k in H["atomic"] and same(H["atomic"], k), "yanauto", k in H["yanauto"] and same(H["yanauto"], k))
