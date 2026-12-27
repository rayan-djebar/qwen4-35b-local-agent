"""Essai du retour d'erreurs : le modele retrouve son projet avec la moitie de ses echecs (programme, resultat obtenu, resultat attendu). L'autre moitie reste cachee.
  python retour.py prepare minipython|minimake <app> <note.txt>   cree la tache harbor/<projet>-retour (1 h) | python retour.py bilan <note.txt>   separe les echecs montres et caches"""
import json, os, random, re, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
echecs = lambda note: re.findall(r"^   rate (\w+) \|", open(note, encoding="utf-8", errors="replace").read(), re.M)

def cas_python(app, montres):
    import corriges as c
    prog = {**c.PY, **{k: v[0] for k, v in c.FINS.items()}}; vrai = c.attendu_py() | {k: f"ErreurMiniPy, texte : {v[1]}" for k, v in c.FINS.items()}
    with c.bac.dossier_jetable() as d:
        shutil.copytree(app + "/minipy", d + "/minipy", ignore=shutil.ignore_patterns("__pycache__")); eu = c.lancer(c.PILOTE_PY, {k: prog[k] for k in montres}, d)
    return prog, {k: f"ErreurMiniPy, texte : {e[1]}\n(affiché avant : {e[2]!r})" if isinstance(e, list) and e[0] == "ERREUR" else str(e) for k, e in eu.items()}, vrai, "python", ""

def cas_make(app, montres):
    import corriges_make as c
    return c.T, c.lancer("python:3.14-slim", "bash /app/minimake", app), c.lancer("oracle-make", "make"), "bash", ("Chaque programme est un script bash lancé dans un dossier vide, où `$M` vaut `bash /app/minimake`, `$D` le dossier, "
        "et `mk` écrit le Makefile reçu sur l'entrée en remplaçant chaque `>` de début de ligne par une tabulation. Seule la sortie standard est comparée, avec celle du vrai GNU make.\n")

def prepare(projet, app, note):
    T = f"{ICI}/harbor/{projet}-retour"; rates = echecs(note); montres = sorted(random.Random(7).sample(rates, len(rates) // 2), key=rates.index)
    prog, eu, vrai, langue, aide = {"minipython": cas_python, "minimake": cas_make}[projet](app, montres)
    shutil.rmtree(T, ignore_errors=True); shutil.copytree(f"{ICI}/harbor/{projet}", T)
    shutil.copytree(app, T + "/environment/app", ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache"))
    open(T + "/environment/Dockerfile", "a", encoding="utf-8", newline="\n").write("COPY app/ /app/\n")
    toml = open(T + "/task.toml", encoding="utf-8").read(); assert "9000.0" in toml
    open(T + "/task.toml", "w", encoding="utf-8", newline="\n").write(toml.replace("9000.0", "3600.0").replace(projet, projet + "-retour"))
    with open(T + "/instruction.md", "a", encoding="utf-8", newline="\n") as f:
        f.write(f"\n---\nCe programme existe déjà dans /app : tu l'as écrit à la session précédente. Je l'ai essayé avec {len(prog)} programmes, {len(rates)} ne donnent pas le bon résultat. "
                f"En voici {len(montres)}. Trouve les causes et corrige-les, pas seulement ces cas : les autres programmes en échec utilisent d'autres fonctions de la liste ci-dessus.\n{aide}")
        for k in montres: f.write(f"\n### {k}\nProgramme :\n```{langue}\n{prog[k]}\n```\nObtenu :\n```\n{eu.get(k)}\n```\nAttendu :\n```\n{vrai[k]}\n```\n")
    if projet == "minimake":   # Qwen Code 0.32.0 ajoute un espace devant chaque @ de la demande ($@ devient $ @) : le texte passe donc par un fichier
        shutil.move(T + "/instruction.md", T + "/environment/app/DEMANDE.md")
        open(T + "/instruction.md", "w", encoding="utf-8", newline="\n").write("Lis /app/DEMANDE.md : le cahier des charges de `minimake`, puis les erreurs trouvées dans le programme qui est déjà dans /app. Corrige-les.\n")
    texte = open(T + ("/environment/app/DEMANDE.md" if projet == "minimake" else "/instruction.md"), encoding="utf-8").read(); caches = [k for k in rates if k not in montres]
    assert all(prog[k] in texte for k in montres) and not any(prog[k] in texte for k in caches), "un cas cache est visible"
    json.dump({"montres": montres, "caches": caches}, open(f"{ICI}/retour-{projet}.json", "w"), indent=1); print(len(montres), "montres :", *montres); print(len(caches), "caches :", *caches)

def bilan(note):
    r, s = echecs(note), json.load(open(f"{ICI}/retour-{'minimake' if 'minimake' in note else 'minipython'}.json")); avant = s["montres"] + s["caches"]
    for q in ("montres", "caches"): print(f"echecs {q} : {len(s[q]) - len(set(r) & set(s[q]))} corriges sur {len(s[q])}")
    print("casses par la correction :", *([k for k in r if k not in avant] or ["aucun"]))

if __name__ == "__main__": {"prepare": prepare, "bilan": bilan}[sys.argv[1]](*sys.argv[2:])
