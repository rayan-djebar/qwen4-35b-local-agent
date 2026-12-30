"""python relecture.py <projet> <dossier harbor de depart>   cree la tache harbor/<projet>-relecture (1 h) : le modele reprend son programme fini
et le fait relire en boucle par un agent neuf (`relecteur`), jusqu'a une relecture sans probleme. Aucun test cache n'est montre."""
import glob, os, shutil, sys
ICI = os.path.dirname(os.path.abspath(__file__)); projet, depart = sys.argv[1:]
app, = glob.glob(f"C:/IA-Local/travail/harbor/{depart}/*/artifacts/app"); T = f"{ICI}/harbor/{projet}-relecture"; B = f"{ICI}/harbor/{projet}-controle3"
shutil.rmtree(T, ignore_errors=True); shutil.copytree(B, T)
shutil.copytree(app, T + "/environment/app", ignore=shutil.ignore_patterns("__pycache__", ".pytest_cache", ".git", ".qwen", "make-src"))
with open(T + "/environment/Dockerfile", "a", encoding="utf-8", newline="\n") as f: f.write("COPY app/ /app/\nRUN cd /app && git init -q && git add -A && git -c user.name=x -c user.email=x@x commit -qm depart\n")
t = open(T + "/task.toml", encoding="utf-8").read(); assert "9000.0" in t
open(T + "/task.toml", "w", encoding="utf-8", newline="\n").write(t.replace("9000.0", "3600.0").replace(projet + "-controle3", projet + "-relecture"))
open(T + "/instruction.md", "w", encoding="utf-8", newline="\n").write("""The program in /app was written for the request at the end of /app/DEMANDE.md (section "Request"). Its own checks pass, but it still has serious faults that they do not see. Find and fix them, in rounds:

1. Call the `relecteur` agent. Give it only the folder and the place of the request. Do not tell it what was tested, what passes or what you suspect: it would look at the same places as you.
2. For each problem it proves, add a case to `controle/`, fix the cause (and the same fault elsewhere), run `controle.sh`, then commit.
3. Start again with a new `relecteur`, until one of them proves no problem.
""")
print(T, sorted(os.listdir(T + "/environment/app")))
