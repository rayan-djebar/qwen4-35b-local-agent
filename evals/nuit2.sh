#!/usr/bin/env bash
# nuit2.sh : apres nuit.sh, les trois gros projets avec les reglages publies (effort xhigh de l auteur de Swift, reponses longues de Qwen).
cd /c/IA-Local/evals || exit; S=nuit/suivi.txt; note() { echo "$(date +%d-%H:%M) $*" | tee -a $S; }
until grep -q "TOUT FINI" $S; do sleep 60; done
for q in minimake minipython minisql; do
  [ -f nuit/xhigh-$q.fini ] && continue
  curl -s -m 5 http://127.0.0.1:8087/health > /dev/null || BROUILLON=dflash2 bash /c/IA-Local/travail/extensa-lancer.sh C:/IA-Local/models/swift-nvfp4 >> nuit/moteur.log 2>&1
  note "debut xhigh $q"; REGLAGES=reglages-xhigh.json bash communaute.sh projets swift-xhigh $q > nuit/xhigh-$q.log 2>&1; note "fin xhigh $q (code $?)"; touch nuit/xhigh-$q.fini
done
note "SERIE 2 FINIE"
