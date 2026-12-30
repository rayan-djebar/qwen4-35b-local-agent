# communaute.sh projets <nom> ["minisql minipython minimake"]   les gros projets avec Qwen Code, 2 h 30 chacun, puis la note de corriges.py
# communaute.sh tb21 <nom>         les 20 taches de Terminal-Bench 2.1 (temps limite x 2,5, comme le classement des modeles locaux)
# MULT=3 : temps maximum multiplie (modeles lents).
# REGLAGES=fichier.json : autres reglages de Qwen Code. La cle factice doit etre un mot introuvable dans du code : Harbor la remplace par [REDACTED] dans les fichiers rendus.
export PATH="$PATH:$HOME/.local/bin:$LOCALAPPDATA/Programs/DockerDesktop/resources/bin" PYTHONUTF8=1 OPENAI_API_KEY=cle-factice-7f3a9c; J=C:/IA-Local/travail/harbor; cd /c/IA-Local/evals
H="harbor run -a qwen-coder -m qwen4-local --base-url http://host.docker.internal:8087/v1 --api-key-name OPENAI_API_KEY --ak config=C:/IA-Local/evals/${REGLAGES:-reglages-conteneur.json} --ak version=0.32.0 -n 1 -k 1 -y -q -o $J --agent-timeout-multiplier ${MULT:-1}"
case $1 in
projets) for q in ${3:-minisql minipython minimake}; do
    $H -p projets/harbor/$q --job-name $2-$q
    d=$(ls -d $J/$2-$q/*/artifacts/app 2>/dev/null | head -1); echo "== $2 $q ($d)"
    grep -rqI 'REDACTED' "$d" && echo "ATTENTION : texte masque par Harbor"
    case $q in nl2-*) n="nl2.py note";; minimake*) n=corriges_make.py;; *) n=corriges.py;; esac
    python projets/$n $q "$d" | tee $J/$2-$q-note.txt | grep -aE '^(mini|nl2)'
    echo "$2 $q $(grep -aE '^(mini|nl2)' $J/$2-$q-note.txt | grep -oE '[0-9]+/[0-9]+' | head -1)" >> projets/resultats.txt; done;;
tb21) if [[ $2 == *-tb21duel && $2 != swift* ]]; then   # duel : une tache a la fois, celles ratees par Swift d'abord ; il faut 10/10 (Swift : 7/10), donc arret au premier echec
      n=0; for t in raman-fitting extract-moves-from-video path-tracing-reverse $(tr -d "\r" < tb21/taches-duel.txt | grep -vxE 'raman-fitting|extract-moves-from-video|path-tracing-reverse'); do
        $H -p tb21/depot/tasks -i "*$t" --agent-timeout-multiplier ${MULT:-2.5} -o $J/$2 --job-name $t; n=$((n+1)); r=$(cat $J/$2/$t/*/verifier/reward.txt 2>/dev/null)
        echo "$(date +%d-%H:%M) $2 $t : note ${r:-absente}" >> nuit/suivi.txt
        [[ $r =~ ^0(\.0)?$ ]] && { echo "$(date +%d-%H:%M) $2 : arret au premier echec, $n tache(s) essayee(s) sur 10" >> nuit/suivi.txt; break; }; done; exit 0; fi
    $H -p tb21/depot/tasks $(sed 's#^#-i *#' tb21/${TACHES:-taches.txt} | tr -d "\r" | tr "\n" " ") --agent-timeout-multiplier ${MULT:-2.5} --job-name $2;;
esac
