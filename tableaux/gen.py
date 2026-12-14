#!/usr/bin/env python3
"""Fabrique tableaux/data.js et tableaux/audio/pN.mp3 : Focus VR, treize oeuvres du chapitre perspective.
Usage : PYTHONPATH=/home/claude/build/py1 python3 gen.py <dossier tableaux>"""
import json, os, random, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx

OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
R = random.Random(7)

# artiste, titre, date, technique, lieu (cartels de la galerie « la perspective »)
W = [
 ("Duccio", "Maestà", "1288 à 1300", "tempera sur bois", "Berne, Kunstmuseum"),
 ("Lorenzetti", "Allégorie de la Paix", "1338 à 1340", "fresque", "Sienne, Palais public"),
 ("Robert Campin", "Nativité", "1425", "huile sur bois", "Dijon, musée des Beaux-Arts"),
 ("Van Eyck", "Les époux Arnolfini", "1434", "huile sur bois", "Londres, National Gallery"),
 ("Brunelleschi", "Coupole du Duomo", "1420 à 1436", "architecture", "Florence, cathédrale"),
 ("Masaccio", "Sainte Trinité", "1427", "fresque", "Florence, Santa Maria Novella"),
 ("Fra Filippo Lippi", "Annonciation", "1440 à 1442", "fresque", "Florence, San Lorenzo"),
 ("Fra Angelico", "Annonciation", "1442 à 1443", "fresque", "Florence, couvent de San Marco"),
 ("Piero della Francesca", "Annonciation", "1452 à 1466", "fresque", "Arezzo, San Francesco"),
 ("Piero della Francesca", "La Flagellation du Christ", "vers 1455", "huile et tempera sur bois", "Urbino, Musée national des Marches"),
 ("Le Pérugin", "La Remise des clés", "1481 à 1482", "fresque", "Vatican, chapelle Sixtine"),
 ("Mantegna", "Déploration du Christ mort", "vers 1490", "tempera sur bois", "Milan, pinacothèque de Brera"),
 ("Francesco del Cossa", "Annonciation", "1469", "tempera sur bois", "Dresde, Gemäldegalerie"),
]
# prononciation pour la voix française (l'affichage garde la bonne orthographe)
PH = [("Duccio", "Doutchio"), ("Maestà", "Maèsta"), ("Kunstmuseum", "Kounstmouzéoum"), ("Lorenzetti", "Lorènedzetti"),
      ("Van Eyck", "Vane Eïk"), ("Brunelleschi", "Brounelleski"), ("Duomo", "Douomo"), ("Masaccio", "Mazatchio"),
      ("Santa Maria Novella", "Sannta Maria Novèlla"), ("San Lorenzo", "Sane Lorènedzo"), ("San Marco", "Sane Marco"),
      ("Fra Angelico", "Fra Anndjéliko"), ("Fra Filippo Lippi", "Fra Filippo Lippi"),
      ("Piero della Francesca", "Piéro della Frantchéska"), ("Arezzo", "Arèdzo"), ("San Francesco", "Sane Frantchésko"),
      ("Urbino", "Ourbino"), ("Mantegna", "Mantégna"), ("Brera", "Bréra"), ("Francesco del Cossa", "Frantchésko del Cossa"),
      ("Gemäldegalerie", "Guémeldé galerie"), ("National Gallery", "Nacheunal Galleri")]
def ph(x):
    for a, b in PH: x = x.replace(a, b)
    return x

tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.2, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
SR = tts.generate('a', sid=0, speed=1.0).sample_rate
CACHE = {}
def synth(s):
    if s not in CACHE:
        CACHE[s] = np.array(tts.generate(s, sid=0, speed=1.0).samples, dtype=np.float32)
    return CACHE[s]

EV, LINES, SEG, QUIZ, FOCUS, IMG, TRACKS, WAKE = [], [], [], [], [], [], [], []
class TL:
    t = 0.0
tl = TL()
def at(t, x, s=None, hold=None):
    """phrase à une heure fixe ; renvoie sa durée"""
    a = synth(ph(s or x)); d = len(a) / SR
    if EV and t < EV[-1][0] + len(EV[-1][1]) / SR - .01:
        print(f'CHEVAUCHEMENT à {t:.1f}s : {x[:40]}')
    EV.append((t, a)); LINES.append({"t": round(t, 2), "d": round(hold if hold else d, 2), "x": x})
    return d
def say(x, s=None, gap=1.0, rep=0.0, show=None):
    """phrase au curseur ; rep = temps laissé pour répéter (multiple de la durée)"""
    a = synth(ph(s or x)); d = len(a) / SR
    wait = gap + rep * d
    EV.append((tl.t, a)); LINES.append({"t": round(tl.t, 2), "d": round(d + max(0, wait - 1.2), 2), "x": show or x})
    t0 = tl.t; tl.t += d + wait
    return t0, d
def seg(mode, **k):
    SEG.append(dict(t0=round(tl.t, 2), mode=mode, **k))
def img(n):
    IMG.append({"t0": round(tl.t, 2), "n": n})
def track():
    TRACKS.append(round(tl.t, 2))
def ask(q, ans, i, think, final=0, sp=None):
    """question, silence pour répondre à voix haute, puis la réponse"""
    t, d = say(q, gap=think, s=sp)
    a, da = say(ans, gap=1.6)
    QUIZ.append({"t": round(t, 2), "a": round(a, 2), "e": round(a + da + 1.4, 2), "id": i, "f": final})
full = lambda w: ", ".join(w)

# ---------- ouverture : souffle, descente, point ----------
track()
SEG.append({"t0": 0, "mode": "souffle", "in": 4, "out": 6})
for t, x in [(2, "Allonge-toi. Laisse ton dos s'enfoncer, et le sol te porter."),
             (9, "Regarde la boule. Quand elle grandit, tu inspires. Quand elle se resserre, tu expires."),
             (20, "Inspire."), (24, "Expire."), (30, "Inspire."), (34, "Expire."), (40, "Inspire."), (44, "Expire."),
             (52, "Tes épaules descendent."), (62, "Ta mâchoire se desserre. Ta langue se pose, immobile."),
             (73, "Tes mains deviennent lourdes. Tes jambes aussi."), (83, "Tu n'as plus rien à tenir.")]:
    at(t, x)
SEG.append({"t0": 90, "mode": "descente", "in": 4, "out": 8, "len": 132})
at(91, "Je compte de dix à un. À chaque chiffre, ton corps descend, ton attention se rassemble.")
for i, w in enumerate(["Dix", "Neuf", "Huit", "Sept", "Six", "Cinq", "Quatre", "Trois", "Deux", "Un"]):
    at(106 + 12 * i, w + ".")
SEG.append({"t0": 222, "mode": "point"})
at(223, "Corps au repos. Esprit clair. Calme dessous, vif dessus.")
at(232, "La boule devient un point. Pose ton regard au centre exact.")
at(242, "Chaque phrase qui passe dans ta tête : gâchette, et ton regard revient au point.")
FOCUS.append([250, 318])
at(285, "Le point. Rien d'autre.")
at(320, "Tu peux arrêter de compter.")
tl.t = 326
seg("appr", **{"in": 4, "out": 6})
say("Maintenant, les tableaux. Treize œuvres, une à la fois.", gap=1.2)
say("La règle, une seule fois : quand le tableau apparaît, tu dis son cartel.", gap=1.5)
say("Ta bouche répète. Tes yeux regardent. La voix dans ta tête a trouvé son travail : le cartel.", gap=1.5)
say("Parle à voix haute, sur l'expiration.", gap=2)

# ---------- un bloc par tableau ----------
QS = [("L'artiste ?", 0), ("Le titre ?", 1), ("La date ?", 2), ("La technique ?", 3), ("Le lieu ?", 4)]
for n, w in enumerate(W):
    track()
    if n:  # rappel éclair des deux tableaux précédents
        seg("rappel", **{"in": 4, "out": 6})
        say("Rappel éclair.", gap=.6)
        for p in ([n - 2] if n > 1 else []) + [n - 1]:
            img(p + 1)
            ask("Le cartel ?", full(W[p]), p, 9)
    seg("appr", **{"in": 4, "out": 6})
    img(n + 1)
    say(f"Tableau {n + 1}.", gap=.8)
    say("Regarde-le en entier.", gap=6)
    say("Répète après moi, à voix haute.", gap=1)
    for part in w:
        say(part + ".", gap=1.6, rep=1.3, show=part)
    say(f"{w[0]}, {w[1]}, {w[2]}.", gap=1.8, rep=1.2)
    say(f"{w[3]}, {w[4]}.", gap=1.8, rep=1.2)
    say("Le cartel entier.", gap=.6)
    say(full(w) + ".", gap=2.2, rep=1.2)
    say("Avec moi, en même temps que ma voix.", gap=.8)
    say(full(w) + ".", gap=1.5)
    say(full(w) + ".", gap=1.5)
    seg("regard")
    say("Silence. Tes yeux suivent le point lumineux sur le tableau. Gâchette à chaque phrase dans ta tête.", gap=.5)
    FOCUS.append([round(tl.t, 2), round(tl.t + 18, 2)])
    tl.t += 18
    seg("rappel", **{"in": 4, "out": 6})
    say("Je t'interroge. Réponds à voix haute, avant moi. Gâchette si tu l'avais." if n < 2 else "Je t'interroge.", gap=1)
    qs = QS[:]; R.shuffle(qs)
    for q, k in qs:
        ask(q, w[k] + ".", n, 4.5)
    ask("Le cartel entier ?", full(w) + ".", n, 10)
    seg("charge", **{"in": 4, "out": 2, "from": round(tl.t, 2)})
    say("Posé. Inspire fort.", gap=9)

# ---------- rappel final ----------
track()
seg("rappel", **{"in": 4, "out": 6})
img(0)
say("Rappel final. Les treize tableaux, dans le désordre. Le tableau apparaît, tu donnes son cartel entier.", gap=1.5)
order = list(range(len(W))); R.shuffle(order)
for p in order:
    img(p + 1)
    ask("Le cartel ?", full(W[p]) + ".", p, 10, final=1)
img(0)
seg("charge2", **{"in": 3, "out": 2})
say("Les treize cartels sont posés. Le tableau les déclenche, tout seul.", gap=3)
say("@score", s="Voici ton score.", gap=8)
seg("eveil")
say("Je compte de un à cinq. À cinq, tu ouvres grand les yeux.", gap=2)
for x in ["Un. Tes doigts bougent.", "Deux. Tes pieds bougent.", "Trois. Ta respiration s'amplifie.",
          "Quatre. Ton énergie est là, entière.", "Cinq. Les yeux grands ouverts."]:
    WAKE.append(round(tl.t, 2)); say(x, gap=5)
say("Enlève le casque. Lève-toi.", gap=6)
TOTAL = int(tl.t) + 1

# ---------- pistes audio ----------
os.makedirs(f'{OUT}/audio', exist_ok=True)
peak = max(float(np.abs(a).max()) for a in CACHE.values())
tracks = []
for k, t0 in enumerate(TRACKS):
    t1 = TRACKS[k + 1] if k + 1 < len(TRACKS) else TOTAL
    buf = np.zeros(int((t1 - t0) * SR) + 1, dtype=np.float32)
    for t, a in EV:
        if t0 <= t < t1:
            i = int((t - t0) * SR); m = min(len(a), len(buf) - i); buf[i:i + m] += a[:m]
    sf.write('/tmp/tab.wav', buf / peak * .9, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/tab.wav', '-af',
        'asetrate=%d*0.95,aresample=44100,atempo=1.0526316' % SR, '-ac', '1', '-b:a', '48k', f'{OUT}/audio/p{k}.mp3'], check=True)
    tracks.append({"t0": t0, "f": f"audio/p{k}.mp3"})
works = [{"a": w[0], "t": w[1], "d": w[2], "k": w[3], "p": w[4], "f": f"img/t{i + 1:02d}.jpg"} for i, w in enumerate(W)]
open(f'{OUT}/data.js', 'w').write('window.FOCUS_DATA=' + json.dumps(
    {"total": TOTAL, "seg": SEG, "focus": FOCUS, "lines": LINES, "quiz": QUIZ, "tracks": tracks, "wake": WAKE,
     "nn": len(W), "img": IMG, "works": works}, ensure_ascii=False) + ';\n')
print('ok', len(LINES), 'phrases,', TOTAL, 's =', round(TOTAL / 60, 1), 'min ; blocs :', [round((TRACKS[i + 1] - TRACKS[i]) / 60, 1) for i in range(len(TRACKS) - 1)])
