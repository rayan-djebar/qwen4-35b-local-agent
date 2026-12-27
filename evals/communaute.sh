# communaute.sh projets <nom> ["minisql minipython minimake"]   les gros projets avec Qwen Code, 2 h 30 chacun, puis la note de corriges.py
# communaute.sh tb21 <nom>         les 20 taches de Terminal-Bench 2.1 (temps limite x 2,5, comme le classement des modeles locaux)
# REGLAGES=fichier.json : autres reglages de Qwen Code. La cle factice doit etre un mot introuvable dans du code : Harbor la remplace par [REDACTED] dans les fichiers rendus.
export PATH="$PATH:$HOME/.local/bin:$LOCALAPPDATA/Programs/DockerDesktop/resources/bin" PYTHONUTF8=1 OPENAI_API_KEY=cle-factice-7f3a9c; J=C:/IA-Local/travail/harbor; cd /c/IA-Local/evals
H="harbor run -a qwen-coder -m qwen4-local --base-url http://host.docker.internal:8087/v1 --api-key-name OPENAI_API_KEY --ak config=C:/IA-Local/evals/${REGLAGES:-reglages-conteneur.json} --ak version=0.32.0 -n 1 -k 1 -y -q -o $J"
case $1 in
projets) for q in ${3:-minisql minipython minimake}; do
    $H -p projets/harbor/$q --job-name $2-$q
    d=$(ls -d $J/$2-$q/*/artifacts/app 2>/dev/null | head -1); echo "== $2 $q ($d)"
    grep -rqI 'REDACTED' "$d" && echo "ATTENTION : texte masque par Harbor"
    python projets/corriges$([[ $q = minimake* ]] && echo _make).py $q "$d" | tee $J/$2-$q-note.txt | grep -aE '^mini'
    echo "$2 $q $(grep -aoE '[0-9]+/[0-9]+' $J/$2-$q-note.txt | head -1)" >> projets/resultats.txt; done;;
tb21) $H -p tb21/depot/tasks $(sed 's#^#-i *#' tb21/taches.txt | tr -d "\r" | tr "\n" " ") --agent-timeout-multiplier 2.5 --job-name $2;;
esac
