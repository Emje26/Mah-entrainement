#!/usr/bin/env python3
"""Fabrique carolingien/data.js et carolingien/audio/pN.mp3 : Focus VR profondeur extrême, 30 min,
l'arbre du cours d'histoire (Empire carolingien, 751-843).
Usage : PYTHONPATH=/home/claude/build/py1 python3 gen.py <dossier carolingien> [secondes de marge]"""
import json, os, random, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx

OUT = sys.argv[1]
PAD = float(sys.argv[2]) if len(sys.argv) > 2 else 0.0
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
R = random.Random(11)

# (question dite, terme affiché, réponse) : trois lots, l'ordre de l'arbre (tronc, puis feuilles)
LOTS = [
 ("Premier lot. Le tronc de l'arbre.", [
  ("La racine ?", "La racine", "Un pouvoir pris par la force doit se fabriquer une légitimité, puis régner sur un espace trop vaste pour ses moyens."),
  ("Pilier un ?", "Pilier 1", "La légitimité se fabrique : hérédité, victoire, acclamation des grands, consécration religieuse."),
  ("Pilier deux ?", "Pilier 2", "Conquérir n'est pas dominer : une victoire ne produit jamais seule une domination durable."),
  ("Pilier trois ?", "Pilier 3", "Sans État, gouverner c'est déléguer, et déléguer c'est dépendre."),
  ("Pilier quatre ?", "Pilier 4", "L'unité tient à des ciments fragiles : la foi, la culture, la personne de l'empereur."),
 ]),
 ("Deuxième lot. Les dates charnières.", [
  ("751 ?", "751", "Pépin le Bref devient roi des Francs. Fin des Mérovingiens."),
  ("754 ?", "754", "Sacre de Pépin par le pape Étienne II."),
  ("774 ?", "774", "Prise de Pavie. Charlemagne devient roi des Lombards."),
  ("778 ?", "778", "Échec devant Saragosse, Roncevaux, puis création des marches."),
  ("800 ?", "800", "Le 25 décembre, couronnement impérial à Rome par le pape Léon III."),
 ]),
 ("Troisième lot. La fin, et les relais du pouvoir.", [
  ("814 ?", "814", "Mort de Charlemagne à Aix-la-Chapelle. Louis le Pieux lui succède."),
  ("843 ?", "843", "Traité de Verdun : l'Empire partagé entre Charles le Chauve, Louis le Germanique et Lothaire."),
  ("Le comte ?", "Le comte", "Aristocrate qui représente le souverain dans un comté, tenu par la fidélité, pas par un statut de fonctionnaire."),
  ("Les missi dominici ?", "Les missi dominici", "Envoyés du seigneur : un laïc et un ecclésiastique, qui inspectent et surveillent les comtes."),
  ("Le capitulaire ?", "Le capitulaire", "Texte normatif royal, organisé en chapitres : il dit ce que le roi veut, pas ce qui se fait."),
 ]),
]
PH = [("Étienne II", "Étienne deux"), ("Léon III", "Léon trois"), ("missi dominici", "missi dominitchi"), ("Mérovingiens", "Mérovingiens"),
      ("Lothaire", "Lotaire"), ("Aix-la-Chapelle", "Aixe la Chapelle")]
def ph(x):
    for a, b in PH: x = x.replace(a, b)
    return x

tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.25, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
SR = tts.generate('a', sid=0, speed=1.0).sample_rate
CACHE = {}
def synth(s):
    if s not in CACHE:
        CACHE[s] = np.array(tts.generate(s, sid=0, speed=1.0).samples, dtype=np.float32)
    return CACHE[s]

EV, LINES, SEG, QUIZ, FOCUS, TRACKS, WAKE = [], [], [], [], [], [], []
class TL:
    t = 0.0
tl = TL()
def at(t, x, s=None):
    a = synth(ph(s or x)); d = len(a) / SR
    if EV and t < EV[-1][0] + len(EV[-1][1]) / SR - .01:
        print(f'CHEVAUCHEMENT à {t:.1f}s : {x[:40]}')
    EV.append((t, a)); LINES.append({"t": round(t, 2), "d": round(d, 2), "x": x})
    return d
def say(x, s=None, gap=1.0, rep=0.0, show=None):
    a = synth(ph(s or x)); d = len(a) / SR
    wait = gap + rep * d
    EV.append((tl.t, a)); LINES.append({"t": round(tl.t, 2), "d": round(d + max(0, wait - 1.2), 2), "x": show or x})
    t0 = tl.t; tl.t += d + wait
    return t0, d
def seg(mode, **k):
    SEG.append(dict(t0=round(tl.t, 2), mode=mode, **k))
def track():
    TRACKS.append(round(tl.t, 2))
def ask(q, term, ans, i, think, final=0):
    t, d = say(q, gap=think, show=term + " ?")
    a, da = say(ans, gap=1.6, show=term + " : " + ans)
    QUIZ.append({"t": round(t, 2), "a": round(a, 2), "e": round(a + da + 1.4, 2), "id": i, "f": final})
B = {"in": 4, "out": 6}

# ---------- ouverture : souffle, descente extrême (fractionnement + décompte), point ----------
track()
SEG.append({"t0": 0, "mode": "souffle", "in": 4, "out": 6})
for t, x in [(2, "Allonge-toi. Laisse ton dos s'enfoncer, et le sol te porter."),
             (9, "Regarde la boule. Quand elle grandit, tu inspires. Quand elle se resserre, tu expires."),
             (20, "Inspire."), (24, "Expire."), (30, "Inspire."), (34, "Expire."), (40, "Inspire."), (44, "Expire."),
             (51, "Tes épaules descendent. Ta mâchoire se desserre."),
             (60, "Tes mains deviennent lourdes. Tes jambes aussi. Tu n'as plus rien à tenir.")]:
    at(t, x)
SEG.append({"t0": 72, "mode": "descente", "in": 4, "out": 8, "len": 200})
for t, x in [(73, "Maintenant, on descend loin. Beaucoup plus loin que d'habitude."),
             (81, "Ferme les yeux. Laisse tout tomber."),
             (92, "Ouvre les yeux, sur la boule."),
             (98, "Ferme-les. Deux fois plus profond."),
             (108, "Ouvre. Le bord du monde s'efface. Il ne reste que la boule."),
             (118, "Ferme une dernière fois. Encore deux fois plus profond."),
             (129, "Ouvre les yeux. Ils restent ouverts, lourds, immobiles."),
             (137, "Je compte de dix à un. À chaque chiffre, tu descends d'un étage.")]:
    at(t, x)
for i, w in enumerate(["Dix. Tu descends.", "Neuf. Plus lourd.", "Huit. Plus calme.", "Sept. Plus loin.",
                       "Six. Les pensées s'éloignent.", "Cinq. Ton corps s'endort.", "Quatre. Ton esprit reste éveillé.",
                       "Trois. Le temps ralentit.", "Deux. Tout ce qui entre reste.", "Un. Tu y es."]):
    at(152 + 12 * i, w)
SEG.append({"t0": 272, "mode": "point"})
at(273, "Ton corps dort. Ton esprit veille. Calme dessous, vif dessus.")
at(282, "La boule devient un point. Ton regard au centre exact.")
at(290, "Chaque pensée qui passe : gâchette, et tu reviens au point.")
FOCUS.append([296, 328])
at(312, "Le point. Rien d'autre.")
at(330, "Reste à cette profondeur. C'est ici que ça s'imprime.")
tl.t = 337
seg("appr", **B)
say("Maintenant, l'arbre. Quinze branches, une à la fois.", gap=1.2)
say("Je dis la branche. Tu la répètes à voix haute, sur l'expiration.", gap=1.5)

DEEP = ["Plus profond.", "Ça s'imprime.", "Laisse entrer.", "Deux fois plus profond.", "Ça reste.", "Plus loin encore.", "La branche est à toi."]
n = 0
seen = []
for li, (titre, lot) in enumerate(LOTS):
    track()
    if li:  # rappel éclair : quatre branches des lots précédents
        seg("rappel", **B)
        say("Rappel éclair.", gap=.6)
        for p in R.sample(seen, 4):
            ask(p[1][0], p[1][1], p[1][2], p[0], 6)
    seg("appr", **B)
    say(titre, gap=1.2)
    ids = []
    for q, term, ans in lot:
        say(term + ".", s=q.replace(" ?", "."), gap=.7, show=term)
        say(ans, gap=1.0, show=term + " : " + ans)
        say(ans, gap=1.4, rep=1.0, show=term + " : " + ans)
        say("Avec moi.", gap=.5)
        say(ans, gap=1.2, show=term + " : " + ans)
        if n % 2 == 1:
            say(DEEP[(n // 2) % len(DEEP)], gap=2.5)
        ids.append((n, (q, term, ans))); n += 1
    seg("point")
    say("Le point. Silence. Gâchette à chaque pensée.", gap=.5)
    FOCUS.append([round(tl.t, 2), round(tl.t + 30, 2)])
    tl.t += 30
    seg("rappel", **B)
    say("Je t'interroge. Réponds à voix haute, avant moi. Gâchette si tu l'avais." if li == 0 else "Je t'interroge.", gap=1)
    order = ids[:]; R.shuffle(order)
    for i, (q, term, ans) in order:
        ask(q, term, ans, i, 6.5)
    seen += ids
    seg("charge", **{"in": 4, "out": 2, "from": round(tl.t, 2)})
    say("Posé. Inspire fort.", gap=8 + PAD / 3)

# ---------- ancrage et rappel final dans le désordre ----------
track()
seg("appr", **B)
say("Serre le pouce contre l'index. Garde-les serrés.", gap=3)
say("Ce geste ouvre l'arbre. Tu respires, tu serres, une branche vient, les autres suivent.", gap=3)
say("Relâche les doigts.", gap=2)
seg("rappel", **B)
say("Rappel final. Les quinze branches, dans le désordre, comme en contrôle.", gap=1.5)
order = seen[:]; R.shuffle(order)
for i, (q, term, ans) in order:
    ask(q, term, ans, i, 6, final=1)
seg("charge2", **{"in": 3, "out": 2})
say("L'arbre est posé. La racine, le tronc, les feuilles.", gap=3)
say("@score", s="Voici ton score.", gap=7)
seg("eveil")
say("Je compte de un à cinq. À cinq, tu ouvres grand les yeux.", gap=2)
for x in ["Un. Tes doigts bougent.", "Deux. Tes pieds bougent.", "Trois. Ta respiration s'amplifie.",
          "Quatre. Ton énergie est là, entière.", "Cinq. Les yeux grands ouverts."]:
    WAKE.append(round(tl.t, 2)); say(x, gap=4.5)
say("Enlève le casque. Lève-toi.", gap=5)
TOTAL = int(tl.t) + 1

if len(sys.argv) > 3:  # mode mesure : pas d'audio
    print('mesure', TOTAL, 's =', round(TOTAL / 60, 2), 'min'); sys.exit()
os.makedirs(f'{OUT}/audio', exist_ok=True)
peak = max(float(np.abs(a).max()) for a in CACHE.values())
tracks = []
for k, t0 in enumerate(TRACKS):
    t1 = TRACKS[k + 1] if k + 1 < len(TRACKS) else TOTAL
    buf = np.zeros(int((t1 - t0) * SR) + 1, dtype=np.float32)
    for t, a in EV:
        if t0 <= t < t1:
            i = int((t - t0) * SR); m = min(len(a), len(buf) - i); buf[i:i + m] += a[:m]
    sf.write('/tmp/car.wav', buf / peak * .9, SR)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/car.wav', '-af',
        'asetrate=%d*0.95,aresample=44100,atempo=1.0526316' % SR, '-ac', '1', '-b:a', '48k', f'{OUT}/audio/p{k}.mp3'], check=True)
    tracks.append({"t0": t0, "f": f"audio/p{k}.mp3"})
open(f'{OUT}/data.js', 'w').write('window.FOCUS_DATA=' + json.dumps(
    {"total": TOTAL, "seg": SEG, "focus": FOCUS, "lines": LINES, "quiz": QUIZ, "tracks": tracks, "wake": WAKE,
     "nn": n}, ensure_ascii=False) + ';\n')
print('ok', len(LINES), 'phrases,', TOTAL, 's =', round(TOTAL / 60, 2), 'min ; pistes :', TRACKS)
