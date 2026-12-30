"""Examen final : NL2RepoBench (bibliotheques Python a recreer entierement a partir de leur documentation), note comme son post_processor.py.
  python nl2.py tire             tire 3 projets et cree harbor/nl2-<nom> (demande officielle, donnee par la commande /projet)
  python nl2.py note <nom> <dossier|vide>    tests officiels dans leur image ; « vide » = temoin, doit donner 0"""
import json, os, random, re, shutil, subprocess, sys, tempfile
ICI = os.path.dirname(os.path.abspath(__file__)).replace("\\", "/"); D = ICI + "/../nl2/depot/test_files/"; IMAGE = "ghcr.io/multimodal-art-projection/nl2repobench/%s:1.0"
lire = lambda f: open(f, encoding="utf-8").read()
nombre = lambda n: int(lire(D + n + "/test_case_count.txt"))
LOURDS = {"sklearn", "verifiers", "pytorch-grad-cam", "pandarallel"}   # apprentissage automatique : trop gros pour 4 Go
PAQUETS = {"setup.py", "pyproject.toml", "setup.cfg", "requirements.txt", "requirements-dev.txt", "requirements-test.txt", "tox.ini", "pytest.ini", "poetry.lock", "Pipfile", "Pipfile.lock", "environment.yml", "conda-env.yaml", "manifest.in", "MANIFEST.in"}
OFFICIELLE = "According to the start.md in the workspace, implement the entire project as per the requirements specified in the document, ensuring that the final product can be directly run in the current directory. The running requirements should comply with the <API Usage Guide> section of the document. Please complete this task step by step."
REGLE = "\n\nThe workspace is /app. This library already exists: installing, downloading or reading the original package, its source code or its tests is forbidden, for the program and for `controle.sh`. Expected results come from start.md only.\n"
def docker(*a, **k): return subprocess.run(["docker", *a], capture_output=True, text=True, encoding="utf-8", errors="replace", **k)
def tire():
    choix = sorted(n for n in os.listdir(D) if os.path.isdir(D + n) and 60 <= nombre(n) <= 700 and os.path.getsize(D + n + "/start.md") <= 70000 and n not in LOURDS)
    noms = random.Random("nl2-1").sample(choix, 3); print(len(choix), "projets possibles, tires :", noms)
    for n in noms:
        docker("pull", "-q", IMAGE % n, check=True); v = re.search(r"3\.\d+", docker("run", "--rm", IMAGE % n, "python", "--version", check=True).stdout)[0]
        base, T = ICI + "/harbor/minipython", f"{ICI}/harbor/nl2-{n}"; shutil.rmtree(T, ignore_errors=True); shutil.copytree(base, T)
        for f, avant, apres in (("task.toml", "minipython", "nl2-" + n), ("environment/Dockerfile", "python:3.14-slim", f"python:{v}-slim")):
            s = lire(f"{T}/{f}"); assert avant in s; open(f"{T}/{f}", "w", encoding="utf-8", newline="\n").write(s.replace(avant, apres))
        open(T + "/instruction.md", "w", encoding="utf-8", newline="\n").write(OFFICIELLE + REGLE)
        subprocess.run([sys.executable, ICI + "/controle.py", "nl2-" + n], check=True, stdout=subprocess.DEVNULL)
        E = T + "-controle/environment/"; shutil.copy(D + n + "/start.md", E); open(E + "Dockerfile", "a", newline="\n").write("COPY start.md /app/\n"); shutil.rmtree(T)
        print(f"nl2-{n}-controle : {nombre(n)} tests, Python {v}")
def note(n, dossier):
    n = n.removeprefix("nl2-").removesuffix("-controle")
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as t:
        W = t + "/workspace"
        if dossier == "vide": os.mkdir(W)
        else: shutil.copytree(dossier, W, symlinks=True, ignore=lambda r, fs: [f for f in fs if f in PAQUETS or f in (".git", ".qwen", "__pycache__")])
        for f in json.loads(lire(D + n + "/test_files.json")): shutil.rmtree(f"{W}/{f}", ignore_errors=True); os.path.isfile(f"{W}/{f}") and os.remove(f"{W}/{f}")
        c = docker("create", "-m", "3g", "-w", "/workspace", "-e", "PYTHONPATH=/workspace", IMAGE % n, "sleep", "1800", check=True).stdout.strip()
        try:
            docker("cp", W + "/.", c + ":/workspace", check=True); docker("start", c, check=True); s = ""
            for cmd in json.loads(lire(D + n + "/test_commands.json")): s += f"\n$ {cmd}\n" + (lambda p: p.stdout + p.stderr)(docker("exec", c, "timeout", "1200", "bash", "-c", cmd))
        finally: docker("rm", "-f", c)
    print(s[-6000:]); bons = sum(int(x) for x in re.findall(r"(\d+) passed", s)); print(f"nl2-{n}: {min(bons, nombre(n))}/{nombre(n)}")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); os.environ["PATH"] += os.pathsep + os.path.expandvars(r"%LOCALAPPDATA%\Programs\DockerDesktop\resources\bin")
    tire() if sys.argv[1] == "tire" else note(*sys.argv[2:])
