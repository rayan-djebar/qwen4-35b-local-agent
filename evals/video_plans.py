"""Combien d'ecrans d'une video l'agent voit-il ? 24 cartes numerotees de durees tres inegales, trois videos fabriquees.
Compare 10 images regulieres (ancienne version), n images regulieres et les n images choisies par outils.moments."""
import os, random, subprocess, sys, tempfile
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "../app"))
import outils

POLICE = "C\\:/Windows/Fonts/arialbd.ttf"
for graine in (1, 2, 3):
    r = random.Random(graine)
    durees, t, filtres, bornes = [r.choice([0.6, 0.8, 1, 1.5, 2, 4, 9]) for _ in range(24)], 0, [], []
    total = sum(durees)
    for i, d in enumerate(durees):
        couleur = "0x%02x%02x%02x" % tuple(r.randrange(60, 220) for _ in range(3))
        filtres.append(f"drawbox=0:0:480:854:{couleur}:fill:enable='between(t,{t:.2f},{t + d:.2f})',drawtext=fontfile='{POLICE}':text='{i}':fontsize=200:"
                       f"fontcolor=white:x={r.randrange(20, 200)}:y={r.randrange(100, 500)}:enable='between(t,{t:.2f},{t + d - 0.04:.2f})'")
        bornes.append((t, t + d))
        t += d
    with tempfile.TemporaryDirectory() as dossier:
        f = os.path.join(dossier, "cartes.mp4")
        subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "lavfi", "-i", f"color=black:s=480x854:r=25:d={total}", "-vf", ",".join(filtres), "-pix_fmt", "yuv420p", f], check=True)
        n = next((n for limite, n in ((30, 16), (60, 24), (180, 32), (600, 40)) if total <= limite), 48)
        fps = min(5.0, max(0.5, 1500 / total))
        choisies = [c / fps for c in outils.moments(outils.ecarts(f, 0, total, fps), n)]
    vues = lambda instants: len({next((i for i, (a, b) in enumerate(bornes) if a <= x < b), None) for x in instants} - {None})
    print(f"{total:.0f} s : 10 regulieres {vues([total * (i + .5) / 10 for i in range(10)])}/24 | {n} regulieres {vues([total * (i + .5) / n for i in range(n)])}/24 | {n} choisies {vues(choisies)}/24")
