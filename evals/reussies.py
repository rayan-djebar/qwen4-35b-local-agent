"""reussies.py <essai harbor>   nombre de taches Terminal-Bench reussies"""
import glob, json, sys
print(sum(((json.load(open(f, encoding="utf-8")).get("verifier_result") or {}).get("rewards") or {}).get("reward", 0) == 1 for f in glob.glob(f"C:/IA-Local/travail/harbor/{sys.argv[1]}/**/result.json", recursive=True)))
