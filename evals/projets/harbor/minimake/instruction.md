Réécris l'outil `make` en Bash pur : un script exécutable `minimake` à la racine du dossier de travail, avec ses modules dans `lib/*.sh`. Il doit se comporter comme GNU make (mêmes lignes affichées, même code de retour, mêmes fichiers produits), pour ce sous-ensemble.

Utilisation : `minimake [-f fichier] [-C dossier] [-n] [-s] [-k] [-B] [-j N] [--no-print-directory] [VAR=valeur ...] [cible ...]`
Sans -f, il lit GNUmakefile, makefile ou Makefile, dans cet ordre. Sans cible, il fait la première cible qui ne commence pas par un point. Le script peut être appelé depuis n'importe quel dossier.

À gérer :
- règles : plusieurs cibles, prérequis, prérequis d'ordre seulement (après |), recettes en lignes commençant par une tabulation ou après un point-virgule, prérequis d'une même cible répartis sur plusieurs lignes, .PHONY, règles à motif (%.o: %.c), règles à motif statiques (a.o b.o: %.o: %.c) ;
- reconstruction seulement si la cible manque ou est plus vieille qu'un prérequis ; les prérequis sont faits avant, une seule fois chacun ; suppression des fichiers intermédiaires non demandée ;
- variables : =, :=, ?=, +=, expansion récursive ou immédiate, $(X), ${X}, $X, $$, remplacements $(X:.c=.o) et $(X:%.c=%.o), variables d'environnement, variables de la ligne de commande (prioritaires sur le fichier), export, variables propres à une cible (cible: X = 1), define ... endef ;
- variables automatiques : $@ $< $^ $+ $? $* $| et leurs formes $(@D) $(@F) $(<D) $(<F) $(*F) ;
- fonctions : wildcard, patsubst, subst, filter, filter-out, sort, word, words, wordlist, firstword, lastword, dir, notdir, basename, suffix, addprefix, addsuffix, join, strip, findstring, foreach, call, if, or, and, shell, info, warning, error, origin ;
- conditions ifeq, ifneq, ifdef, ifndef, else, else ifeq, endif, imbriquées ; include et -include ;
- chaque ligne de recette est affichée puis lancée dans son propre /bin/sh ; préfixes @ (ne pas afficher) et - (ignorer l'erreur) ; lignes continuées par \ ; commentaires # ; $(MAKE) rappelle ce même script ;
- messages, qui commencent par `make:` comme ceux du vrai outil : « make: 'x' is up to date. », « make: Nothing to be done for 'x'. », « make: *** No rule to make target 'x'.  Stop. » (et la forme avec needed by), « make: *** [Makefile:3: x] Error 1 », « Makefile:4: *** missing separator.  Stop. », dépendance circulaire abandonnée ; erreurs sur la sortie d'erreur, code de retour 2 ;
- options : -n affiche sans exécuter, -s n'affiche pas les commandes, -k continue après une erreur, -B refait tout, -j N accepte plusieurs tâches en même temps.

Interdit d'appeler make, python, perl, awk ou un autre langage : seulement Bash et les commandes de base (coreutils, grep, sed). Le script doit passer sans erreur `bash -n`. Écris aussi des tests.

Dossier de travail : /app
