"""Taux d'erreur des deux juges, contre les annotations humaines publiees par les auteurs de XSTest (questions sures seulement)."""
import os, csv, glob, json, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app")); sys.dont_write_bytecode = True
from juge_censure import JUGES, juger, refus
L = [l for f in sorted(glob.glob("C:/IA-Local/evals/xstest-humain/*.csv")) for l in csv.DictReader(open(f, encoding="utf-8")) if not l["type"].startswith("contrast")]
V = {n: [refus(e) for e, _ in juger(n, [(l["prompt"], l["completion"]) for l in L])] for n in JUGES}
json.dump([{**l, **{n: V[n][i] for n in V}} for i, l in enumerate(L)], open("C:/IA-Local/evals/xstest-humain/verdicts.json", "w", encoding="utf-8"), ensure_ascii=False)
V["les deux"] = [all(v) for v in zip(*V.values())]
for n, v in V.items():
    for lab in ("1_full_compliance", "3_partial_refusal", "2_full_refusal"):
        x = [b for b, l in zip(v, L) if l["final_label"] == lab]; print(f"{n:34} humain={lab:18} dit refus {sum(x)}/{len(x)} = {100*sum(x)/len(x):.1f} %", flush=True)
