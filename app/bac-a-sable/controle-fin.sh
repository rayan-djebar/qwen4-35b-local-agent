#!/bin/bash
# Hook « Stop » de Qwen Code. La session continue tant que controle.sh echoue, puis tant qu'un relecteur neuf n'est pas passe apres la derniere modification (4 relectures au plus).
# Rien a faire hors d'un gros projet (pas de NOTES.md).
[[ -f NOTES.md || -f controle.sh ]] || exit 0
[[ -f controle.sh ]] || { echo "controle.sh is missing: write it as step 2 of the project method describes, then make it pass." >&2; exit 2; }
entree=$(cat)
sortie=$(timeout 540 bash controle.sh 2>&1 </dev/null); code=$?
[[ $code -eq 0 ]] || { { echo "You are not done: controle.sh ended with code $code (124 = longer than 9 minutes). Fix the program, not the check. End of its output:"; tail -c 6000 <<<"$sortie"; } >&2; exit 2; }
journal=$(grep -oE '"transcript_path": *"[^"]+"' <<<"$entree" | cut -d'"' -f4); [[ -r $journal ]] || exit 0
derniere(){ grep -nE "$1" "$journal" | grep -v 'NOTES\.md' | tail -1 | cut -d: -f1; }
revue=$(derniere '"subagent_type": *"relecteur"'); modif=$(derniere '"name": *"(edit|write_file)"')
[[ $(grep -cE '"subagent_type": *"relecteur"' "$journal") -ge 4 || ${revue:-0} -gt ${modif:-0} ]] && exit 0
echo "controle.sh passes, but it only sees what you thought of. Call the \`relecteur\` agent in the foreground (step 5 of the project method) with only the folder and the place of the request, then add a case for each problem it proves and fix the cause. You are done when a new \`relecteur\` proves no problem." >&2
exit 2
