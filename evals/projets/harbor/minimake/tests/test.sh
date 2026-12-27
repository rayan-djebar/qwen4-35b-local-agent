#!/bin/bash
# la vraie note vient de corriges_make.py, hors du conteneur : l agent ne peut pas la voir
mkdir -p /logs/verifier; [ -f /app/minimake ] && echo 1 > /logs/verifier/reward.txt || echo 0 > /logs/verifier/reward.txt
