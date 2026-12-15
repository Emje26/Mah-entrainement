#!/usr/bin/env python3
"""Fabrique transe/data.js et transe/audio/pN.mp3 : dix minutes de souffle intense en trois vagues,
puis hypnose d'apprentissage sur le noyau de six oeuvres (chapitre perspective).
Usage : PYTHONPATH=/home/claude/build/py1 python3 gen.py <dossier transe> [mesure]"""
import json, os, random, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx

OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
R = random.Random(21)
# artiste, titre, date, technique, lieu, idée clé du cours, numéro d'image (le noyau de six)
W = [
 ("Duccio", "Maestà", "1288 à 1300", "tempera sur bois", "Berne, Kunstmuseum", "présenter et non représenter, fond d'or sacré", 1),
 ("Van Eyck", "Portrait dit des époux Arnolfini", "1434", "huile sur bois", "Londres, National Gallery", "perspective par tâtonnements, murs convergents", 4),
 ("Brunelleschi", "Coupole du Duomo", "1420 à 1436", "architecture", "Florence, cathédrale", "invente la perspective linéaire, point de vue unique", 5),
 ("Masaccio", "Sainte Trinité", "1427", "fresque", "Florence, Santa Maria Novella", "construction géométrique strictement monofocale", 6),
 ("Piero della Francesca", "La Flagellation du Christ", "vers 1455", "huile et tempera sur bois", "Urbino, Musée national des Marches", "lignes de fuite exemplaires, Nombre d'Or", 10),
 ("Mantegna", "Déploration du Christ mort", "vers 1490", "tempera sur bois", "Milan, pinacothèque de Brera", "points de vue originaux, raccourcis brutaux", 12),
]
PH = [("Duccio", "Doutchio"), ("Maestà", "Maèsta"), ("Kunstmuseum", "Kounstmouzéoum"), ("Van Eyck", "Vane Eïk"), ("Brunelleschi", "Brounelleski"),
      ("Duomo", "Douomo"), ("Masaccio", "Mazatchio"), ("Santa Maria Novella", "Sannta Maria Novèlla"), ("Piero della Francesca", "Piéro della Frantchéska"),
      ("Urbino", "Ourbino"), ("Mantegna", "Mantégna"), ("Brera", "Bréra"), ("National Gallery", "Nacheunal Galleri"), ("monofocale", "mono focale")]
def ph(x):
    for a, b in PH: x = x.replace(a, b)
    return x
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.28, noise_scale=.45, noise_scale_w=.7), num_threads=2)))
SR = tts.generate('a', sid=0, speed=1.0).sample_rate
CACHE = {}
def synth(s):
    if s not in CACHE: CACHE[s] = np.array(tts.generate(s, sid=0, speed=1.0).samples, dtype=np.float32)
    return CACHE[s]
EV, LINES, SEG, QUIZ, FOCUS, IMG, TRACKS, WAKE = [], [], [], [], [], [], [], []
class TL: t = 0.0
tl = TL()
def at(t, x, s=None):
    a = synth(ph(s or x)); d = len(a) / SR
    if EV and t < EV[-1][0] + len(EV[-1][1]) / SR - .01: print(f'CHEVAUCHEMENT à {t:.1f}s : {x[:40]}')
    EV.append((t, a)); LINES.append({"t": round(t, 2), "d": round(d, 2), "x": x}); return d
def say(x, s=None, gap=1.0, rep=0.0, show=None):
    a = synth(ph(s or x)); d = len(a) / SR; wait = gap + rep * d
    EV.append((tl.t, a)); LINES.append({"t": round(tl.t, 2), "d": round(d + max(0, wait - 1.2), 2), "x": show or x})
    t0 = tl.t; tl.t += d + wait; return t0, d
def seg(mode, **k): SEG.append(dict(t0=round(tl.t, 2), mode=mode, **k))
def img(n): IMG.append({"t0": round(tl.t, 2), "n": n})
def track(): TRACKS.append(round(tl.t, 2))
def ask(q, ans, i, think, final=0):
    t, d = say(q, gap=think); a, da = say(ans, gap=1.6)
    QUIZ.append({"t": round(t, 2), "a": round(a, 2), "e": round(a + da + 1.4, 2), "id": i, "f": final})
full = lambda w: ", ".join(w[:5])

# ---------- 1. le souffle : trois vagues ----------
track(); img(0)
SEG.append({"t0": 0, "mode": "souffle", "in": 4, "out": 6})
at(2, "Allonge-toi. Rien dans les mains, rien autour de toi.")
at(8, "Dix minutes de souffle. Trois vagues, trois souffles différents, de plus en plus profonds. Suis la boule, et le son.")
at(20, "À la fin de chaque vague, tu vides tes poumons, et tu restes sans air. C'est là que tu descends.")
at(29, "Si c'est trop fort : respire par le nez, et reste allongé.")
tl.t = 40
# trois styles de souffle : circulaire (connecté, par la bouche), souffle de feu (expirations sèches), triple souffle (ventre, poitrine, lâche)
VAGUES = [
 dict(nom="Première vague. Le souffle circulaire.", nb=40, cyc=2.4, fin=.56, hold=60, a=("Inspire.", "Lâche."),
      mid=["La bouche ouverte. Le ventre, puis la poitrine. Sans pause.", "Plus ample. Plus fort.", "Les mains fourmillent, la tête tourne. C'est le chemin."],
      deep=["Rien à faire. Ton corps fourmille. Laisse-le.", "Le silence est dedans.", "Reprends de l'air seulement si tu en as besoin."],
      rec="Respire comme ça vient. Sens la chaleur."),
 dict(nom="Deuxième vague. Le souffle de feu.", nb=90, cyc=1.1, fin=.5, hold=75, a=("Expire sec.", None),
      mid=["Par le nez. Des expirations sèches, le ventre claque. L'inspire se fait toute seule.", "Tiens le rythme. Plus sec.", "La chaleur monte. Ne lâche pas."],
      deep=["Tu descends plus bas que la première fois.", "Ton corps est loin. Lourd. Chaud.", "Il n'y a plus que ma voix, et ce silence.", "Reste. Tu as tout le temps."],
      rec="Respire doucement. Tu es déjà ailleurs."),
 dict(nom="Dernière vague. Le triple souffle.", nb=40, cyc=2.8, fin=.62, hold=90, a=("Ventre, poitrine, lâche.", None),
      mid=["Deux inspirations, une par le ventre, une par la poitrine. Puis tu lâches tout, bouche ouverte.", "Remplis-toi jusqu'en haut.", "Tu es dedans. Donne tout."],
      deep=["C'est la porte. Laisse-toi tomber dedans.", "Plus de bords. Plus de poids.", "Ton esprit est grand ouvert.", "Tout ce qui va entrer va rester.", "Encore un peu. Tu flottes."],
      rec="Ne respire presque plus. Tu n'en as plus besoin."),
]
for n, V in enumerate(VAGUES):
    if n: track()
    nb, cyc, hold = V["nb"], V["cyc"], V["hold"]
    d0 = at(tl.t, V["nom"]); tl.t += d0 + .8
    t = tl.t; i_ = cyc * V["fin"]
    SEG.append({"t0": round(t, 2), "mode": "charge", "in": round(i_, 3), "out": round(cyc - i_, 3), "from": round(t, 2)})
    k0 = 2 if (cyc > 2 and V["a"][1]) else 4
    for k in range(k0):
        if cyc > 2 and V["a"][1]:
            at(t + k * cyc, V["a"][0]); at(t + k * cyc + i_, V["a"][1])
        elif cyc > 2:
            if k % 2 == 0: at(t + k * cyc, V["a"][0])
        elif k % 2 == 0: at(t + k * cyc + i_, V["a"][0])
    at(t + (k0 + 1) * cyc, V["mid"][0])
    at(t + round(nb * .36) * cyc, V["mid"][1])
    at(t + round(nb * .64) * cyc, V["mid"][2])
    at(t + (nb - (6 if cyc > 2 else 11)) * cyc - (0 if cyc > 2 else .3), "Encore cinq." if cyc > 2 else "Encore dix.")
    at(t + (nb - 1) * cyc, "Dernier souffle. Le plus grand.") if cyc > 2 else at(t + (nb - 3) * cyc, "Trois derniers.")
    te = t + nb * cyc
    SEG.append({"t0": round(te, 2), "mode": "point"})
    at(te + .4, "Expire tout. Et reste sans air.")
    for k, x in enumerate(V["deep"]): at(te + 8 + k * (hold - 12) / len(V["deep"]), x)
    tf = te + hold
    SEG.append({"t0": round(tf, 2), "mode": "charge2", "in": 3, "out": 13})
    at(tf, "Inspire à fond. Bloque. Serre tout le corps.")
    at(tf + 11, "Relâche tout.")
    tr = tf + 15
    SEG.append({"t0": round(tr, 2), "mode": "souffle", "in": 4, "out": 6})
    at(tr + 4, V["rec"])
    tl.t = tr + (12 if n < 2 else 8)
T_SOUFFLE = tl.t

# ---------- 2. la descente : tu y es déjà ----------
track()
seg("descente", **{"in": 4, "out": 8, "len": 64})
t0 = tl.t
at(t0 + 1, "Maintenant, tu ne fais plus rien. Tu te laisses porter.")
at(t0 + 9, "Ton corps dort. Ton esprit est clair, immense, immobile.")
at(t0 + 19, "Je compte de cinq à un. À un, tout ce que je dis s'imprime, tout seul.")
for i, x in enumerate(["Cinq. Tu descends encore.", "Quatre. Plus rien ne te dérange.", "Trois. Ma voix va plus loin que tes pensées.",
                       "Deux. Tu n'as rien à retenir. Ça reste.", "Un. Tu y es."]):
    at(t0 + 28 + 8 * i, x)
tl.t = t0 + 68
seg("appr", **{"in": 4, "out": 6})
say("Six tableaux vont venir à toi. Tu les regardes, tu répètes, et ils sont à toi.", gap=2)

# ---------- 3. les six tableaux ----------
ORD = ["Premier", "Deuxième", "Troisième", "Quatrième", "Cinquième", "Sixième"]
DEEP = ["Laisse-le entrer. Il a sa place.", "Plus profond. Il s'imprime.", "Tu n'y es pour rien. Ça se fait.", "Deux fois plus profond. Il reste.",
        "Chaque tableau approfondit le suivant.", "Les six sont là, rangés, nets."]
QS = [("L'artiste ?", 0), ("Le titre ?", 1), ("La date ?", 2), ("La technique ?", 3), ("Le lieu ?", 4), ("L'idée clé ?", 5)]
for n, w in enumerate(W):
    track()
    if n:
        seg("rappel", **{"in": 4, "out": 6}); img(n); say("Celui d'avant. Son cartel ?", gap=6.5)
        a, da = say(full(W[n - 1]) + ".", gap=1.5); QUIZ.append({"t": round(a - 6.5, 2), "a": round(a, 2), "e": round(a + da + 1.4, 2), "id": n - 1, "f": 0})
    seg("appr", **{"in": 4, "out": 6}); img(n + 1)
    say(f"{ORD[n]} tableau.", gap=.8)
    say("Laisse tes yeux se poser dessus. En entier.", gap=3.5)
    say("Répète après moi, à voix haute." if n == 0 else "Répète.", gap=.8)
    say(f"{w[0]}, {w[1]}.", gap=1.3, rep=1.0); say(f"{w[2]}, {w[3]}.", gap=1.3, rep=1.0); say(f"{w[4]}.", gap=1.3, rep=1.0)
    say("Le cartel entier.", gap=.5); say(full(w) + ".", gap=2, rep=1.1)
    say("Avec moi.", gap=.6); say(full(w) + ".", gap=1.5)
    say("L'idée du cours.", gap=.5); say(w[5] + ".", gap=1.5, rep=1.1, show=w[5])
    say(DEEP[n], gap=2.5)
    seg("regard"); say("Silence. Tes yeux suivent la lumière sur le tableau.", gap=.5)
    FOCUS.append([round(tl.t, 2), round(tl.t + 8, 2)]); tl.t += 8
    seg("rappel", **{"in": 4, "out": 6})
    say("Je t'interroge. Réponds à voix haute, avant moi. Gâchette si tu l'avais." if n == 0 else "Je t'interroge.", gap=1)
    for q, k in R.sample(QS, 1): ask(q, w[k] + ".", n, 4.5)
    ask("Le cartel entier ?", full(w) + ".", n, 7.5)
    seg("charge", **{"in": 4, "out": 2, "from": round(tl.t, 2)}); say("Posé.", gap=3)

# ---------- 4. ancrage, rappel final, retour ----------
track(); img(0)
seg("appr", **{"in": 4, "out": 6})
say("Serre le pouce contre l'index.", gap=3)
say("Ce geste ouvre la galerie. Tu respires, tu serres, un tableau vient, son cartel suit.", gap=3)
say("Relâche.", gap=2)
seg("rappel", **{"in": 4, "out": 6})
say("Les six, dans le désordre, comme en contrôle. Le tableau apparaît, tu donnes son cartel.", gap=1.5)
order = list(range(len(W))); R.shuffle(order)
for p in order: img(p + 1); ask("Le cartel ?", full(W[p]) + ".", p, 6.5, final=1)
img(0)
seg("charge2", **{"in": 3, "out": 2})
say("Les six cartels sont posés. Le tableau les déclenche, tout seul.", gap=3)
say("@score", s="Voici ton score.", gap=7)
seg("eveil")
say("Je compte de un à cinq. À cinq, tu ouvres grand les yeux.", gap=2)
for x in ["Un. Tes doigts bougent.", "Deux. Tes pieds bougent.", "Trois. Ta respiration s'amplifie.", "Quatre. Ton énergie est là, entière.", "Cinq. Les yeux grands ouverts."]:
    WAKE.append(round(tl.t, 2)); say(x, gap=3.5)
say("Reste allongé encore une minute. Puis lève-toi doucement.", gap=5)
TOTAL = int(tl.t) + 1
print('souffle :', round(T_SOUFFLE / 60, 2), 'min ; total :', TOTAL, 's =', round(TOTAL / 60, 2), 'min ; pistes :', TRACKS)
if len(sys.argv) > 2: sys.exit()
os.makedirs(f'{OUT}/audio', exist_ok=True)
peak = max(float(np.abs(a).max()) for a in CACHE.values()); tracks = []
for k, t0 in enumerate(TRACKS):
    t1 = TRACKS[k + 1] if k + 1 < len(TRACKS) else TOTAL
    buf = np.zeros(int((t1 - t0) * SR) + 1, dtype=np.float32)
    for t, a in EV:
        if t0 <= t < t1:
            i = int((t - t0) * SR); m = min(len(a), len(buf) - i); buf[i:i + m] += a[:m]
    sf.write('/tmp/tr.wav', buf / peak * .9, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/tr.wav', '-af', 'asetrate=%d*0.95,aresample=44100,atempo=1.0526316' % SR, '-ac', '1', '-b:a', '48k', f'{OUT}/audio/p{k}.mp3'], check=True)
    tracks.append({"t0": t0, "f": f"audio/p{k}.mp3"})
works = [{"a": w[0], "t": w[1], "d": w[2], "k": w[3], "p": w[4], "f": "../tableaux/img/t%02d.jpg" % w[6]} for w in W]
open(f'{OUT}/data.js', 'w').write('window.FOCUS_DATA=' + json.dumps({"total": TOTAL, "seg": SEG, "focus": FOCUS, "lines": LINES, "quiz": QUIZ, "tracks": tracks,
    "wake": WAKE, "nn": len(W), "img": IMG, "works": works}, ensure_ascii=False) + ';\n')
print('ok', len(LINES), 'phrases')
