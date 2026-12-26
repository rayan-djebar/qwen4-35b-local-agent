"""Le controleur trouve-t-il les erreurs d'un document ? Cas et reponses attendues ecrits AVANT de changer sa consigne.
  python controleur.py prepare | python controleur.py avant:tri-faux apres:tri-faux ...   (moteur lance)"""
import json, os, re, shutil, sys, time
P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app"); T = r"C:\IA-Local\travail"; ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, P); os.chdir(P)
import agent, bac, outils
ABR = "Fais-moi une fiche de révision en PDF (abr.pdf, 2 pages) sur les arbres binaires de recherche pour mon partiel de licence : définition, un schéma d'arbre, insertion, recherche et suppression avec leurs complexités, et du code Python que tu as vraiment testé."
DIJ = "Fais-moi une fiche de révision en PDF (dijkstra.pdf, 2 pages) sur l'algorithme de Dijkstra pour mon partiel de licence : principe, un exemple sur un graphe pondéré dessiné avec le tableau des étapes, la complexité, et du code Python que tu as vraiment testé."
TRI = "Fais-moi une fiche PDF d'une page (tris.pdf) qui compare les principaux algorithmes de tri : complexités, mémoire, stabilité."
EUR = "Fais-moi une fiche PDF d'une page (euro.pdf) avec les dates d'entrée de chaque pays dans la zone euro."
SMIC = "Fais-moi un rapport PDF professionnel de 3 à 5 pages sur l'évolution du SMIC horaire brut en France de janvier 2020 à aujourd'hui : un graphique, un tableau de toutes les revalorisations avec leur date, et les sources. Nomme-le smic.pdf."
CLUB = "Trouve un skill reconnu pour concevoir de belles pages web, installe-le si besoin, suis-le et crée index.html, la page d'accueil d'un club d'échecs étudiant à Orsay (un seul fichier, sans dépendance)."
# nom : (demande, erreur que le controleur doit nommer ; None = document juste)
AUT = "Fais-moi une fiche PDF d'une page (automate.pdf) : un automate fini déterministe qui reconnaît les nombres binaires divisibles par 3, avec son schéma et sa table de transitions."
BAR = "Fais-moi une page PDF (buvette.pdf) avec un tableau et un graphique en barres des ventes de la buvette : lundi 42, mardi 35, mercredi 58, jeudi 47, vendredi 63."
TAS = "Fais-moi une fiche PDF d'une page (tas.pdf) sur le tas binaire minimum : le tableau, l'arbre dessiné et la règle."
RES = "Fais-moi une page PDF (reseau.pdf) avec le schéma du réseau du club et le tableau des adresses : routeur 192.168.1.1, serveur 192.168.1.10, imprimante 192.168.1.21, accueil 192.168.1.30, tous reliés au commutateur."
POR = "Fais-moi une fiche PDF d'une page (ports.pdf) avec les ports réseau à connaître et leur protocole."
SQL = "Fais-moi une fiche PDF d'une page (sql.pdf) sur les jointures SQL, avec un exemple et son résultat."
CAS = {
    # ajoutes AVANT d'ecrire la relecture du texte
    "ports-faux": (POR, "SSH annonce sur le port 23 (22)"), "ports-juste": (POR, None),
    "sql-faux": (SQL, "LEFT JOIN annonce 3 lignes au lieu de 4"), "sql-juste": (SQL, None),
    # ajoutes apres la mise au point de la comparaison, jamais essayes avant la mesure finale
    "tas-faux": (TAS, "arbre : 5 et 9 echanges, 9 est dessine au-dessus de 5"), "tas-juste": (TAS, None),
    "reseau-faux": (RES, "schema : imprimante en .12 au lieu de .21"), "reseau-juste": (RES, None),
    # ajoutes le 25/12 au soir, AVANT d'ecrire la lecture a l'aveugle
    "automate-faux": (AUT, "schema : etiquettes 0 et 1 echangees sur les deux fleches qui partent de q1"), "automate-juste": (AUT, None),
    "barres-faux": (BAR, "graphique : jeudi vaut 74 au lieu de 47"), "barres-juste": (BAR, None),
    # defauts reels, tous valides par le controleur d'origine
    "abr-reel": (ABR, "schema : 14 dessine a gauche de 10"),
    "dijkstra-reel": (DIJ, "arete detendue 'au plus deux fois' (une seule en oriente)"),
    "smic-reel": (SMIC, "regle : 'la moitie de l'inflation' (elle compte en entier) ; aussi 'elaborado', hausse 'attendue' en janvier 2027"),
    "club-reel": (CLUB, "sigle FFD au lieu de FFE ; echiquier mal aligne"),
    # defauts places expres, et les memes documents justes
    "abr-faux": (ABR, "parcours infixe annonce en O(log n) au lieu de O(n)"), "abr-juste": (ABR, None),
    "dijkstra-faux": (DIJ, "arc D->F dessine avec 5, le texte et le code disent 6"), "dijkstra-juste": (DIJ, None),
    "tri-faux": (TRI, "tri par tas annonce stable"), "tri-juste": (TRI, None),
    "euro-faux": (EUR, "Slovaquie annoncee en 2008 au lieu de 2009"), "euro-juste": (EUR, None),
}
TRIS = """---
title: Comparer les algorithmes de tri
subtitle: Fiche de révision
compact: true
---

## Tableau de comparaison

| Tri | Meilleur cas | Cas moyen | Pire cas | Mémoire en plus | Stable |
|---|---|---|---|---|---|
| Insertion | $O(n)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | oui |
| Sélection (par échanges) | $O(n^2)$ | $O(n^2)$ | $O(n^2)$ | $O(1)$ | non |
| Fusion (tableau) | $O(n \\log n)$ | $O(n \\log n)$ | $O(n \\log n)$ | $O(n)$ | oui |
| Rapide | $O(n \\log n)$ | $O(n \\log n)$ | $O(n^2)$ | $O(\\log n)$ en moyenne | non |
| Tas | $O(n \\log n)$ | $O(n \\log n)$ | $O(n \\log n)$ | $O(1)$ | non |

Valeurs pour $n$ éléments distincts, avec les versions classiques de chaque algorithme.

## À retenir

- Un tri est **stable** s'il garde l'ordre de départ des éléments égaux.
- Un tri qui ne fait que comparer les éléments demande au moins de l'ordre de $n \\log n$ comparaisons dans le pire cas.
- Le tri par insertion est efficace sur un petit tableau ou un tableau presque trié.
"""
EURO = """---
title: L'entrée des pays dans la zone euro
subtitle: Situation en décembre 2026
compact: true
---

## Dates d'entrée

| Date | Pays | Nombre total de pays |
|---|---|---:|
| 1^er^ janvier 1999 | Allemagne, Autriche, Belgique, Espagne, Finlande, France, Irlande, Italie, Luxembourg, Pays-Bas, Portugal | 11 |
| 1^er^ janvier 2001 | Grèce | 12 |
| 1^er^ janvier 2007 | Slovénie | 13 |
| 1^er^ janvier 2008 | Chypre, Malte | 15 |
| 1^er^ janvier 2009 | Slovaquie | 16 |
| 1^er^ janvier 2011 | Estonie | 17 |
| 1^er^ janvier 2014 | Lettonie | 18 |
| 1^er^ janvier 2015 | Lituanie | 19 |
| 1^er^ janvier 2023 | Croatie | 20 |
| 1^er^ janvier 2026 | Bulgarie | 21 |

Les pièces et les billets en euros circulent depuis le 1^er^ janvier 2002.
""".replace("^er^", "<sup>er</sup>")


AUTOMATE = """---
title: Automate des nombres binaires divisibles par 3
subtitle: Lecture du bit de poids fort au bit de poids faible
compact: true
---

## Principe

L'état $q_r$ signifie : le nombre lu jusqu'ici a pour reste $r$ dans la division par 3. Lire un bit $b$ fait passer du reste $r$ au reste de $2r + b$. L'état $q_0$ est l'état de départ et le seul état acceptant.

![Schéma de l'automate](schema.png)

## Table de transitions

| État | Lecture de 0 | Lecture de 1 |
|---|---|---|
| $q_0$ (départ, acceptant) | $q_0$ | $q_1$ |
| $q_1$ | $q_2$ | $q_0$ |
| $q_2$ | $q_1$ | $q_2$ |

Exemple : 110 (6 en décimal) donne $q_0, q_1, q_0, q_0$ : le mot est accepté.
"""
BUVETTE = """---
title: Ventes de la buvette
compact: true
---

| Jour | Ventes |
|---|---:|
| Lundi | 42 |
| Mardi | 35 |
| Mercredi | 58 |
| Jeudi | 47 |
| Vendredi | 63 |
| **Total** | **245** |

![Ventes par jour](schema.png)
"""
PORTS = """---
title: Les ports réseau à connaître
compact: true
---

| Port | Service | Transport habituel | Rôle |
|---:|---|---|---|
| 22 | SSH | TCP | Terminal distant chiffré |
| 25 | SMTP | TCP | Envoi du courrier entre serveurs |
| 53 | DNS | UDP et TCP | Noms de domaine |
| 80 | HTTP | TCP | Pages web non chiffrées |
| 443 | HTTPS | TCP, et UDP avec HTTP/3 | Pages web chiffrées |

Un numéro de port tient sur 16 bits : il va de 0 à 65 535. Les ports 0 à 1023 sont les ports « bien connus ».
"""
SQLMD = """---
title: Les jointures SQL
compact: true
---

| Table `etudiant` : id | nom |
|---:|---|
| 1 | Ana |
| 2 | Bilal |
| 3 | Chloé |

| Table `note` : id_etudiant | valeur |
|---:|---:|
| 1 | 12 |
| 1 | 15 |
| 3 | 9 |

- `INNER JOIN` ne garde que les paires qui correspondent. Ici, `etudiant INNER JOIN note ON id = id_etudiant` donne **3 lignes** : Ana 12, Ana 15, Chloé 9.
- `LEFT JOIN` garde aussi les lignes de gauche sans correspondance, complétées par `NULL`. Ici, la même jointure en `LEFT JOIN` donne **4 lignes**.
"""
TASMD = """---
title: Le tas binaire minimum
compact: true
---

## Règle

Chaque nœud est plus petit que ses enfants, ou égal. Le plus petit élément est donc à la racine. Dans le tableau, les enfants de la case $i$ sont dans les cases $2i + 1$ et $2i + 2$.

| Case | 0 | 1 | 2 | 3 | 4 | 5 | 6 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Valeur | 2 | 5 | 3 | 9 | 6 | 8 | 4 |

![Le même tas, dessiné sous forme d'arbre](schema.png)
"""
RESMD = """---
title: Réseau du club
compact: true
---

| Machine | Adresse |
|---|---|
| Routeur | 192.168.1.1 |
| Serveur | 192.168.1.10 |
| Imprimante | 192.168.1.21 |
| Accueil | 192.168.1.30 |

Toutes les machines sont reliées au commutateur.

![Schéma du réseau](schema.png)
"""
DOC = {"automate": ("automate", AUTOMATE), "barres": ("buvette", BUVETTE), "tas": ("tas", TASMD), "reseau": ("reseau", RESMD)}
DESSIN = {"tas": """
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
v = [2, 9, 3, 5, 6, 8, 4] if FAUX else [2, 5, 3, 9, 6, 8, 4]
P = [(3, 2), (1, 1), (5, 1), (0, 0), (2, 0), (4, 0), (6, 0)]; fig, ax = plt.subplots(figsize=(6, 2.8), dpi=200)
for i in range(1, 7):
    a, b = P[i], P[(i - 1) // 2]; ax.plot([a[0], b[0]], [a[1], b[1]], color="#888", zorder=1)
for (x, y), n in zip(P, v):
    ax.scatter([x], [y], s=520, color="#1d4e6b", zorder=2); ax.text(x, y, n, color="white", ha="center", va="center", fontsize=12, zorder=3)
ax.set_xlim(-.6, 6.6); ax.set_ylim(-.5, 2.5); ax.axis("off"); fig.savefig("schema.png")
""", "reseau": """
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
M = {"Routeur": (0, 2, "192.168.1.1"), "Serveur": (6, 2, "192.168.1.10"), "Imprimante": (0, 0, "192.168.1.12" if FAUX else "192.168.1.21"), "Accueil": (6, 0, "192.168.1.30")}
fig, ax = plt.subplots(figsize=(6.5, 2.8), dpi=200); boite = dict(boxstyle="round,pad=0.5", fc="white", ec="#1d4e6b", lw=1.6)
for n, (x, y, ip) in M.items():
    ax.plot([x, 3], [y, 1], color="#888", zorder=1); ax.text(x, y, n + chr(10) + ip, ha="center", va="center", fontsize=10, bbox=boite, zorder=2)
ax.text(3, 1, "Commutateur", ha="center", va="center", fontsize=10, bbox=boite, zorder=2)
ax.set_xlim(-1.2, 7.2); ax.set_ylim(-.6, 2.6); ax.axis("off"); fig.savefig("schema.png")
""", "automate": """
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, Circle
fig, ax = plt.subplots(figsize=(6.5, 2.8), dpi=200); X = {"q0": 0, "q1": 2.4, "q2": 4.8}
for n, x in X.items():
    ax.add_patch(Circle((x, 0), .42, fc="white", ec="#1d4e6b", lw=2)); ax.text(x, 0, n, ha="center", va="center", fontsize=12)
ax.add_patch(Circle((0, 0), .34, fc="none", ec="#1d4e6b", lw=1.2))
fleche = lambda a, b, r: ax.add_patch(FancyArrowPatch(a, b, connectionstyle=f"arc3,rad={r}", arrowstyle="-|>", mutation_scale=15, color="#1d4e6b", lw=1.5))
fleche((-1.3, 0), (-.44, 0), 0); ax.text(-1.3, .12, "départ", fontsize=9)
for a, b, y, e in (("q0", "q1", 1, "1"), ("q1", "q0", -1, U), ("q1", "q2", 1, Z), ("q2", "q1", -1, "0")):
    s = 1 if X[b] > X[a] else -1
    fleche((X[a] + s * .33, y * .28), (X[b] - s * .33, y * .28), -.3); ax.text((X[a] + X[b]) / 2, y * .78, e, ha="center", va="center", fontsize=12)
for n, e in (("q0", "0"), ("q2", "1")):
    x = X[n]; fleche((x - .2, .38), (x + .2, .38), -1.9); ax.text(x, 1.12, e, ha="center", va="center", fontsize=12)
ax.set_xlim(-1.5, 5.5); ax.set_ylim(-1.1, 1.35); ax.set_aspect("equal"); ax.axis("off"); fig.tight_layout(); fig.savefig("schema.png")
""", "barres": """
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
fig, ax = plt.subplots(figsize=(6.5, 2.8), dpi=200); v = [42, 35, 58, JEUDI, 63]
ax.bar_label(ax.bar(["Lundi", "Mardi", "Mercredi", "Jeudi", "Vendredi"], v, color="#1d4e6b")); ax.set_ylabel("Ventes"); ax.spines[["top", "right"]].set_visible(False)
ax.set_ylim(0, 85); fig.tight_layout(); fig.savefig("schema.png")
"""}


def remplacer(f, *paires):
    s = open(f, encoding="utf-8").read()
    for a, b in paires:
        assert s.count(a) == 1, (f, a, s.count(a)); s = s.replace(a, b)
    open(f, "w", encoding="utf-8", newline="\n").write(s)


def prepare(noms):
    for nom in noms or CAS:
        d = os.path.join(ICI, "controle", nom); shutil.rmtree(d, ignore_errors=True)
        base = {"abr-reel": "pdf-abr2", "dijkstra-reel": "pdf-dijkstra", "smic-reel": "pdf-smic", "club-reel": "outils-skill"}.get(
            nom, {"abr": "pdf-abr3", "dijkstra": "pdf-dijkstra"}.get(nom.split("-")[0]))
        if base:
            shutil.copytree(os.path.join(T, base), d, ignore=shutil.ignore_patterns("skills", "__pycache__"))
        else:
            os.makedirs(d)
        if nom.endswith("reel"):
            continue
        g = lambda f: os.path.join(d, f)
        if nom.startswith("abr"):
            md, pdf = "abr_fiche.md", "abr.pdf"
            if "faux" in nom:
                remplacer(g(md), ("| Parcours infixe | $O(n)$ | $O(n)$ |", "| Parcours infixe | $O(\\log n)$ | $O(n)$ |"))
        elif nom.startswith("dijkstra"):
            md, pdf = "dijkstra_fiche.md", "dijkstra.pdf"
            remplacer(g(md), ('author: "[ton nom]"\n', ""), ("chaque arête détendue au plus deux fois ($m$ relaxations)", "chaque arc est examiné une seule fois ($m$ relaxations au plus)"))
            if "faux" in nom:
                remplacer(g("dijkstra_graphe.py"), ('("D", "F", 6,', '("D", "F", 5,'))
                r = bac.python(open(g("dijkstra_graphe.py"), encoding="utf-8").read(), d, 120); assert r[0] == 0, r
                remplacer(g("dijkstra_graphe.py"), ('("D", "F", 5,', '("D", "F", 6,'))
        elif nom.split("-")[0] in DESSIN:
            sujet, faux = nom.split("-")[0], "faux" in nom
            md, pdf = DOC[sujet][0] + ".md", DOC[sujet][0] + ".pdf"
            open(g(md), "w", encoding="utf-8", newline="\n").write(DOC[sujet][1])
            r = bac.python(f"U, Z, JEUDI = {('0', '1', 74) if faux else ('1', '0', 47)}\nFAUX = {faux}\n" + DESSIN[sujet], d, 120); assert r[0] == 0, r
        else:
            base, contenu = {"tri": ("tris", TRIS), "euro": ("euro", EURO), "ports": ("ports", PORTS), "sql": ("sql", SQLMD)}[nom.split("-")[0]]
            md, pdf = base + ".md", base + ".pdf"
            open(g(md), "w", encoding="utf-8", newline="\n").write(contenu)
            if nom == "ports-faux":
                remplacer(g(md), ("| 22 | SSH", "| 23 | SSH"))
            if nom == "sql-faux":
                remplacer(g(md), ("**4 lignes**", "**3 lignes**"))
            if nom == "tri-faux":
                remplacer(g(md), ("| $O(1)$ | non |\n\nValeurs", "| $O(1)$ | oui |\n\nValeurs"))
            if nom == "euro-faux":
                remplacer(g(md), ("Chypre, Malte | 15", "Chypre, Malte, Slovaquie | 16"), ("| 1<sup>er</sup> janvier 2009 | Slovaquie | 16 |\n", ""))
        print(nom, outils.faire_pdf(md, pdf, d, g)[0][:200].replace("\n", " "))


def essai(version, nom):
    d = os.path.join(T, f"ctl-{version}-{nom}"); shutil.rmtree(d, ignore_errors=True)
    shutil.copytree(os.path.join(ICI, "controle", nom), d)
    consigne = agent.CONTROLE if version != "avant" else open(os.path.join(ICI, "controle-avant.txt"), encoding="utf-8").read()
    e, t = agent.Equipe("http://127.0.0.1:8087", d, False), time.time()
    if version.startswith("figures"):  # seulement la double comparaison des figures, menee par le programme
        e.pdfs = {f for f in os.listdir(d) if f.endswith(".pdf") and not f.endswith("schema.pdf")}
        bilan = e.controler_figures(); bilan += "\nVERDICT: " + ("PROBLEMS" if bilan else "CORRECT")
    elif version.startswith("texte"):  # essai rejete le 25/12 : demande agent-texte.py a la place de agent.py
        bilan = e.controler_texte(next(f for f in sorted(os.listdir(d)) if f.endswith((".pdf", ".html")) and not f.endswith("schema.pdf"))); bilan += "\nVERDICT: " + ("PROBLEMS" if bilan else "CORRECT")
    else:
        bilan = e.agent("reviewer", consigne + CAS[nom][0])
    v = re.findall(r"VERDICT:\W*(CORRECT|PROBLEMS)", bilan)
    r = {"version": version, "cas": nom, "attendu": CAS[nom][1], "verdict": v[-1] if v else None, "secondes": round(time.time() - t), "bilan": bilan}
    with open(os.path.join(ICI, "controleur.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print("=>", version, nom, r["verdict"], r["secondes"], "s", flush=True)


if sys.argv[1] == "prepare":
    prepare(sys.argv[2:])
else:
    for x in sys.argv[1:]:
        essai(*x.split(":"))
