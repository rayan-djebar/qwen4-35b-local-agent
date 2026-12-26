"""Chat et mesure de vitesse pour tout serveur local compatible OpenAI (Extensa, atomic-engine, llama.cpp).

  python chat.py                 discuter  (Ctrl+C pour quitter)
  python chat.py --bench         mesurer les tokens/s sur 4 questions fixes
  python chat.py --test          auto-controle, sans serveur
  --url http://127.0.0.1:8087    (8087 = Extensa, 8080 = llama.cpp / atomic-engine)
"""
import argparse, json, sys, time, urllib.request

QUESTIONS = {
    "code": "Ecris en Python une file de priorite avec heapq, avec des tests.",
    "explication": "Explique la memoire virtuelle a un etudiant de licence, avec un exemple.",
    "raisonnement": "Un train parcourt 180 km en 1 h 30. Quelle distance en 4 h a la meme vitesse ? Justifie.",
    "redaction": "Redige l'introduction d'un rapport de projet sur l'execution locale de grands modeles.",
}


def morceaux(lignes):
    """Lit un flux SSE et rend (texte, est_reflexion, usage)."""
    for ligne in lignes:
        ligne = ligne.decode("utf-8", "replace").strip()
        if not ligne.startswith("data:") or ligne.endswith("[DONE]"):
            continue
        d = json.loads(ligne[5:])
        if "error" in d:
            raise RuntimeError(d["error"])
        delta = (d.get("choices") or [{}])[0].get("delta") or {}
        pensee = delta.get("reasoning_content") or delta.get("reasoning")
        yield pensee or delta.get("content") or "", bool(pensee), d.get("usage")


def demander(url, messages, max_tokens, afficher, temperature=1.0):
    corps = {"messages": messages, "max_tokens": max_tokens, "stream": True, "top_p": 0.95, "top_k": 20,
             "temperature": temperature, "stream_options": {"include_usage": True}}
    req = urllib.request.Request(url + "/v1/chat/completions", json.dumps(corps).encode(),
                                 {"Content-Type": "application/json"})
    debut = time.perf_counter()
    premier = dernier = None
    n, usage, reponse = 0, None, []
    with urllib.request.urlopen(req, timeout=900) as flux:
        for texte, pensee, u in morceaux(flux):
            usage = u or usage
            if not texte:
                continue
            dernier = time.perf_counter()
            premier = premier or dernier
            n += 1
            if not pensee:
                reponse.append(texte)
            if afficher:
                print(f"\033[90m{texte}\033[0m" if pensee else texte, end="", flush=True)
    # le decodage speculatif envoie plusieurs tokens par morceau : on prefere le compte du serveur
    tokens = (usage or {}).get("completion_tokens") or n
    duree = (dernier - premier) if premier and dernier > premier else 0
    return "".join(reponse), {"tokens": tokens,
                              "attente_s": (premier or time.perf_counter()) - debut,
                              "tok_s": (tokens - 1) / duree if duree else 0.0}


def auto_controle():
    flux = [b'data: {"choices":[{"delta":{"reasoning_content":"a"}}]}\n', b": ping\n",
            b'data: {"choices":[{"delta":{"content":"b"}}]}\n',
            b'data: {"choices":[],"usage":{"completion_tokens":7}}\n', b"data: [DONE]\n"]
    assert list(morceaux(flux)) == [("a", True, None), ("b", False, None), ("", False, {"completion_tokens": 7})]
    print("auto-controle OK")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--url", default="http://127.0.0.1:8087")
    ap.add_argument("--max-tokens", type=int, default=16000)
    ap.add_argument("--bench", action="store_true")
    ap.add_argument("--test", action="store_true")
    a = ap.parse_args()
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    if not a.test:
        try:
            urllib.request.urlopen(a.url + "/health", timeout=5).close()
        except OSError:
            sys.exit("Le modele n'est pas demarre : lance d'abord lancer.bat et attends la ligne 'listening'.")
    if a.test:
        auto_controle()
    elif a.bench:
        demander(a.url, [{"role": "user", "content": "Bonjour"}], 32, False)  # chauffe le cache
        vitesses = []
        for nom, q in QUESTIONS.items():
            _, s = demander(a.url, [{"role": "user", "content": q}], 512, False, 0.0)
            vitesses.append(s["tok_s"])
            print(f"{nom:14} {s['tok_s']:7.1f} tok/s  {s['tokens']:4} tokens  1er token {s['attente_s']:.2f} s")
        print(f"{'MOYENNE':14} {sum(vitesses) / len(vitesses):7.1f} tok/s")
    else:
        historique = []
        while True:
            try:
                q = input("\n> ").strip()
            except (KeyboardInterrupt, EOFError):
                break
            if not q:
                continue
            historique.append({"role": "user", "content": q})
            texte, s = demander(a.url, historique, a.max_tokens, True)
            historique.append({"role": "assistant", "content": texte})
            print(f"\n\033[90m[{s['tok_s']:.0f} tok/s, {s['tokens']} tokens]\033[0m")
