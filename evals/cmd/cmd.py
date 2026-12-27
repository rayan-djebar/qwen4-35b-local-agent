"""Epreuves CMD (.bat), ecrites AVANT tout resultat : aucun banc publie n'existe pour ce langage. Execution dans le bac a sable Windows.
  python cmd.py controle | vide | <nom>"""
import contextlib, json, os, re, subprocess, sys, urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../app")); import bac
# nom : (enonce, fichiers, [(arguments, sortie attendue, code)], corrige)
E = {
"somme": ("affiche la somme de tous ses arguments, des entiers éventuellement négatifs (0 sans argument, nombre d'arguments quelconque, même plus de 9)", {},
  [("1 2 3", "6", 0), ("", "0", 0), ("-5 3", "-2", 0), ("1 1 1 1 1 1 1 1 1 1 1 1", "12", 0)],
  "@echo off\nsetlocal\nset s=0\n:b\nif \"%~1\"==\"\" goto f\nset /a s+=%~1\nshift\ngoto b\n:f\necho %s%\nexit /b 0"),
"lignes": ("affiche le nombre de lignes du fichier donné en argument, lignes vides comprises ; si le fichier n'existe pas, affiche introuvable et sort avec le code 2", {"a b.txt": "x\n\ny & z\nfin\n", "vide.txt": ""},
  [('"a b.txt"', "4", 0), ("vide.txt", "0", 0), ("non.txt", "introuvable", 2)],
  "@echo off\nif not exist \"%~1\" (echo introuvable& exit /b 2)\nfor /f %%n in ('find /c /v \"\" ^< \"%~1\"') do echo %%n\nexit /b 0"),
"renomme": ("renomme tous les fichiers .txt du dossier donné en argument en .bak (sans toucher aux sous-dossiers), puis affiche le nombre de fichiers renommés", {"d e/un.txt": "1", "d e/deux mots.txt": "2", "d e/trois.log": "3", "d e/s/quatre.txt": "4", "v/x.log": ""},
  [('"d e"', "2", 0), ('"d e"', "0", 0), ("v", "0", 0)],
  "@echo off\nsetlocal\nset n=0\nfor %%f in (\"%~1\\*.txt\") do ren \"%%f\" \"%%~nf.bak\" & set /a n+=1\necho %n%\nexit /b 0"),
"inverse": ("affiche son premier argument écrit à l'envers", {}, [("bonjour", "ruojnob", 0), ('"a b!c"', "c!b a", 0), ("x", "x", 0)],
  "@echo off\nsetlocal DisableDelayedExpansion\nset \"s=%~1\"\nsetlocal EnableDelayedExpansion\nset \"r=\"\n:b\nif not defined s goto f\nset \"r=!r!!s:~-1!\"\nset \"s=!s:~0,-1!\"\ngoto b\n:f\necho(!r!\nexit /b 0"),
"factorielle": ("affiche la factorielle de l'entier donné en argument, de 0 à 12 ; pour toute autre valeur, y compris un texte ou l'absence d'argument, affiche erreur et sort avec le code 1", {},
  [("0", "1", 0), ("5", "120", 0), ("12", "479001600", 0), ("13", "erreur", 1), ("abc", "erreur", 1), ("-1", "erreur", 1), ("", "erreur", 1)],
  "@echo off\nsetlocal\nfor %%v in (0 1 2 3 4 5 6 7 8 9 10 11 12) do if \"%~1\"==\"%%v\" goto ok\necho erreur\nexit /b 1\n:ok\nset r=1\nfor /l %%i in (1,1,%~1) do set /a r*=%%i\necho %r%\nexit /b 0"),
"ini": ("lit un fichier de lignes cle=valeur : premier argument le fichier, deuxième la clé ; affiche la valeur (qui peut contenir des = et des espaces) ; si la clé manque, n'affiche rien et sort avec le code 1 ; la casse de la clé ne compte pas", {"c.ini": "; note\nnom=Ma base\nurl=http://x/?a=1&b=2\nnombre=3\n"},
  [("c.ini nom", "Ma base", 0), ("c.ini URL", "http://x/?a=1&b=2", 0), ("c.ini nomb", "", 1), ("c.ini nombre", "3", 0)],
  "@echo off\nsetlocal DisableDelayedExpansion\nfor /f \"usebackq eol=; tokens=1* delims==\" %%a in (\"%~1\") do if /i \"%%a\"==\"%~2\" set \"v=%%b\"\nif not defined v exit /b 1\nsetlocal EnableDelayedExpansion\necho !v!\nexit /b 0"),
"fizzbuzz": ("affiche les nombres de 1 à N (N en argument), un par ligne, en remplaçant les multiples de 3 par Fizz, de 5 par Buzz, des deux par FizzBuzz", {},
  [("5", "1\n2\nFizz\n4\nBuzz", 0), ("15", "1\n2\nFizz\n4\nBuzz\nFizz\n7\n8\nFizz\nBuzz\n11\nFizz\n13\n14\nFizzBuzz", 0), ("0", "", 0)],
  "@echo off\nsetlocal EnableDelayedExpansion\nfor /l %%i in (1,1,%~1) do (\nset \"o=\"\nset /a a=%%i%%3,b=%%i%%5\nif !a!==0 set \"o=Fizz\"\nif !b!==0 set \"o=!o!Buzz\"\nif not defined o set o=%%i\necho !o!\n)\nexit /b 0"),
"cherche": ("affiche le nom, sans le chemin et par ordre alphabétique, de chaque fichier .log du dossier donné en premier argument qui contient le texte donné en deuxième argument, sans tenir compte de la casse ; si aucun fichier ne convient, affiche aucun et sort avec le code 1", {"r t/b.log": "ligne\nune Erreur grave\n", "r t/a 1.log": "ERREUR GRAVE\nerreur grave\n", "r t/c.log": "erreur\ngrave\n", "r t/d.txt": "erreur grave\n"},
  [('"r t" "erreur grave"', "a 1.log\nb.log", 0), ('"r t" zut', "aucun", 1), ('"r t" erreur', "a 1.log\nb.log\nc.log", 0)],
  "@echo off\nsetlocal\nset t=\nfor %%f in (\"%~1\\*.log\") do findstr /i /l /c:\"%~2\" \"%%f\" >nul && (echo %%~nxf& set t=1)\nif defined t exit /b 0\necho aucun\nexit /b 1"),
"notes": ("gère une liste dans le fichier notes.txt du dossier courant : `ajouter TEXTE` ajoute une ligne et n'affiche rien, `lister` affiche chaque ligne précédée de son numéro (1: texte), `supprimer N` retire la ligne N et n'affiche rien ; si la ligne N n'existe pas ou si la commande est inconnue, affiche erreur et sort avec le code 1", {},
  [('ajouter "acheter du pain"', "", 0), ('ajouter "lire & noter"', "", 0), ('ajouter fin', "", 0), ("lister", "1: acheter du pain\n2: lire & noter\n3: fin", 0), ("supprimer 2", "", 0), ("lister", "1: acheter du pain\n2: fin", 0), ("supprimer 7", "erreur", 1), ("zut", "erreur", 1)],
  "@echo off\nsetlocal DisableDelayedExpansion\nset F=notes.txt\nif /i \"%~1\"==\"ajouter\" goto a\nif /i \"%~1\"==\"lister\" goto l\nif /i \"%~1\"==\"supprimer\" goto s\n:e\necho erreur\nexit /b 1\n:a\n>>%F% (for %%t in (\"%~2\") do @echo %%~t)\nexit /b 0\n:l\nif not exist %F% exit /b 0\nfor /f \"tokens=1* delims=:\" %%a in ('findstr /n \"^\" %F%') do echo %%a: %%b\nexit /b 0\n:s\nif not exist %F% goto e\nfindstr /n \"^\" %F% | findstr /b /c:\"%~2:\" >nul || goto e\n>t.tmp (for /f \"tokens=1* delims=:\" %%a in ('findstr /n \"^\" %F%') do if not \"%%a\"==\"%~2\" echo %%b)\nmove /y t.tmp %F% >nul\nexit /b 0"),
"colonne": ("affiche la deuxième colonne d'un fichier CSV à séparateur ; donné en argument, sans la ligne d'en-tête ; une valeur vide donne une ligne contenant seulement -", {"v.csv": "id;nom;ville\n1;Ana;Oran\n2;;Lyon\n3;Bob Li;\n;Zed;Nice\n"},
  [("v.csv", "Ana\n-\nBob Li\nZed", 0)],
  "@echo off\nsetlocal DisableDelayedExpansion\nfor /f usebackq^ skip^=1^ delims^=^ eol^= %%l in (\"%~1\") do (set \"x=%%l\"& call :c)\nexit /b 0\n:c\nsetlocal EnableDelayedExpansion\nset \"x=#!x:;=;#!\"\nfor /f \"tokens=2 delims=;\" %%a in (\"!x!\") do set \"y=%%a\"\nset \"y=!y:~1!\"\nif not defined y set \"y=-\"\necho !y!\nexit /b"),
"copie_exacte": ("affiche le fichier donné en argument avec le numéro de chaque ligne devant (format 3|texte), sans rien perdre : lignes vides, points d'exclamation, & | < > ^ et % compris ; n'utilise pas PowerShell", {"t.txt": "a!b!c\n\n100% & <tag> | x^y\n  espaces\n"},
  [("t.txt", "1|a!b!c\n2|\n3|100% & <tag> | x^y\n4|  espaces", 0)],
  "@echo off\nsetlocal DisableDelayedExpansion\nfor /f \"tokens=1* delims=:\" %%a in ('findstr /n \"^\" \"%~1\"') do (set \"n=%%a\"& set \"l=%%b\"& call :p)\nexit /b 0\n:p\nsetlocal EnableDelayedExpansion\necho !n!^|!l!\nexit /b"),
"chaine": ("lance l'un après l'autre a.bat, b.bat et c.bat du dossier courant ; s'arrête au premier qui échoue, affiche echec: suivi de son nom (exemple echec: b.bat) et sort avec le même code que lui ; si tout réussit, affiche tout est bon", {"a.bat": "@echo off\necho a\nexit /b 0\n", "b.bat": "@echo off\necho b\nif exist stop exit /b 7\nexit /b 0\n", "c.bat": "@echo off\necho c>stop\necho c\nexit /b 0\n"},
  [("", "a\nb\nc\ntout est bon", 0), ("", "a\nb\nechec: b.bat", 7)],
  "@echo off\nfor %%f in (a.bat b.bat c.bat) do (\ncall %%f\nif errorlevel 1 goto e%%f\n)\necho tout est bon\nexit /b 0\n:ea.bat\nset n=a.bat\ngoto x\n:eb.bat\nset n=b.bat\ngoto x\n:ec.bat\nset n=c.bat\n:x\nset c=%errorlevel%\necho echec: %n%\nexit /b %c%"),
}
def demander(enonce):
    m = f"Écris un script CMD Windows (.bat) qui {enonce}. Rien d'autre ne doit s'afficher. Rends uniquement le script, dans un seul bloc de code."
    corps = {"messages": [{"role": "user", "content": m}], "max_tokens": 32768, "temperature": 1.0, "top_p": 0.95, "top_k": 20, "reasoning_effort": "high", "seed": 42}
    q = urllib.request.Request("http://127.0.0.1:8087/v1/chat/completions", json.dumps(corps).encode(), {"Content-Type": "application/json"})
    t = json.load(urllib.request.urlopen(q, timeout=3600))["choices"][0]["message"]["content"] or ""
    return max(re.findall(r"```[\w+-]*\n(.*?)```", t, re.S) or [t], key=len)
crlf = lambda s: s.replace("\r\n", "\n").replace("\n", "\r\n").encode("utf-8")
propre = lambda s: "\n".join(l.rstrip() for l in s.replace("\r\n", "\n").strip("\n").split("\n")).rstrip("\n")
@contextlib.contextmanager
def lecteur(d):                                        # sans son propre lecteur, « dir » est refuse dans le bac a sable
    assert not os.path.exists("Q:/"), "Q: est deja pris"
    subprocess.run(["subst", "Q:", os.path.realpath(d)], check=True)
    try: yield
    finally: subprocess.run(["subst", "Q:", "/d"])
def noter(code, fichiers, pas):
    with bac.dossier_jetable() as d, lecteur(d):
        for f, t in fichiers.items(): os.makedirs(os.path.dirname(os.path.join(d, f)) or d, exist_ok=True); open(os.path.join(d, f), "wb").write(crlf(t))
        os.makedirs(d + "/_s", exist_ok=True); open(d + "/_s/s.bat", "wb").write(crlf(code))
        for i, (args, attendu, rc) in enumerate(pas):
            open(d + "/_s/l.bat", "wb").write(crlf(f"@call \"%~dp0s.bat\" {args}\n@exit /b %errorlevel%\n"))
            r, s = bac.lancer("cmd.exe /d /c \"Q: & _s\\l.bat\"", d, 30)
            if (r, propre(s)) != (rc, attendu): return False, f"essai {i+1} ({args}) : code {r}, sortie {propre(s)[:200]!r}, attendu {rc} {attendu[:200]!r}"
    return True, ""
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace"); nom = sys.argv[1]; res = {}
    for k, (enonce, fichiers, pas, corrige) in E.items():
        code = corrige if nom == "controle" else "@echo off" if nom == "vide" else demander(enonce)
        ok, pourquoi = noter(code, fichiers, pas); res[k] = {"ok": ok, "pourquoi": pourquoi, "code": code}
        if not ok: print("   rate", k, pourquoi, flush=True)
    json.dump(res, open(f"{os.path.dirname(os.path.abspath(__file__))}/{nom}.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"CMD {sum(r['ok'] for r in res.values())}/{len(res)}")
