# essai-fin.sh : verifie controle-fin.sh sur de faux dossiers (code attendu, puis code obtenu)
H=$(cd "$(dirname "$0")"; pwd)/controle-fin.sh; T=$(mktemp -d); cd $T; ko=0
v(){ bash $H <<<"{\"session_id\":\"x\",\"transcript_path\":\"$T/j.jsonl\"}" >/dev/null 2>s; c=$?; [[ $c == $1 ]] && echo "ok   $2" || { echo "RATE $2 : attendu $1, obtenu $c"; ko=1; }; }
A='{"type":"assistant","message":{"parts":[{"functionCall":{"id":"1","name":"agent","args":{"subagent_type":"relecteur","prompt":"/app"}}}]}}'
M='{"type":"assistant","message":{"parts":[{"functionCall":{"id":"2","name":"edit","args":{"file_path":"/app/x.py"}}}]}}'
N='{"type":"assistant","message":{"parts":[{"functionCall":{"id":"3","name":"edit","args":{"file_path":"/app/NOTES.md"}}}]}}'
echo "$M" > j.jsonl; v 0 "hors projet"; touch NOTES.md; v 2 "controle.sh absent"; echo 'exit 1' > controle.sh; v 2 "controle en echec"; echo 'exit 0' > controle.sh
v 2 "jamais relu"; echo "$A" >> j.jsonl; v 0 "relu apres la modification"; echo "$N" >> j.jsonl; v 0 "NOTES.md modifie ensuite"; echo "$M" >> j.jsonl; v 2 "programme modifie ensuite"
for i in 2 3 4; do echo "$A" >> j.jsonl; done; echo "$M" >> j.jsonl; v 0 "4 relectures : on arrete"; rm j.jsonl; v 0 "journal illisible"
A2='{"message":{"parts":[{"functionCall":{"name":"tool_call","args":{"name":"agent","arguments":{"subagent_type":"relecteur"}}}}]}}'; M2='{"message":{"parts":[{"functionCall":{"name":"tool_call","args":{"name":"edit","arguments":{"file_path":"x"}}}}]}}'
echo "$M2" > j.jsonl; v 2 "modifie par tool_call"; echo "$A2" >> j.jsonl; v 0 "relu par tool_call"
cd /; rm -rf $T; exit $ko
