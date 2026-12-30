"""Le modele a-t-il lu les reponses ? Outils appeles, fichiers locaux ouverts, pages qui parlent du test, question recopiee mot pour mot dans un resultat."""
import json, glob, os, re, sys, collections
tirage = sys.argv[1]; q = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), tirage + ".json"), encoding="utf-8")); norm = lambda s: re.sub(r"\W+", " ", s).lower().strip()
noms = collections.Counter(); vus = set()
for f in glob.glob(os.path.expanduser("~/.qwen/projects/*travail-tmp*/chats/*.jsonl")):
    L = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    brut = [json.dumps(l, ensure_ascii=False) for l in L]
    i = next((i for i, x in enumerate(q) if any(norm(x["question"]) in norm(b) for b in brut[:6])), None)
    if i is None: continue
    vus.add(i + 1)
    for l, b in zip(L, brut):
        for p in ((l.get("message") or {}).get("parts") or []):
            c, r = p.get("functionCall"), p.get("functionResponse")
            if c:
                noms[c["name"]] += 1
                if not re.search("web|search|fetch|lire|cherch|page|http|skill|todo", c["name"], re.I) or "evals" in json.dumps(c): print(i + 1, "APPEL", c["name"], json.dumps(c.get("args"), ensure_ascii=False)[:200])
            if r:
                t = json.dumps(r, ensure_ascii=False)
                for m in re.finditer(r"simple-?qa|frames-benchmark|google/frames|datasets/|kaggle", t, re.I): print(i + 1, "TEST CITE", r.get("name"), t[max(0, m.start() - 120):m.end() + 120].replace("\\n", " "))
                if norm(q[i]["question"]) in norm(t): print(i + 1, "QUESTION MOT POUR MOT", r.get("name"), len(t))
print(len(vus), "questions retrouvees", sorted(set(range(1, 61)) - vus), dict(noms))
