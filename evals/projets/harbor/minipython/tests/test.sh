#!/bin/bash
# la vraie note vient de corriges.py, hors du conteneur : l'agent ne peut pas la voir
mkdir -p /logs/verifier; ls /app/*/__init__.py >/dev/null 2>&1 && echo 1 > /logs/verifier/reward.txt || echo 0 > /logs/verifier/reward.txt
