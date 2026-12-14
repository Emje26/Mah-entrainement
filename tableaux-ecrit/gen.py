#!/usr/bin/env python3
"""Fabrique tableaux-ecrit/data.js, audio/p0.mp3 (ouverture), audio/p1.mp3 (éveil) et audio/iNN.mp3 (inductions).
Usage : PYTHONPATH=/home/claude/build/py1 python3 gen.py <dossier tableaux-ecrit>"""
import json, os, random, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx

OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
R = random.Random(11)
W = [  # artiste, titre, date, technique, lieu, idée clé du cours, numéro d'image ; les six premiers = le noyau
 ("Duccio", "Maestà", "1288 à 1300", "tempera sur bois", "Berne, Kunstmuseum", "présenter et non représenter, fond d'or sacré", 1),
 ("Van Eyck", "Portrait dit des époux Arnolfini", "1434", "huile sur bois", "Londres, National Gallery", "perspective par tâtonnements, murs convergents", 4),
 ("Brunelleschi", "Coupole du Duomo", "1420 à 1436", "architecture", "Florence, cathédrale", "invente la perspective linéaire, point de vue unique", 5),
 ("Masaccio", "Sainte Trinité", "1427", "fresque", "Florence, Santa Maria Novella", "construction géométrique strictement monofocale", 6),
 ("Piero della Francesca", "La Flagellation du Christ", "vers 1455", "huile et tempera sur bois", "Urbino, Musée national des Marches", "lignes de fuite exemplaires, Nombre d'Or", 10),
 ("Mantegna", "Déploration du Christ mort", "vers 1490", "tempera sur bois", "Milan, pinacothèque de Brera", "points de vue originaux, raccourcis brutaux", 12),
 ("Lorenzetti", "Allégorie de la Paix", "1338 à 1340", "fresque", "Sienne, Palais public", "perspective expérimentale, pas de point de vue unifié", 2),
 ("Robert Campin", "Nativité", "1425", "huile sur bois", "Dijon, musée des Beaux-Arts", "primitif flamand, paysage plus convaincant que les intérieurs", 3),
 ("Fra Filippo Lippi", "Annonciation", "1440 à 1442", "fresque", "Florence, église San Lorenzo", "Annonciation, évolution de l'espace au Quattrocento", 7),
 ("Fra Angelico", "Annonciation", "1442 à 1443", "fresque", "Florence, couvent de San Marco", "Annonciation, évolution de l'espace au Quattrocento", 8),
 ("Piero della Francesca", "Annonciation", "1452 à 1466", "fresque", "Arezzo, église San Francesco", "maître absolu de la perspective linéaire, auteur d'un traité", 9),
 ("Le Pérugin", "La Remise des clés", "1481 à 1482", "fresque", "Vatican, chapelle Sixtine", "abstraction mathématique, idéalise le récit biblique", 11),
 ("Francesco del Cossa", "Annonciation", "1469", "tempera sur bois", "Dresde, Gemäldegalerie", "Daniel Arasse, On n'y voit rien, le regard de l'escargot", 13),
]
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.2, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
SR = tts.generate('a', sid=0, speed=1.0).sample_rate
synth = lambda s: np.array(tts.generate(s, sid=0, speed=1.0).samples, dtype=np.float32)
FX = 'asetrate=%d*0.95,aresample=44100,atempo=1.0526316' % SR
def mp3(buf, path):
    sf.write('/tmp/te.wav', buf, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/te.wav', '-af', FX, '-ac', '1', '-b:a', '48k', path], check=True)

EV, LINES, SEG, WAKE = [], [], [], []
class TL: t = 0.0
tl = TL()
def at(t, x):
    a = synth(x)
    if EV and t < EV[-1][0] + len(EV[-1][1]) / SR - .01: print('CHEVAUCHEMENT', t, x[:40])
    EV.append((t, a)); LINES.append({"t": t, "d": round(len(a) / SR, 2), "x": x})
def say(x, gap=1.0, s=None):
    a = synth(s or x); d = len(a) / SR
    EV.append((tl.t, a)); LINES.append({"t": round(tl.t, 2), "d": round(d, 2), "x": x}); tl.t += d + gap

# ---------- ouverture ----------
SEG.append({"t0": 0, "mode": "souffle", "in": 4, "out": 6})
for t, x in [(2, "Allonge-toi. Laisse ton dos s'enfoncer, et le sol te porter."),
             (9, "Regarde la boule. Quand elle grandit, tu inspires. Quand elle se resserre, tu expires."),
             (20, "Inspire."), (24, "Expire."), (30, "Inspire."), (34, "Expire."), (40, "Inspire."), (44, "Expire."),
             (52, "Tes épaules descendent."), (62, "Ta mâchoire se desserre. Ta langue se pose, immobile."),
             (73, "Tes bras restent légers, prêts à écrire."), (83, "Tu n'as plus rien à tenir.")]:
    at(t, x)
SEG.append({"t0": 90, "mode": "descente", "in": 4, "out": 8, "len": 132})
at(91, "Je compte de dix à un. À chaque chiffre, ton corps descend, ton attention se rassemble.")
for i, w in enumerate(["Dix", "Neuf", "Huit", "Sept", "Six", "Cinq", "Quatre", "Trois", "Deux", "Un"]):
    at(106 + 12 * i, w + ".")
SEG.append({"t0": 222, "mode": "point"})
at(223, "Corps au repos. Esprit clair. Calme dessous, vif dessus.")
at(232, "La boule devient un point. Pose ton regard au centre exact.")
at(242, "Chaque phrase qui passe dans ta tête : gâchette, et ton regard revient au point.")
at(285, "Le point. Rien d'autre.")
at(320, "Tu peux arrêter de compter.")
tl.t = 326
SEG.append({"t0": 326, "mode": "appr", "in": 4, "out": 6})
say("Maintenant, tu écris. Un tableau à la fois : son cartel, puis son idée clé.", gap=1.2)
say("Le clavier apparaît sous la boule. Tu pointes une lettre avec une manette, et tu appuies sur la gâchette.", gap=1.2)
say("Lettres et chiffres seulement. Les espaces, les virgules et les accents se posent tout seuls.", gap=1.2)
say("Inspire : tu lis. Expire : tu écris. La boule reste sous tes yeux et te donne le rythme.", gap=2)
T1 = int(tl.t) + 1
# ---------- éveil (après l'écriture) ----------
tl.t = T1 + 1
SEG.append({"t0": T1, "mode": "charge2", "in": 3, "out": 2})
say("Les cartels et les idées sont écrits. Ta main les connaît.", gap=3)
say("@score", s="Voici ton score.", gap=9)
SEG.append({"t0": round(tl.t, 2), "mode": "eveil"})
say("Je compte de un à cinq. À cinq, tu ouvres grand les yeux.", gap=2)
for x in ["Un. Tes doigts bougent.", "Deux. Tes pieds bougent.", "Trois. Ta respiration s'amplifie.",
          "Quatre. Ton énergie est là, entière.", "Cinq. Les yeux grands ouverts."]:
    WAKE.append(round(tl.t, 2)); say(x, gap=5)
say("Enlève le casque. Lève-toi.", gap=6)
TOTAL = int(tl.t) + 1

# ---------- inductions (clips courts, joués pendant l'écriture) ----------
IND = ["Inspire, tu lis. Expire, tu écris.",                       # 0 départ
       "De mémoire. Ta main retrouve le chemin.",                  # 1 passage mémoire
       "Rappel éclair. Le tableau d'avant, artiste et date.",      # 2
       "Rappel final. Chaque tableau appelle son cartel.",         # 3
       "Le souffle écrit avec toi.", "Une lettre, puis la suivante.", "Ta main sait. Laisse-la faire.",
       "Calme dessous, vif dessus.", "Le tableau, le souffle, la lettre.", "Chaque lettre s'imprime.",
       "Tu es dans le geste.", "Épaules basses. Mâchoire souple.", "Le rythme de la boule, et ta main qui suit.",
       "Inspire, tu lis. Expire, tu écris.", "Tout ce que tu écris reste."]
os.makedirs(f'{OUT}/audio', exist_ok=True)
clips = [synth(x) for x in IND]
peak = max(max(float(np.abs(a).max()) for _, a in EV), max(float(np.abs(a).max()) for a in clips))
ind = []
for k, (x, a) in enumerate(zip(IND, clips)):
    mp3(np.concatenate([a, np.zeros(int(.3 * SR), dtype=np.float32)]) / peak * .9, f'{OUT}/audio/i{k:02d}.mp3')
    ind.append({"f": f"audio/i{k:02d}.mp3", "x": x, "d": round(len(a) / SR, 2)})
tracks = []
for k, (t0, t1) in enumerate([(0, T1), (T1, TOTAL)]):
    buf = np.zeros(int((t1 - t0) * SR) + 1, dtype=np.float32)
    for t, a in EV:
        if t0 <= t < t1:
            i = int((t - t0) * SR); m = min(len(a), len(buf) - i); buf[i:i + m] += a[:m]
    mp3(buf / peak * .9, f'{OUT}/audio/p{k}.mp3'); tracks.append({"t0": t0, "f": f"audio/p{k}.mp3"})
order = list(range(len(W))); R.shuffle(order)
works = [{"a": w[0], "t": w[1], "d": w[2], "k": w[3], "p": w[4], "i": w[5], "f": f"../tableaux/img/t{w[6]:02d}.jpg"} for w in W]
open(f'{OUT}/data.js', 'w').write('window.FOCUS_DATA=' + json.dumps(
    {"total": TOTAL, "T1": T1, "seg": SEG, "focus": [[250, 318]], "lines": LINES, "quiz": [], "tracks": tracks, "wake": WAKE,
     "nn": len(W), "core": 6, "img": [], "works": works, "ind": ind, "order": order}, ensure_ascii=False) + ';\n')
print('ok', len(LINES), 'phrases ; T1', T1, 'total', TOTAL)
