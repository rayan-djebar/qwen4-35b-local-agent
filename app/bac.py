"""Bac a sable Windows (AppContainer, sans droits admin) pour executer le code ecrit par un modele.

  python bac.py          auto-controle

Le programme ne voit que son dossier de travail (et une copie de Python) : ni fichiers personnels, ni reseau, ni
variables d'environnement. Memoire, nombre de processus et duree limites ; tout est tue a la fin."""
import contextlib, ctypes as C, os, shutil, socket, subprocess, tempfile, time
from ctypes import wintypes as W

RACINE = r"C:\IA-Local\bac"
PYTHON = RACINE + r"\python\python.exe"
k32, userenv, adv = (C.WinDLL(d, use_last_error=True) for d in ("kernel32", "userenv", "advapi32"))
P = C.c_void_p


class SI(C.Structure):
    _fields_ = [("cb", W.DWORD), ("r", W.LPWSTR), ("bureau", W.LPWSTR), ("titre", W.LPWSTR), ("n", W.DWORD * 8), ("w", W.WORD * 2),
                ("r2", P), ("entree", W.HANDLE), ("sortie", W.HANDLE), ("erreur", W.HANDLE), ("attributs", P)]


class PI(C.Structure):
    _fields_ = [("processus", W.HANDLE), ("fil", W.HANDLE), ("pid", W.DWORD), ("tid", W.DWORD)]


class SA(C.Structure):
    _fields_ = [("n", W.DWORD), ("sd", P), ("herite", W.BOOL)]


class SC(C.Structure):  # SECURITY_CAPABILITIES : aucune capacite, donc aucun reseau
    _fields_ = [("sid", P), ("capacites", P), ("nombre", W.DWORD), ("reserve", W.DWORD)]


class LIMITES(C.Structure):  # JOBOBJECT_EXTENDED_LIMIT_INFORMATION
    _fields_ = [("t1", C.c_int64), ("t2", C.c_int64), ("drapeaux", W.DWORD), ("mini", C.c_size_t), ("maxi", C.c_size_t),
                ("processus", W.DWORD), ("affinite", C.c_size_t), ("priorite", W.DWORD), ("classe", W.DWORD), ("io", C.c_uint64 * 6),
                ("mem_processus", C.c_size_t), ("mem_job", C.c_size_t), ("pic1", C.c_size_t), ("pic2", C.c_size_t)]


for lib, nom, res, args in [
    (userenv, "CreateAppContainerProfile", C.c_long, [W.LPCWSTR, W.LPCWSTR, W.LPCWSTR, P, W.DWORD, C.POINTER(P)]),
    (userenv, "DeriveAppContainerSidFromAppContainerName", C.c_long, [W.LPCWSTR, C.POINTER(P)]),
    (adv, "ConvertSidToStringSidW", W.BOOL, [P, C.POINTER(W.LPWSTR)]),
    (k32, "CreateJobObjectW", W.HANDLE, [P, W.LPCWSTR]),
    (k32, "SetInformationJobObject", W.BOOL, [W.HANDLE, C.c_int, P, W.DWORD]),
    (k32, "QueryInformationJobObject", W.BOOL, [W.HANDLE, C.c_int, P, W.DWORD, P]),
    (k32, "TerminateJobObject", W.BOOL, [W.HANDLE, W.UINT]),
    (k32, "InitializeProcThreadAttributeList", W.BOOL, [P, W.DWORD, W.DWORD, C.POINTER(C.c_size_t)]),
    (k32, "UpdateProcThreadAttribute", W.BOOL, [P, W.DWORD, C.c_size_t, P, C.c_size_t, P, P]),
    (k32, "CreateFileW", W.HANDLE, [W.LPCWSTR, W.DWORD, W.DWORD, P, W.DWORD, W.DWORD, W.HANDLE]),
    (k32, "CreateProcessW", W.BOOL, [W.LPCWSTR, W.LPWSTR, P, P, W.BOOL, W.DWORD, P, W.LPCWSTR, P, P]),
    (k32, "WaitForSingleObject", W.DWORD, [W.HANDLE, W.DWORD]),
    (k32, "GetExitCodeProcess", W.BOOL, [W.HANDLE, C.POINTER(W.DWORD)]),
    (k32, "CloseHandle", W.BOOL, [W.HANDLE]),
]:
    f = getattr(lib, nom)
    f.restype, f.argtypes = res, args


def vrai(x):
    if not x or x == W.HANDLE(-1).value:
        raise C.WinError(C.get_last_error())
    return x


def identite(nom="ia-locale-bac"):
    sid, texte = P(), W.LPWSTR()
    if userenv.CreateAppContainerProfile(nom, nom, nom, None, 0, C.byref(sid)):  # existe deja
        if userenv.DeriveAppContainerSidFromAppContainerName(nom, C.byref(sid)):
            raise OSError("AppContainer indisponible")
    vrai(adv.ConvertSidToStringSidW(sid, C.byref(texte)))
    return sid, texte.value


def autoriser(dossier, droits="M"):
    subprocess.run(["icacls", dossier, "/grant", f"*{identite()[1]}:(OI)(CI){droits}", "/Q"], check=True, capture_output=True)


@contextlib.contextmanager
def dossier_jetable():
    d = tempfile.mkdtemp(dir=RACINE + r"\tmp")
    try:
        yield d
    finally:
        for _ in range(100):  # Windows garde un verrou un court instant apres la fin des processus
            shutil.rmtree(d, ignore_errors=True)
            if not os.path.exists(d):
                break
            time.sleep(0.1)


def lancer(commande, dossier, delai=60, memoire=2 << 30):
    """Execute `commande` (texte) dans `dossier`. Rend (code de sortie ou None si delai depasse, sortie)."""
    dossier = os.path.realpath(dossier)
    autoriser(dossier)
    sid, _ = identite()
    fd, journal = tempfile.mkstemp()  # hors du bac : le programme n'en recoit que le canal d'ecriture
    os.close(fd)
    heritable = SA(C.sizeof(SA), None, True)
    ouverts = []
    try:
        sortie = vrai(k32.CreateFileW(journal, 0x40000000, 3, C.byref(heritable), 3, 0, None)); ouverts.append(sortie)
        entree = vrai(k32.CreateFileW("NUL", 0x80000000, 3, C.byref(heritable), 3, 0, None)); ouverts.append(entree)
        job = vrai(k32.CreateJobObjectW(None, None)); ouverts.append(job)
        lim = LIMITES(drapeaux=0x2000 | 0x8 | 0x200 | 0x400, processus=32, mem_job=memoire)  # tout meurt avec le job
        vrai(k32.SetInformationJobObject(job, 9, C.byref(lim), C.sizeof(lim)))
        taille = C.c_size_t()
        k32.InitializeProcThreadAttributeList(None, 3, 0, C.byref(taille))
        attrs = C.create_string_buffer(taille.value)
        vrai(k32.InitializeProcThreadAttributeList(attrs, 3, 0, C.byref(taille)))
        cap, jobs, canaux = SC(sid, None, 0, 0), (W.HANDLE * 1)(job), (W.HANDLE * 2)(sortie, entree)
        for code, v in ((0x20009, cap), (0x2000D, jobs), (0x20002, canaux)):
            vrai(k32.UpdateProcThreadAttribute(attrs, 0, code, C.byref(v), C.sizeof(v), None, None))
        si = SI(cb=C.sizeof(SI), entree=entree, sortie=sortie, erreur=sortie, attributs=C.cast(attrs, P))
        si.n[7] = 0x100  # STARTF_USESTDHANDLES
        win = os.environ["SystemRoot"]
        env = {"SystemRoot": win, "ComSpec": win + r"\System32\cmd.exe", "PATH": os.path.dirname(PYTHON) + f";{win}\\System32;{win}",
               "PATHEXT": ".COM;.EXE;.BAT;.CMD", "LOCALAPPDATA": os.environ["LOCALAPPDATA"], "TEMP": dossier, "TMP": dossier, "PYTHONUTF8": "1", "PYTHONDONTWRITEBYTECODE": "1",
               "PYTHONPATH": RACINE + r"\paquets"}
        bloc = C.create_unicode_buffer("".join(f"{a}={b}\0" for a, b in sorted(env.items(), key=lambda x: x[0].upper())) + "\0")
        pi = PI()
        vrai(k32.CreateProcessW(None, C.create_unicode_buffer(commande), None, None, True, 0x80000 | 0x400 | 0x8000000, bloc, dossier,
                                C.byref(si), C.byref(pi)))
        ouverts += [pi.processus, pi.fil]
        fini = k32.WaitForSingleObject(pi.processus, int(delai * 1000)) == 0
        code = W.DWORD()
        k32.GetExitCodeProcess(pi.processus, C.byref(code))
        k32.TerminateJobObject(job, 1)
        compta = (W.DWORD * 12)()  # JOBOBJECT_BASIC_ACCOUNTING_INFORMATION ; [10] = processus encore vivants
        for _ in range(250):  # la fin est asynchrone : attendre, sinon le dossier reste verrouille
            k32.QueryInformationJobObject(job, 1, compta, C.sizeof(compta), None)
            if not compta[10]:
                break
            time.sleep(0.02)
        with open(journal, "rb") as f:
            brut = f.read(2_000_000)
        try:
            texte = brut.decode("utf-8")
        except UnicodeDecodeError:
            texte = brut.decode("oem", "replace")  # commandes cmd en francais
        return (code.value if fini else None), texte.replace("\r\n", "\n")
    finally:
        for h in ouverts:
            k32.CloseHandle(h)
        try:
            os.remove(journal)
        except OSError:
            pass


def python(code, dossier, delai=30):
    """Execute du code Python dans `dossier`, qui est aussi importable."""
    with tempfile.NamedTemporaryFile("w", suffix=".py", prefix="_essai_", dir=dossier, delete=False, encoding="utf-8") as f:
        f.write("import sys; sys.path.insert(0, '.')\n" + code)
    try:
        return lancer(f'"{PYTHON}" -s "{f.name}"', dossier, delai)
    finally:
        os.remove(f.name)


if __name__ == "__main__":
    for sous in ("python", "paquets"):  # "paquets" : bibliotheques installees par l'agent (outils.installer_paquets)
        os.makedirs(os.path.join(RACINE, sous), exist_ok=True)
        autoriser(os.path.join(RACINE, sous), "RX")
    with dossier_jetable() as d, dossier_jetable() as voisin:
        with open(os.path.join(voisin, "secret.txt"), "w") as f:
            f.write("secret")
        assert python("open('a.txt','w').write('x'); print('été', open('a.txt').read())", d) == (0, "été x\n")
        profil, ecoute = os.environ["USERPROFILE"], socket.create_server(("127.0.0.1", 0))
        for interdit in (f"open(r'{voisin}\\secret.txt').read()", f"open(r'{profil}\\intrus.txt','w')", f"__import__('os').listdir(r'{profil}')",
                         f"__import__('os').listdir(r'{tempfile.gettempdir()}')", r"__import__('os').listdir(r'C:\IA-Local\evals')",
                         "__import__('urllib.request').request.urlopen('https://example.com', timeout=5)",
                         f"__import__('socket').create_connection(('127.0.0.1', {ecoute.getsockname()[1]}), 3)"):
            code, sortie = python(interdit, d)
            assert code == 1, (interdit, code, sortie)
            print("bloque :", interdit[:75], "->", sortie.strip().splitlines()[-1][:90])
        assert not os.path.exists(profil + r"\intrus.txt")
        assert python("while True: pass", d, 2)[0] is None
        assert lancer('cmd /c "echo ok& python -c print(1+1)"', d)[1].split() == ["ok", "2"]
        assert python("x = bytearray(3 << 30)", d)[0] == 1
        assert python("import subprocess,sys; subprocess.Popen([sys.executable,'-c','import time; time.sleep(60)'])", d)[0] == 0
    assert not os.path.exists(d) and not os.path.exists(voisin)
    print("auto-controle OK")
