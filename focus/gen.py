#!/usr/bin/env python3
"""Fabrique focus/data.js et focus/audio/guide.mp3 (voix française, 15 min)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx

OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
TOTAL = 900

# Phases de la boule : t0, mode, inspiration, expiration (s)
SEG = [
    {"t0": 0,   "mode": "souffle", "in": 4, "out": 6},
    {"t0": 120, "mode": "descente", "in": 4, "out": 8},
    {"t0": 296, "mode": "point"},
    {"t0": 540, "mode": "charge", "in": 4, "out": 2, "from": 560},
    {"t0": 690, "mode": "charge2", "in": 3, "out": 2},
    {"t0": 780, "mode": "eveil"},
]
FOCUS = [345, 530]  # fenêtre où la gâchette compte les pensées

L = [
 (2,   "Allonge-toi. Laisse ton dos s'enfoncer, et le sol te porter."),
 (9,   "Pendant quinze minutes, tu n'as qu'une chose à faire : regarder la boule."),
 (18,  "Elle respire. Quand elle grandit, tu inspires. Quand elle se resserre, tu expires."),
 (30, "Inspire."), (34, "Expire."), (40, "Inspire."), (44, "Expire."), (50, "Inspire."), (54, "Expire."),
 (62,  "Continue avec elle, à ce rythme."),
 (72,  "Tes épaules descendent."),
 (82,  "Ta mâchoire se desserre. Ta langue se pose."),
 (92,  "Tes mains deviennent lourdes."),
 (102, "Tes jambes deviennent lourdes."),
 (111, "Tu n'as plus rien à tenir."),
 (122, "Je compte de dix à un. À chaque chiffre, ton corps descend. Ton attention se rassemble."),
] + [(136 + 12 * i, w + ".") for i, w in enumerate(
    ["Dix", "Neuf", "Huit", "Sept", "Six", "Cinq", "Quatre", "Trois", "Deux", "Un"])] + [
 (258, "Ton corps est en repos complet."),
 (268, "Ton esprit, lui, est clair. Calme dessous, vif dessus."),
 (281, "Garde cet état. C'est celui dans lequel tu vas travailler."),
 (300, "Maintenant, la boule se resserre. Elle devient un point."),
 (310, "Pose ton regard au centre exact du point. Rien d'autre n'existe."),
 (321, "Des pensées vont passer. C'est normal. Tu ne les suis pas."),
 (331, "Chaque fois que tu en remarques une, appuie sur la gâchette. Un appui, et ton regard revient au point."),
 (347, "Pas de jugement. Je vois, je reviens."),
 (385, "Le point."),
 (425, "Reviens au centre."),
 (465, "Une pensée passe. Tu la laisses passer."),
 (505, "Le point. Rien d'autre."),
 (532, "Tu peux arrêter de compter."),
 (542, "Maintenant, on recharge."),
 (548, "La boule va grandir. Inspire fort par le nez quand elle s'ouvre. Souffle court quand elle se ferme."),
 (560, "Inspire."), (564, "Souffle."), (566, "Inspire."), (570, "Souffle."), (572, "Inspire."), (576, "Souffle."),
 (600, "À chaque inspiration, de l'énergie entre. Elle se stocke."),
 (618, "Pense à ta première tâche. Une seule. Celle par laquelle tu commences."),
 (634, "Vois le premier geste. Pas la tâche entière. Juste le premier geste."),
 (650, "Ouvrir le document. Prendre le stylo. Écrire la première ligne."),
 (666, "Ce geste est prêt. Il attend le signal."),
 (691, "Le rythme monte."),
 (702, "Les pensées de flemme peuvent venir. Elles passent, comme tout à l'heure. Tu reviens au point."),
 (722, "Je commence par le premier geste. Je tiens jusqu'au bout."),
 (740, "Répète-le dans ta tête."),
 (756, "Je commence par le premier geste. Je tiens jusqu'au bout."),
 (782, "Je compte de un à cinq. À cinq, tu ouvres grand les yeux, et tu te lèves."),
 (798, "Un. Tes doigts bougent."),
 (812, "Deux. Tes pieds bougent."),
 (826, "Trois. Ta respiration s'amplifie."),
 (840, "Quatre. Ton énergie est là, entière."),
 (854, "Cinq. Les yeux grands ouverts."),
 (866, "Enlève le casque. Lève-toi. Premier geste, maintenant."),
]

tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.2, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
sr = tts.generate('a', sid=0, speed=1.0).sample_rate
buf = np.zeros(int(TOTAL * sr), dtype=np.float32)
lines, end_prev = [], 0
for t, txt in L:
    a = tts.generate(txt, sid=0, speed=1.0); sr = a.sample_rate
    s = np.array(a.samples, dtype=np.float32)
    d = len(s) / sr
    if t < end_prev:
        print(f'CHEVAUCHEMENT à {t}s ({txt[:30]}) : fin précédente {end_prev:.1f}s')
    i = int(t * sr); buf[i:i + len(s)] += s[: len(buf) - i]
    end_prev = t + d
    lines.append({"t": t, "d": round(d, 2), "x": txt})
os.makedirs(f'{OUT}/audio', exist_ok=True)
sf.write('/tmp/focus.wav', buf / max(1e-6, np.abs(buf).max()) * .9, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/focus.wav', '-af',
    'asetrate=%d*0.95,aresample=44100,atempo=1.0526316' % sr, '-ac', '1', '-b:a', '64k', f'{OUT}/audio/guide.mp3'], check=True)
open(f'{OUT}/data.js', 'w').write('window.FOCUS_DATA=' + json.dumps(
    {"total": TOTAL, "seg": SEG, "focus": FOCUS, "lines": lines}, ensure_ascii=False) + ';\n')
print('ok', len(lines), 'phrases')
