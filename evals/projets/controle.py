"""python controle.py <projet>   cree la tache harbor/<projet>-controle : la meme demande, donnee par la commande /projet, avec le controle de fin du bac a sable.
Ecrit aussi ../reglages-high-262k-controle.json (reglages-high-262k.json + le hook)."""
import json, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); P = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app"); projet = sys.argv[1]; SUITE = "-controle" + "".join(sys.argv[2:])   # controle.py minipython 2 -> minipython-controle2
T = f"{ICI}/harbor/{projet}{SUITE}"; shutil.rmtree(T, ignore_errors=True); shutil.copytree(f"{ICI}/harbor/{projet}", T)
lire = lambda f: open(f, encoding="utf-8").read()
def ecrire(f, t): open(f, "w", encoding="utf-8", newline="\n").write(t)
methode = lire(P + "/commands/projet.md").split("---", 2)[2].strip(); assert "{{args}}" in methode
ecrire(T + "/environment/DEMANDE.md", methode.replace("{{args}}", "the request at the end of this file.") + "\n\n---\n\n# Request\n\n" + lire(T + "/instruction.md"))
ecrire(T + "/instruction.md", "Read /app/DEMANDE.md and do what it asks, in /app.\n")
ecrire(T + "/task.toml", lire(T + "/task.toml").replace(projet, projet + SUITE))
e = T + "/environment/"; shutil.copy(P + "/bac-a-sable/controle-fin.sh", e); shutil.copy(P + "/agents/relecteur.md", e); shutil.copytree(P + "/skills/scripts-shell", e + "scripts-shell")
s = lire(e + "Dockerfile"); assert " procps " in s
ecrire(e + "Dockerfile", s.replace(" procps ", " procps shellcheck ").rstrip() + "\nCOPY controle-fin.sh /usr/local/bin/\nRUN sed -i 's/\\r$//' /usr/local/bin/controle-fin.sh && chmod 755 /usr/local/bin/controle-fin.sh"
       "\nCOPY DEMANDE.md /app/\nCOPY relecteur.md /app/.qwen/agents/\nCOPY scripts-shell/ /app/.qwen/skills/scripts-shell/\n")
d, r = json.loads(lire(ICI + "/../reglages-high-262k.json")), json.loads(lire(P + "/bac-a-sable/reglages.json"))
ecrire(ICI + "/../reglages-high-262k-controle.json", json.dumps({**d, "hooks": r["hooks"], "stopHookBlockingCap": r["stopHookBlockingCap"]}, indent=2))
print(T, os.listdir(e))
