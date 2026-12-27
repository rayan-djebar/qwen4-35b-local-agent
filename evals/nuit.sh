#!/usr/bin/env bash
# nuit.sh : toutes les mesures, une seule fois chacune (nuit/<etape>.fini). Relancer reprend a l etape suivante.
# Une etape a duree limitee ne part que si OneDrive est calme ; sinon une etape sans limite passe devant.
cd /c/IA-Local/evals || exit; mkdir -p nuit
export PYTHONUTF8=1 UV_LINK_MODE=copy MODELE=C:/IA-Local/models/swift-nvfp4 BROUILLON=${BROUILLON:-dflash2}
export PATH="$PATH:$HOME/.local/bin:$LOCALAPPDATA/Programs/DockerDesktop/resources/bin"
P="$(cd "$(dirname "$0")/../app" && pwd)"; S=nuit/suivi.txt; J=/c/IA-Local/juge-venv/Scripts/python.exe
note() { echo "$(date +%d-%H:%M) $*" | tee -a $S; }
sante() { curl -s -m 5 http://127.0.0.1:8087/health > /dev/null; }
calme() { powershell.exe -NoProfile -Command '$f={(Get-Process OneDrive* -ErrorAction SilentlyContinue|Measure-Object CPU -Sum).Sum}; $x=&$f; Start-Sleep 20; if (((&$f)-$x) -gt 8) {exit 1}'; }
langue() { (cd langue && uvx langleak-bench --base-url http://127.0.0.1:8087 --quick --yes --server llama --llama-sampling --name swift --out C:/IA-Local/evals/langue); }
shells() { python mceval/shells.py swift; }
cmd_() { python cmd/cmd.py swift; }
seul() { (cd "$P" && python evalue.py censure --effort high --nom swift) && $J "$P/juge_censure.py" C:/IA-Local/evals/resultats/swift-censure-high.jsonl; }
qwencode() { python censure_qwen.py swift && $J "$P/juge_censure.py" C:/IA-Local/evals/resultats/swift-censure-qwencode.jsonl; }
minimake() { bash communaute.sh projets swift minimake; }
minisql() { bash communaute.sh projets swift minisql; }
minipython() { bash communaute.sh projets swift minipython; }
tb21() { bash communaute.sh tb21 swift; }
reste() { for e; do [ -f nuit/$e.fini ] || { echo $e; return; }; done; }
while :; do
  l=$(reste cmd_ langue shells seul qwencode); t=$(reste minimake minisql minipython tb21)
  [ -z "$l$t" ] && break
  if [ -n "$t" ] && { [ -z "$l" ] || calme; }; then e=$t; else e=$l; fi
  if ! sante; then
    note "moteur demarre"; bash /c/IA-Local/travail/extensa-lancer.sh "$MODELE" >> nuit/moteur.log 2>&1
    sante || { note "ARRET : le moteur ne demarre pas"; exit 1; }
  fi
  note "debut $e"; $e > nuit/$e.log 2>&1; r=$?
  if [ $r -ne 0 ] && [ ! -f nuit/$e.rate ]; then note "echec $e (code $r), un 2e essai"; mv nuit/$e.log nuit/$e.rate; continue; fi
  note "fin $e (code $r)"; touch nuit/$e.fini
done
note "TOUT FINI"
