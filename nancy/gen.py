#!/usr/bin/env python3
"""Nancy 1891 : fabrique data.js et audio/guide.mp3 (30 min). Texte adapté de Bernheim, Hypnotisme, suggestion, psychothérapie (1891)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx
OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
TOTAL = 1800
# (début, fin, mode, refrains intercalés, lignes)
SEC = [
 (3, 180, 'fixe', [], [
  "Assieds-toi, ou allonge-toi. Ne bouge plus.",
  "Ce que tu vas entendre vient de Nancy, en mil huit cent quatre-vingt-onze. Le docteur Bernheim endormait ses malades par la parole seule.",
  "Sa règle tient en une phrase. Toute idée suggérée et acceptée tend à se faire acte.",
  "Ce soir, l'idée est simple. Ranger. La cuisine. La salle de bain. La chambre.",
  "Tu n'as rien à faire. Tu n'as qu'à accepter l'idée. Elle fera le reste.",
  "Regarde le point blanc, au-dessus de toi. Fixe-le. Ne le quitte plus.",
  "Ne songe qu'à une chose. Dormir, et agir au réveil.",
  "Regarde bien le point.",
  "Tes yeux restent sur lui. Rien d'autre n'existe dans cette nuit.",
 ]),
 (184, 540, 'sommeil', ["Dors.", "Le sommeil vient.", "Laisse-toi aller."], [
  "Laisse-toi aller.",
  "Tes paupières sont lourdes.",
  "Tes membres s'engourdissent.",
  "Le sommeil vient.",
  "Tes yeux se fatiguent. Ils clignent. Ils se mouillent.",
  "La vue se trouble.",
  "Tes paupières deviennent de plus en plus lourdes.",
  "Tu sens un engourdissement dans les bras.",
  "Un engourdissement dans les jambes.",
  "Le besoin de dormir grandit.",
  "Tes yeux se ferment.",
  "Tu peux les fermer. Ou les laisser se fermer tout seuls.",
  "Tes bras sont lourds. Tes jambes sont lourdes.",
  "Tu n'entends plus que ma voix.",
  "Laisse-toi aller. Tout à fait.",
  "Garde les yeux fermés. Le sommeil va venir.",
  "Il vient.",
  "Dors.",
 ]),
 (544, 780, 'profond', ["Continue à dormir.", "Plus profond encore."], [
  "Continue à dormir.",
  "Ton sommeil devient plus profond.",
  "Ton corps ne bouge plus. Il est lourd. Calme. Immobile.",
  "Ton bras droit est lourd comme du plomb. Tu ne songes pas à le lever.",
  "Ton corps dort. Ton esprit m'écoute.",
  "Chaque parole entre, et reste.",
  "Rien ne te dérange. Aucun bruit. Aucune pensée.",
  "Les pensées qui passent ne sont rien. Elles passent.",
  "Tu dors, et tu m'entends.",
 ]),
 (784, 1440, 'idee', ["Continue à dormir.", "L'objet. La main. Sa place.", "L'idée se fait acte."], [
  "Maintenant, écoute bien. Ce que je dis va se faire.",
  "Toute idée acceptée tend à se faire acte. Tu acceptes l'idée. Elle devient mouvement.",
  "#LA CUISINE|Vois ta cuisine.",
  "Vois le sol dégagé. Le plan de travail vide. L'évier vide. Tout brille.",
  "C'est toi qui l'as fait. Sans effort. Un geste après l'autre.",
  "Tes mains savent. Elles prennent. Elles posent. Elles jettent. Elles lavent.",
  "Tu ne discutes pas avec toi. Tu vois l'objet, ta main le range.",
  "#LA SALLE DE BAIN|Vois ta salle de bain.",
  "Le lavabo net. Le miroir net. Les serviettes pliées. Rien ne traîne.",
  "Tu entres. Tu commences par ce qui est devant toi. Tu finis par le sol.",
  "#LA CHAMBRE|Vois ta chambre.",
  "Le lit fait. Les vêtements à leur place. Le bureau vide. Le sol libre.",
  "Tu commences par le lit. Puis les vêtements. Puis le reste.",
  "#|Pendant que tu ranges, ton esprit est calme. Comme maintenant.",
  "Si une pensée dit : plus tard. Elle passe. Ta main continue.",
  "Si une pensée dit : autre chose. Elle passe. Ta main continue.",
  "Tu ne t'assieds pas. Tu ne prends pas ton téléphone. Tu ranges.",
  "Tu ranges vite. Tu ranges bien. Tu vas jusqu'au bout.",
  "Et tu y prends plaisir. Chaque objet à sa place te soulage.",
  "Chaque pièce finie te donne de la force pour la suivante.",
  "Cuisine. Salle de bain. Chambre.",
  "Laisse ces idées descendre. Elles s'installent.",
  "Tu sens déjà l'envie dans tes mains.",
  "Tes doigts veulent bouger. Pas encore. Bientôt.",
 ]),
 (1444, 1680, 'ordre', ["Cela se fera."], [
  "Écoute ce qui va se passer à ton réveil.",
  "À ton réveil, tu enlèveras le casque. Tu te lèveras tout de suite.",
  "Tu iras droit à la cuisine. Tu prendras un sac poubelle. Ce sera ton premier geste.",
  "Puis tu ne t'arrêteras plus. La cuisine entière. Puis la salle de bain. Puis la chambre.",
  "Tu ne t'arrêteras que lorsque tout sera rangé.",
  "Chaque fois que tu poseras un objet à sa place, ton calme et ta force grandiront.",
  "Chaque fois que tu passeras une porte, ton attention se resserrera.",
  "Tu te rappelleras tout ce que j'ai dit.",
  "À ton réveil : debout. La cuisine. Le sac. Puis tout le reste.",
  "Cela se fera. Tu le sais.",
 ]),
 (1686, 1796, 'reveil', [], [
  "Je vais te réveiller.",
  "Je compte jusqu'à cinq. À cinq, tes yeux s'ouvrent.",
  "Un. Tes membres se dégourdissent.",
  "Deux. La lourdeur s'en va.",
  "Trois. Tu respires plus fort.",
  "Quatre. Tes paupières s'allègent.",
  "Cinq.",
  "C'est fini. Réveille-toi.",
  "Tes yeux s'ouvrent. Tu es tout à fait là.",
  "Lève-toi. Marche.",
  "La cuisine. Maintenant.",
 ]),
]
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.28, noise_scale=.45, noise_scale_w=.7), num_threads=2)))
sr = tts.generate('a', sid=0, speed=1.0).sample_rate
buf = np.zeros(int(TOTAL * sr), dtype=np.float32)
cache = {}
def synth(x):
    if x not in cache:
        cache[x] = np.array(tts.generate(x, sid=0, speed=1.0).samples, dtype=np.float32)
    return cache[x]
lines, seg, words = [], [], []
for t0, t1, mode, refr, L in SEC:
    seg.append({"t0": max(0, t0 - 3), "mode": mode})
    items, k = [], 0
    for i, x in enumerate(L):
        items.append(x)
        if refr and i % 2 == 1 and i < len(L) - 1:
            items.append(refr[k % len(refr)]); k += 1
    parsed = []
    for x in items:
        w = None
        if x.startswith('#'): w, x = x[1:].split('|', 1)
        parsed.append((w, x, synth(x)))
    speech = sum(len(s) for _, _, s in parsed) / sr
    gap = (t1 - t0 - speech) / len(parsed)
    print(f'{mode}: {len(parsed)} phrases, parole {speech:.0f}s, silence moyen {gap:.1f}s')
    assert gap > 1.5, mode
    t = t0
    for w, x, s in parsed:
        i = int(t * sr); buf[i:i + len(s)] += s
        if w is not None: words.append({"t": round(t, 1), "w": w})
        lines.append({"t": round(t, 2), "d": round(len(s) / sr, 2), "x": x})
        t += len(s) / sr + gap
os.makedirs(f'{OUT}/audio', exist_ok=True)
sf.write('/tmp/nancy.wav', buf / max(1e-6, np.abs(buf).max()) * .9, sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/nancy.wav', '-af',
    'asetrate=%d*0.93,aresample=44100,atempo=1.0752688' % sr, '-ac', '1', '-b:a', '48k', f'{OUT}/audio/guide.mp3'], check=True)
open(f'{OUT}/data.js', 'w').write('window.NANCY=' + json.dumps({"total": TOTAL, "seg": seg, "words": words, "lines": lines}, ensure_ascii=False) + ';\n')
print('ok', len(lines), 'phrases')
