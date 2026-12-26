"""Quel outil le chef choisit-il pour une demande d'image ? Les outils ne sont pas executes, sauf load_skill."""
import os, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app"))
sys.stdout.reconfigure(encoding="utf-8", errors="replace")
import agent
CAS = [("image", "J'ai un cours de réseaux sur la poignée de main TCP (SYN, SYN-ACK, ACK). Génère-moi une belle image pour illustrer cette idée dans ma présentation."),
       ("image", "Fais-moi une image pour mon cours de systèmes d'exploitation sur l'interblocage (deadlock)."),
       ("image", "Je veux une illustration de couverture pour mon exposé sur la photosynthèse."),
       ("image", "Génère une photo d'un renard dans la neige au lever du soleil, format paysage."),
       ("code", "Fais-moi un schéma précis de la poignée de main TCP avec les numéros de séquence."),
       ("code", "Dessine l'arbre binaire de recherche obtenu en insérant 8, 3, 10, 1, 6, 14.")]
class Fini(Exception): pass
bons = 0
for attendu, demande in CAS:
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as d:
        e = agent.Equipe("http://127.0.0.1:8087", d, False)
        vrai, vu = e.utiliser, []
        def utiliser(nom, a):
            if nom in ("load_skill", "list_files", "find_skill"): return vrai(nom, a)
            vu.append((nom, a)); raise Fini
        e.utiliser = utiliser
        appel = e.appel
        def trace(*x):
            r = appel(*x); vu.append(("pense", (r[0].get("reasoning_content") or "")[-700:])); return r
        e.appel = trace
        try: e.agent("chef", demande)
        except Fini: pass
    nom, a = vu[-1]
    ok = (nom == "make_image") == (attendu == "image"); bons += ok
    print("OK" if ok else "RATE", attendu, "->", nom, str(a)[:900], "" if ok else "\n   PENSEE " + str(vu[-2]), flush=True)
print(bons, "/", len(CAS))
