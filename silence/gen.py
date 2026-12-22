#!/usr/bin/env python3
"""Fabrique silence/data.js et silence/audio/guide.mp3 (voix française, 60 min)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx
OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
TOTAL = 3600
SEG = [
    {"t0": 0,    "mode": "souffle", "in": 4, "out": 6},
    {"t0": 300,  "mode": "descente", "in": 4, "out": 8, "dur": 420},
    {"t0": 720,  "mode": "point"},
    {"t0": 1500, "mode": "souffle", "in": 5, "out": 7},
    {"t0": 1740, "mode": "point"},
    {"t0": 2520, "mode": "souffle", "in": 5, "out": 7},
    {"t0": 2760, "mode": "point"},
    {"t0": 3300, "mode": "charge", "in": 4, "out": 4, "from": 3312},
    {"t0": 3480, "mode": "eveil"},
]
WAKE = [3498, 3512, 3526, 3540, 3554]
L = [
 (2,   "Allonge-toi. Laisse ton dos s'enfoncer, et le sol te porter."),
 (10,  "Pendant une heure, tu n'as rien à réussir. Tu n'as pas à faire taire ta tête."),
 (20,  "On va faire l'inverse de d'habitude. Tu vas laisser les pensées tourner, sans leur répondre."),
 (32,  "Regarde la boule. Quand elle grandit, tu inspires. Quand elle se resserre, tu expires."),
 (44, "Inspire."), (48, "Expire."), (54, "Inspire."), (58, "Expire."), (64, "Inspire."), (68, "Expire."),
 (76,  "Continue avec elle, à ce rythme."),
 (90,  "Tes épaules descendent."),
 (102, "Ta mâchoire se desserre. Ta langue se pose, immobile."),
 (116, "Ton front se lisse."),
 (130, "Tes mains deviennent lourdes."),
 (144, "Tes jambes deviennent lourdes."),
 (160, "Les pensées sont là. C'est normal. Tu n'as rien à en faire."),
 (178, "Une pensée n'est pas un ordre. C'est un bruit qui passe."),
 (196, "Une boucle tourne parce qu'on lui répond. Quand on ne répond plus, elle s'épuise."),
 (216, "Répondre, c'est compter. C'est vérifier. C'est chercher pourquoi. C'est se dire d'arrêter."),
 (236, "Pendant cette heure, tu ne fais aucune de ces choses."),
 (252, "Tu respires avec la boule, et tu laisses le reste tourner tout seul."),
 (272, "Inspire."), (276, "Expire."),
 (302, "Maintenant, l'expiration s'allonge. Je compte de dix à un. À chaque chiffre, ton corps descend."),
] + [(330 + 24 * i, w + ".") for i, w in enumerate(
    ["Dix", "Neuf", "Huit", "Sept", "Six", "Cinq", "Quatre", "Trois", "Deux", "Un"])] + [
 (342, "Tes pieds se relâchent."),
 (390, "Ton ventre se relâche."),
 (438, "Ta poitrine se relâche."),
 (486, "Ton cou se relâche."),
 (534, "Ton visage se relâche."),
 (566, "Ton corps est en repos complet."),
 (580, "Ta tête peut continuer à parler. Tu n'es pas obligé de l'écouter."),
 (598, "Imagine une radio allumée dans la pièce d'à côté. Elle joue. Tu ne montes pas le son. Tu ne vas pas l'éteindre."),
 (622, "Tu restes ici, avec la boule."),
 (650, "Si une pensée te dit que c'est urgent, tu notes : urgence. Et tu ne bouges pas."),
 (674, "Si une pensée te pose une question, tu notes : question. Et tu ne réponds pas."),
 (698, "La question peut rester sans réponse. Rien de grave n'arrive."),
 # point 1
 (722, "Maintenant, la boule se resserre. Elle devient un point."),
 (732, "Pose ton regard au centre du point."),
 (744, "Des pensées vont venir. Chaque fois que tu en remarques une, appuie sur la gâchette."),
 (758, "Un appui. Puis rien. Tu ne la chasses pas. Tu ne la suis pas. Ton regard revient au point."),
 (776, "L'envie de la couper compte aussi. Tu la remarques, un appui, et tu ne coupes pas."),
 (840, "Le point."),
 (900, "Une pensée passe. Tu la laisses passer."),
 (965, "Tu n'as pas à savoir. Tu n'as pas à finir."),
 (1030, "Reviens au centre."),
 (1095, "Si ça compte tout seul, tu laisses compter. Tu ne comptes pas avec."),
 (1165, "Le point. Rien à faire."),
 (1235, "L'inconfort monte, puis il redescend. Tu n'as qu'à attendre."),
 (1305, "Je remarque. Je ne réponds pas."),
 (1375, "Reviens au centre."),
 (1440, "Le point."),
 # repos 1
 (1502, "La boule revient. Respire avec elle, lentement."),
 (1514, "Inspire."), (1519, "Expire."), (1526, "Inspire."), (1531, "Expire."),
 (1545, "Tu viens de laisser passer des pensées sans leur obéir. C'est exactement ça, l'entraînement."),
 (1568, "Ce n'est pas grave si ça tourne encore. Le but n'est pas le silence. Le but, c'est de ne plus répondre."),
 (1594, "Le silence vient après, tout seul, comme une conséquence."),
 (1620, "Laisse ton corps descendre encore un peu."),
 (1650, "Tes épaules. Ta mâchoire. Tes mains."),
 (1685, "Tu es en sécurité, ici. Rien ne demande de réponse maintenant."),
 (1715, "On retourne au point."),
 # point 2
 (1742, "Le point. Ton regard au centre."),
 (1756, "Même règle. Une pensée, un appui, et rien d'autre."),
 (1830, "Le point."),
 (1900, "Une pensée te dit de vérifier quelque chose. Tu ne vérifies pas."),
 (1970, "Reviens au centre."),
 (2040, "Une pensée refait un calcul. Tu la laisses calculer seule."),
 (2110, "Tu es celui qui regarde, pas celui qui répond."),
 (2180, "Le point. Rien d'autre."),
 (2250, "L'envie de couper passe comme une vague. Tu la regardes passer."),
 (2320, "Je remarque. Je ne réponds pas."),
 (2390, "Reviens au centre."),
 (2460, "Le point."),
 # repos 2
 (2522, "La boule revient. Respire avec elle."),
 (2534, "Inspire."), (2539, "Expire."), (2546, "Inspire."), (2551, "Expire."),
 (2566, "Chaque fois que tu ne réponds pas, la boucle perd un peu de sa force."),
 (2588, "Ça ne se sent pas en une fois. Ça se construit, séance après séance."),
 (2614, "Tu n'as pas à te battre. Se battre, c'est encore répondre."),
 (2644, "Laisse ton visage se détendre."),
 (2680, "Laisse ton ventre respirer tout seul."),
 (2715, "Dernier passage au point. Le plus simple des trois."),
 # point 3
 (2762, "Le point. Ton regard au centre."),
 (2776, "Cette fois, tu n'appuies que si tu en as envie. Tu regardes, c'est tout."),
 (2860, "Le point."),
 (2940, "Les pensées peuvent être là. Toi aussi. Les deux en même temps."),
 (3020, "Reviens au centre."),
 (3100, "Rien à résoudre. Rien à finir."),
 (3180, "Le point."),
 (3250, "Garde ce geste : je remarque, je ne réponds pas. Il marche aussi les yeux ouverts, dehors, en cours."),
 # retour
 (3302, "On revient doucement. La boule grandit."),
 (3312, "Inspire."), (3316, "Expire."), (3320, "Inspire."), (3324, "Expire."),
 (3340, "À chaque inspiration, un peu d'énergie revient."),
 (3362, "Tu repars avec une seule chose : quand une boucle se lance, tu la remarques, et tu ne lui réponds pas."),
 (3392, "Pas besoin de réussir à chaque fois. Une fois sur dix, c'est déjà de l'entraînement."),
 (3420, "Et tu n'es pas seul avec ça. Le rendez-vous est demandé. La suite se fait avec quelqu'un."),
 (3450, "Sens le sol sous ton dos."),
 (3482, "Je compte de un à cinq. À cinq, tu ouvres grand les yeux."),
 (3498, "Un. Tes doigts bougent."),
 (3512, "Deux. Tes pieds bougent."),
 (3526, "Trois. Ta respiration s'amplifie."),
 (3540, "Quatre. Tu reviens dans la pièce."),
 (3554, "Cinq. Les yeux grands ouverts."),
 (3566, "Enlève le casque. Bois un verre d'eau. Mange quelque chose."),
]
L.sort(key=lambda x: x[0])
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.25, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
sr = tts.generate('a', sid=0, speed=1.0).sample_rate
buf = np.zeros(int(TOTAL * sr), dtype=np.float32)
lines, end_prev = [], 0
for t, txt in L:
    a = tts.generate(txt, sid=0, speed=1.0)
    s = np.array(a.samples, dtype=np.float32); d = len(s) / sr
    if t < end_prev: print(f'CHEVAUCHEMENT à {t}s ({txt[:30]}) : fin précédente {end_prev:.1f}s')
    i = int(t * sr); buf[i:i + len(s)] += s[: len(buf) - i]
    end_prev = t + d
    lines.append({"t": t, "d": round(d, 2), "x": txt})
os.makedirs(f'{OUT}/audio', exist_ok=True)
sf.write('/tmp/silence.wav', buf / max(1e-6, np.abs(buf).max()) * .9, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/silence.wav', '-af',
    'asetrate=%d*0.95,aresample=44100,atempo=1.0526316' % sr, '-ac', '1', '-b:a', '48k', f'{OUT}/audio/guide.mp3'], check=True)
open(f'{OUT}/data.js', 'w').write('window.FOCUS_DATA=' + json.dumps(
    {"total": TOTAL, "seg": SEG, "wake": WAKE, "focus": [0, 0], "lines": lines}, ensure_ascii=False) + ';\n')
print('ok', len(lines), 'phrases')
