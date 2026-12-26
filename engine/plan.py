import json, collections
H = json.load(open("C:/IA-Local/evals/entetes.json")); R, A, V, Y = H["radix"], H["atomic"], H["v3"], H["yanauto"]
cat = lambda k: "ple" if "ngram_embedding.shard" in k else "experts" if ".experts." in k else "autre"
f = lambda v: v[0].split("/")[-1][6:11]
for n, h in (("radix", R), ("atomic", A)):
    c = collections.defaultdict(collections.Counter)
    for k, v in h.items(): c[f(v)][cat(k)] += v[2]
    print(n); [print("  ", s, {a: round(b / 1e9, 2) for a, b in x.items()}) for s, x in sorted(c.items())]
import urllib.request
notice = urllib.request.urlopen("https://huggingface.co/OS-Software/Qwen4-35B-A3B-Uncensored-Heretic-v3/raw/main/NOTICE.txt").read().decode()
mod = sorted(k for k in V if k in notice)
print(len(mod), mod[:4], "octets", sum(V[k][2] for k in mod) / 1e9)
print("types radix/v3:", collections.Counter((k in R, R.get(k, [0]*5)[3], V[k][3], R.get(k, [0]*5)[4] == V[k][4]) for k in mod))
json.dump(mod, open("C:/IA-Local/evals/mod44.json", "w"))
