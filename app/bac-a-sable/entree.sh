#!/bin/bash
# Demarre en root, ferme le reseau local, puis abandonne tous les droits. Restent ouverts : internet, le DNS et le modele (port 8087 du PC).
set -euo pipefail
pc=$(getent ahostsv4 host.docker.internal | awk 'NR==1{print $1}')
iptables -A OUTPUT -o lo -j ACCEPT
iptables -A OUTPUT -d "$pc" -p tcp --dport 8087 -j ACCEPT
iptables -A OUTPUT -d "$pc" -j REJECT
for proto in udp tcp; do iptables -A OUTPUT -p $proto --dport 53 -j ACCEPT; done
for reseau in 10.0.0.0/8 172.16.0.0/12 192.168.0.0/16 169.254.0.0/16 100.64.0.0/10; do iptables -A OUTPUT -d $reseau -j REJECT; done
ip6tables -A OUTPUT ! -o lo -j REJECT 2>/dev/null || true
[[ $# -gt 0 ]] || set -- qwen
exec setpriv --reuid=1000 --regid=1000 --clear-groups --inh-caps=-all --bounding-set=-all --no-new-privs env HOME=/home/agent "$@"
