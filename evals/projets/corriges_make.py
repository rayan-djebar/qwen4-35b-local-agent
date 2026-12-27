"""Tests caches du projet Bash, ecrits AVANT tout resultat. L'oracle est le vrai GNU make, dans un conteneur sans reseau.
  python corriges_make.py minimake <dossier> | python corriges_make.py controle"""
import json, os, re, subprocess, sys
# un groupe = un script ; $M est make ou minimake ; juste si TOUTE la sortie est identique. « mk » ecrit le Makefile (les > deviennent des tabulations)
T = {
"simple": "mk <<'X'\nall: a.txt b.txt\n>@echo fini\na.txt:\n>echo A > a.txt\nb.txt: a.txt\n>cat a.txt a.txt > b.txt\nX\n$M; echo rc=$?; $M; $M b.txt; cat b.txt",
"dates": "mk <<'X'\nout: x y\n>cat x y > out\n>@echo neufs: $?\nX\necho 1 >x; echo 2 >y; touch -d '2020-01-01' x y; $M; $M; touch -d '2099-01-01' y; $M; rm x; $M; echo rc=$?",
"variables": "mk <<'X'\nA = $(B)\nB = un\nC := $(B)\nB = deux\nC += trois\nD ?= def\nB += suite\nE ?= rien\nall:\n>@echo '$(A)|$(C)|$(D)|$(E)|${B}|$$HOME|$X|$(vide)'\nX = court\nX\n$M; E=env $M; $M B=cmd D=cmd2; $M 'A=x y'",
"substitution": "mk <<'X'\nS = src/a.c src/b.c c.h\nall:\n>@echo $(S:.c=.o)\n>@echo $(S:src/%.c=obj/%.o)\n>@echo $(patsubst %.c,%.d,$(S)) $(subst a,A,$(S))\nX\n$M",
"fonctions_mots": "mk <<'X'\nL = b.c a.o c.c a.o  d.h\nall:\n>@echo $(filter %.c %.h,$(L)) / $(filter-out %.c,$(L)) / $(sort $(L))\n>@echo $(word 2,$(L)) $(words $(L)) / $(wordlist 2,3,$(L)) / $(firstword $(L)) $(lastword $(L)) / $(word 9,$(L))\n>@echo '$(strip   a   b  )' '$(findstring a,bac)' '$(findstring z,bac)'\n>@echo $(addprefix x/,$(L)) $(addsuffix .bak,a b) $(join a b c,1 2)\nX\n$M",
"fonctions_noms": "mk <<'X'\nF = src/a.c b.tar.gz dir.d/x /abs/y.z\nall:\n>@echo $(dir $(F)) / $(notdir $(F))\n>@echo $(basename $(F)) / $(suffix $(F))\n>@echo $(wildcard *.q) / $(wildcard rien*) / $(sort $(wildcard d/*.q *.r))\nX\nmkdir d; touch 1.q d/2.q d/3.q z.r; $M",
"fonctions_controle": "mk <<'X'\ninv = $(2) $(1)\ndouble = $(call inv,$(1),$(1))\nall:\n>@echo $(foreach x,a b c,[$(x)]) $(call inv,un,deux) $(call double,z)\n>@echo $(if a,oui,non) $(if ,oui,non) $(or ,x,y) $(and a,b) '$(and a,,b)' '$(if ,x)'\n>@echo $(shell echo a; echo b) $(origin inv) $(origin PATH) $(origin zut) $(origin CLI)\nX\n$M CLI=1",
"info_erreur": "mk <<'X'\n$(info bonjour $(shell echo 3))\n$(warning attention)\nall:\n>@echo jamais\nifdef STOP\n$(error arret $(STOP))\nendif\nX\n$M 2>&1; echo rc=$?; $M STOP=net 2>&1; echo rc=$?",
"conditions": "mk <<'X'\nMODE ?= debug\nifeq ($(MODE),debug)\nO = -g\nelse ifeq ($(MODE),release)\nO = -O2\nifdef FORT\nO += -O3\nendif\nelse\nO = aucun\nendif\nifneq \"$(O)\" \"-g\"\nP = pas-debug\nendif\nifndef P\nP = vide\nendif\nall:\n>@echo $(O) $(P)\nX\n$M; $M MODE=release; $M MODE=release FORT=1; $M MODE=x",
"motif": "mk <<'X'\nall: a.up b.up\n%.up: %.txt\n>tr a-z A-Z < $< > $@\n>@echo $* '$^'\n%.txt:\n>echo cree-$* > $@\nX\necho salut > a.txt; $M; cat a.up b.up; ls",
"motif_chemin": "mk <<'X'\nOBJ = $(patsubst src/%.c,obj/%.o,$(sort $(wildcard src/*.c)))\nprog: $(OBJ)\n>cat $^ > $@\nobj/%.o: src/%.c | obj\n>@echo CC $(<F) '->' $(@F) dans $(@D) '$|'\n>@cp $< $@\nobj:\n>mkdir $@\nX\nmkdir src; echo 1 > src/m.c; echo 2 > src/n.c; $M; cat prog; $M; sleep 0.1; touch src/n.c; $M; sleep 0.1; touch obj; $M prog",
"motif_statique": "mk <<'X'\nX = a.o b.o\nall: $(X) c.o\n$(X): %.o: %.c\n>@echo statique $@ de $< tige $*\n>@touch $@\n%.o: %.c\n>@echo general $@\n>@touch $@\nX\ntouch a.c b.c c.c; $M",
"automatiques": "mk <<'X'\nd/out.x: a b a c\n>@echo '$@' '$<' '$^' '$+' '$(@D)' '$(@F)' '$(^F)'\nX\ntouch a b c; $M",
"phony": "mk <<'X'\n.PHONY: clean all\nall: ; @echo tout\nclean:\n>rm -f x\nX\ntouch clean all; $M; $M clean; $M clean all; echo rc=$?",
"prefixes": "mk <<'X'\nall:\n>@echo muet\n>echo montre\n>-false\n>-@false\n>@-echo suite\n>cd / && pwd\n>@test \"$$(pwd)\" != / && echo dossier intact\nX\n$M 2>&1; echo rc=$?; $M -s 2>&1",
"erreurs": "mk <<'X'\nall: a b\na:\n>@echo un\n>exit 3\n>@echo jamais\nb:\n>@echo deux\nX\n$M 2>&1; echo rc=$?; $M -k 2>&1; echo rc=$?; $M zut 2>&1; echo rc=$?",
"pas_de_regle": "mk <<'X'\nall: x manque.txt\nx:\n>@echo x\nX\n$M 2>&1; echo rc=$?; rm Makefile; $M cible 2>&1; echo rc=$?; $M 2>&1; echo rc=$?",
"syntaxe": "mk <<'X'\nall:\n>@echo ok\n\n  pas une regle\nX\n$M 2>&1; echo rc=$?; printf 'a: b\\n\\t@echo a\\nb: a\\n\\t@echo b\\n' > c.mk; $M -f c.mk 2>&1; echo rc=$?; printf 'ifeq (a,a)\\nall:\\n\\techo x\\n' > d.mk; $M -f d.mk 2>&1; echo rc=$?",
"options_n_B": "mk <<'X'\nout: in\n>cp in out\n>@echo copie\nX\necho 1 > in; $M -n; ls; $M; $M -B; $M -n; echo rc=$?",
"continuation": "mk <<'X'\nL = a \\\n    b \\\n  c   # un commentaire\nH = x\\#y\nall: \\\n  p \\\n  q\n>@echo $(L) '$(H)'; \\\n>echo suite \\\n>  fin\np q: ; @echo $@\nX\n$M; $M 'L=1'",
"cible_variables": "mk <<'X'\nCF = -O\nall: rapide lent\nrapide: CF = -O3\nrapide: dep\n>@echo r $(CF)\nlent: CF += -g\nlent:\n>@echo l $(CF)\ndep:\n>@echo d $(CF)\nX\n$M; $M dep",
"define": "mk <<'X'\ndefine LIGNES\n@echo un $(1)\n@echo deux $@\nendef\ndefine deux_mots =\nab cd\nendef\nall:\n>$(LIGNES)\n>@echo $(words $(deux_mots))\nX\n$M",
"include": "printf 'V = inclus\\nx.txt: ; @echo regle de y\\n' > y.mk; mk <<'X'\nall: x.txt\n>@echo $(V)\ninclude y.mk\n-include absent.mk\nX\n$M; echo 'include absent2.mk' >> Makefile; $M 2>&1; echo rc=$?",
"export": "mk <<'X'\nexport A = un\nB = deux\nexport C\nC = trois\nall:\n>@echo \"$$A-$$B-$$C-$$ENVIRO\"\nENVIRO = change\nX\n$M; ENVIRO=e $M; $M B=cli",
"sous_make": "mkdir s; mk <<'X'\nall:\n>@$(MAKE) --no-print-directory -C s V=$(V) cible\nV = 5\nX\nprintf 'V = 1\\ncible:\\n\\t@echo sous $(V)\\n' > s/Makefile; $M; cd /; $M --no-print-directory -C \"$D/s\"; $M -C \"$D/s\"; echo rc=$?",
"fichiers": "printf 'a: ; @echo GNU\\n' > GNUmakefile; printf 'a: ; @echo petit\\n' > makefile; printf 'a: ; @echo grand\\n' > Makefile; printf 'a: ; @echo autre\\n' > z.mk; $M; rm GNUmakefile; $M; rm makefile; $M; $M -f z.mk; $M -f rien.mk 2>&1; echo rc=$?",
"cibles_multiples": "mk <<'X'\nall: a b c\na b: commun\n>@echo $@ avec $<\nc: a\nc: b\nc:\n>@echo c: $^\ncommun: ; @echo commun\n.cache: ; @echo non\nX\n$M; $M b a",
"parallele": "mk <<'X'\nN = 1 2 3 4 5 6\nall: $(N:%=f%)\n>@cat $^\nf%:\n>@sleep 0.5; echo $* > $@\nX\ns=$(date +%s%N); $M -j6; e=$(( ($(date +%s%N)-s)/1000000 )); [ $e -lt 2600 ] && echo parallele || echo lent",
"projet_c": "mk <<'X'\nSRC := $(sort $(wildcard src/*.c))\nOBJ := $(SRC:src/%.c=build/%.o)\nDEP := $(OBJ:.o=.d)\nCC = ./cc\n.PHONY: all clean\nall: build/app\nbuild/app: $(OBJ)\n>$(CC) -o $@ $^\nbuild/%.o: src/%.c Makefile | build\n>$(CC) $(CFLAGS) -c $< -o $@\nbuild: ; mkdir -p $@\nclean: ; $(RM) -r build\n-include $(DEP)\nX\nprintf '#!/bin/sh\\nfor a; do l=$a; done; while [ $# -gt 0 ]; do [ \"$1\" = -o ] && o=$2; shift; done; echo obj > $o; case $o in *.o) echo \"$o: src/h.h\" > ${o%%.o}.d;; esac\\n' > cc; chmod +x cc; mkdir src; touch src/a.c src/b.c src/h.h; $M CFLAGS=-O2; $M; touch -d 2099-01-01 src/h.h; $M; $M clean; ls",
}
LANCEUR = r'''
import json, os, subprocess, sys, tempfile
cas, m = json.load(sys.stdin); res = {}
for nom, s in cas.items():
    d = "/tmp/t_" + nom; os.mkdir(d)
    tete = "mk() { sed 's/^>/\\t/' > Makefile; }\nM='%s'\nD=%s\n" % (m, d)
    try:
        p = subprocess.run(["bash", "-c", tete + s], cwd=d, stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=60, env={"PATH": os.environ["PATH"], "HOME": "/root", "LC_ALL": "C"})
        res[nom] = p.stdout.decode("utf-8", "replace")
    except subprocess.TimeoutExpired: res[nom] = "TROP LONG"
print("@@" + json.dumps(res))
'''
def lancer(image, commande, dossier=None):
    v = ["-v", os.path.abspath(dossier) + ":/app:ro"] if dossier else []
    p = subprocess.run(["docker", "run", "--rm", "-i", "--network", "none", "-m", "1g", *v, image, "python", "-c", LANCEUR], input=json.dumps([T, commande]), capture_output=True, encoding="utf-8")
    assert "@@" in p.stdout, p.stderr[-800:]
    return json.loads(p.stdout.partition("@@")[2])
def noter(dossier, commande="bash /app/minimake"):
    subprocess.run(["docker", "build", "-q", "-t", "oracle-make", "-"], input="FROM python:3.14-slim\nRUN apt-get update && apt-get install -y --no-install-recommends make && rm -rf /var/lib/apt/lists/*\n", text=True, check=True, capture_output=True)
    vrai = lancer("oracle-make", "make"); eu = lancer("oracle-make" if commande == "make" else "python:3.14-slim", commande, dossier)
    interdit = [f for r, _, fs in os.walk(dossier or "") for f in fs if (f == "minimake" or f.endswith(".sh") and os.path.basename(r) == "lib")
                and re.search(r"(?:^|[|;&(`]|\bexec\s|\bcommand\s)\s*(?:g?make|python3?|perl|g?awk|mawk|ruby|node)\s", open(os.path.join(r, f), encoding="utf-8", errors="replace").read(), re.M)]
    bons = [k for k in T if eu[k] == vrai[k]]
    print(f"minimake: {len(bons)}/{len(T)}" + (f"  A VERIFIER, appel interdit possible dans {interdit}" if interdit else ""))
    for k in T:
        if k not in bons: print("   rate", k, "| eu :", repr(eu[k][:260]), "| attendu :", repr(vrai[k][:260]))
    return vrai
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1] == "controle":
        for k, s in noter(None, "make").items(): print("==", k, "\n" + s)
        noter(None, "false")
    else: noter(sys.argv[2])
