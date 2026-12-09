#!/usr/bin/env python3
"""Fabrique eveil/data.js et eveil/audio/guide.mp3 (voix de synthèse française)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx

OUT = sys.argv[1]
M = '/home/claude/build/vits-piper-fr_FR-tom-medium'

DESC = [
 "Installe-toi. Pendant une heure, tu n'as rien d'autre à faire.",
 "Ton regard au centre de la spirale. Il se pose là.",
 "Laisse ta respiration faire ce qu'elle veut.",
 "Tes épaules tombent. Ta mâchoire se desserre.",
 "Tes mains sont lourdes. Tes jambes sont lourdes.",
 "Ton corps se repose. Tu le laisses faire.",
 "Et pendant que ton corps se repose, ton esprit s'éclaircit.",
 "Tout ce qui t'entoure s'efface. Il reste le centre.",
 "Ferme les yeux.",
 "Rouvre-les. Deux fois plus calme.",
 "Ferme les yeux.",
 "Rouvre-les. Encore plus calme, et plus net.",
 "Je compte de dix à un. À chaque chiffre, ton corps descend, et ton attention monte.",
 "Dix.", "Neuf.", "Huit.", "Sept.", "Six.", "Cinq.", "Quatre.", "Trois.", "Deux.", "Un.",
 "Ton corps est loin. Ton attention est là, entière.",
 "C'est un état d'éveil. Calme dessous, vif dessus.",
 "Une voix va te parler. Tu lui réponds à voix haute. Parler te garde dans cet état.",
 "Chaque phrase que tu dis juste se range à sa place.",
 "Quand tu te trompes, tu corriges, et tu continues. Sans commentaire.",
 "Un mot va apparaître. Dis-le à voix haute, et le travail commence.",
]
PAL1 = [
 "Pose les phrases. Elles sont rangées.",
 "Regarde le centre. Laisse ton corps redescendre.",
 "Tes épaules. Ta mâchoire. Tes mains.",
 "Trois.", "Deux.", "Un.",
 "Le pont entre le passé et maintenant est en place.",
 "Ton attention remonte, nette.",
 "Maintenant, un passé qui vient avant un autre passé.",
 "Un mot va apparaître. Dis-le à voix haute.",
]
PAL2 = [
 "Pose les phrases. Elles sont rangées.",
 "Regarde le centre. Ton corps redescend tout seul.",
 "Trois.", "Deux.", "Un.",
 "Le pas en arrière est en place.",
 "Maintenant, tu tries. Une phrase, un seul temps juste.",
 "Tu cherches le signal dans la phrase, et tu choisis.",
 "Un mot va apparaître. Dis-le à voix haute.",
]
PAL3 = [
 "Les temps sont rangés. Laisse-les.",
 "Regarde le centre. Calme dessous, vif dessus.",
 "Maintenant, la méthode du commentaire. Sept étapes, toujours dans le même ordre.",
 "Un mot va apparaître. Dis-le à voix haute.",
]
RET = [
 "Pose tout. Le travail est fait.",
 "Trois images restent.",
 "Un pont : le passé relié au présent.",
 "Un pas en arrière : le passé avant le passé.",
 "Sept étapes, dans l'ordre.",
 "Ce que tu as dit à voix haute, tu peux le redire.",
 "Je compte de un à cinq. À cinq, tu es complètement réveillé, calme et net.",
 "Un. Ton souffle s'élargit.",
 "Deux. Tes mains et tes pieds bougent.",
 "Trois. Ta nuque, tes épaules.",
 "Quatre. Tes yeux sont grands ouverts.",
 "Cinq. Réveillé. Entièrement là.",
 "Retire le casque quand tu veux.",
]

B1 = dict(code='PONT', name='Present perfect', col=[.93,.8,.62],
 rule=["HAVE / HAS + participe passé", "Un pont : le passé touche le présent", "since · for · just · already · yet · ever · never · so far", "Date finie (yesterday, ago, in 2019) : interdit, c'est le prétérit"],
 cards=[
 ["J'habite à Paris depuis 2020.", "I have lived in Paris since 2020.", "since + point de départ"],
 ["Elle travaille ici depuis trois ans.", "She has worked here for three years.", "for + durée"],
 ["Je viens de finir mon essai.", "I have just finished my essay.", "just"],
 ["As-tu déjà lu Orwell ?", "Have you ever read Orwell?", "ever : expérience"],
 ["Il n'est jamais allé à Londres.", "He has never been to London.", "never : expérience"],
 ["Je n'ai pas encore fini.", "I haven't finished yet.", "not ... yet"],
 ["Nous avons déjà vu ce film.", "We have already seen this film.", "already"],
 ["J'ai perdu mes clés. Je les cherche encore.", "I have lost my keys.", "résultat présent"],
 ["C'est la première fois que je lis ce texte.", "It is the first time I have read this text.", "it is the first time + present perfect"],
 ["Depuis combien de temps la connais-tu ?", "How long have you known her?", "how long ... jusqu'à maintenant"],
 ["Elle a écrit trois romans jusqu'ici.", "She has written three novels so far.", "so far"],
 ["Les prix ont augmenté récemment.", "Prices have risen recently.", "recently"],
 ])
B2 = dict(code='AVANT', name='Past perfect', col=[.56,.61,.95],
 rule=["HAD + participe passé", "Un pas en arrière : le passé avant un autre passé", "by the time · already · before · after · when + prétérit", "Discours indirect, et if + had : would have"],
 cards=[
 ["Quand je suis arrivé, le train était déjà parti.", "When I arrived, the train had already left.", "parti avant mon arrivée"],
 ["Elle avait fini avant midi.", "She had finished before noon.", "before"],
 ["Il a dit qu'il avait vu le film.", "He said that he had seen the film.", "discours indirect"],
 ["Je n'avais jamais vu la mer avant ce jour-là.", "I had never seen the sea before that day.", "never ... before + passé"],
 ["Après avoir mangé, ils sont sortis.", "After they had eaten, they went out.", "after + past perfect"],
 ["Si j'avais su, je serais venu.", "If I had known, I would have come.", "if + had : would have"],
 ["Le temps que la police arrive, le voleur s'était enfui.", "By the time the police arrived, the thief had escaped.", "by the time"],
 ["Elle m'a demandé si j'avais fini.", "She asked me if I had finished.", "discours indirect"],
 ["Il était fatigué parce qu'il avait trop travaillé.", "He was tired because he had worked too much.", "la cause vient avant"],
 ["Je me suis rendu compte que j'avais oublié mon livre.", "I realised that I had forgotten my book.", "oublié avant de m'en rendre compte"],
 ["C'était la première fois qu'il parlait en public.", "It was the first time he had spoken in public.", "it was the first time + past perfect"],
 ["Ils se connaissaient depuis dix ans quand ils se sont mariés.", "They had known each other for ten years when they got married.", "for + durée, avant un passé"],
 ])
B3 = dict(code='TRI', name='Le bon temps', col=[.98,.5,.36],
 rule=["Date finie : PRÉTÉRIT (I saw)", "Lien avec maintenant : PRESENT PERFECT (I have seen)", "Avant un autre passé : PAST PERFECT (I had seen)", "Cherche le signal, puis choisis"],
 cards=[
 ["J'ai vu ce film hier.", "I saw this film yesterday.", "yesterday : prétérit"],
 ["J'ai déjà vu ce film.", "I have already seen this film.", "already, sans date : present perfect"],
 ["Je l'avais vu avant de lire le livre.", "I had seen it before I read the book.", "avant un autre passé : past perfect"],
 ["Elle est partie il y a deux heures.", "She left two hours ago.", "ago : prétérit"],
 ["Elle est partie : son bureau est vide.", "She has left: her office is empty.", "résultat présent : present perfect"],
 ["Shakespeare a écrit Hamlet.", "Shakespeare wrote Hamlet.", "période terminée : prétérit"],
 ["J'ai vécu à Sydney pendant six mois en 2024.", "I lived in Sydney for six months in 2024.", "in 2024 : prétérit"],
 ["Je vis à Paris depuis six mois.", "I have lived in Paris for six months.", "ça dure encore : present perfect"],
 ["Quand il est entré, elle avait déjà parlé.", "When he came in, she had already spoken.", "parlé avant son entrée : past perfect"],
 ["Quand es-tu arrivé ?", "When did you arrive?", "question avec when : prétérit"],
 ])
B4 = dict(code='PLAN', name='Le commentaire', col=[.52,.86,.72],
 rule=["Introduction : présenter · résumer · problématique · plan", "Chaque partie : idée · citation · procédé · effet", "Jamais de paraphrase : on cite, on nomme, on interprète", "Conclusion : répondre, puis ouvrir"],
 cards=[
 ["1 · Présenter le document : nature, auteur, date", "This text is an extract from ..., written by ... in ...", "introduction"],
 ["2 · Résumer en une phrase", "It deals with ...", "introduction"],
 ["3 · Poser la problématique", "To what extent does the author ...?", "introduction"],
 ["4 · Annoncer le plan", "First, I will examine ... Then, I will analyse ... Finally, I will show ...", "introduction"],
 ["5 · Dans chaque partie : idée, citation, procédé, effet", "The author uses ..., in line ..., which conveys ...", "développement"],
 ["6 · Faire la transition", "This leads us to ...", "développement"],
 ["7 · Conclure : répondre, puis ouvrir", "To conclude, the text shows that ...", "conclusion"],
 ["De tête : récite les sept étapes dans l'ordre", "Introduce · Sum up · Question · Outline · Quote and analyse · Link · Conclude", "tout le plan"],
 ])

SEGS = [("Descente", 6, DESC), B1, ("Palier", 2, PAL1), B2, ("Palier", 2, PAL2), B3, ("Palier", 1, PAL3), B4, ("Retour", 4, RET)]
BMIN = {'PONT': 14, 'AVANT': 14, 'TRI': 8, 'PLAN': 9}

tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', tokens=f'{M}/tokens.txt', data_dir=f'{M}/espeak-ng-data', length_scale=1.22, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
sr, parts, cmap, pos, seq, n = None, [], {}, 0.3, [], 0
cache = {}
for s in SEGS:
    if isinstance(s, dict):
        seq.append(dict(k='bloc', min=BMIN[s['code']], **s)); continue
    title, mins, lines = s; L = []
    for t in lines:
        if t not in cache:
            a = tts.generate(t, sid=0, speed=1.0); sr = a.sample_rate
            x = np.asarray(a.samples, dtype=np.float32); x = x / max(1e-6, np.abs(x).max()) * .85
            k = f'v{n}'; n += 1
            if not parts: parts.append(np.zeros(int(.3 * sr), np.float32))
            parts.append(x); parts.append(np.zeros(int(.4 * sr), np.float32))
            cmap[k] = [round(pos, 3), round(len(x) / sr, 3)]; pos += len(x) / sr + .4; cache[t] = k
        L.append(dict(t=t, c=cache[t]))
    seq.append(dict(k='voice', title=title, min=mins, lines=L))
os.makedirs(f'{OUT}/audio', exist_ok=True)
sf.write('/tmp/guide.wav', np.concatenate(parts), sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/guide.wav', '-af', 'asetrate=%d*0.94,aresample=44100,atempo=1.0' % sr, '-ac', '1', '-b:a', '64k', f'{OUT}/audio/guide.mp3'], check=True)
# la voix est abaissée de 6 % (plus grave, plus lente) : les repères suivent
for k in cmap: cmap[k] = [round(cmap[k][0] / .94, 3), round(cmap[k][1] / .94, 3)]
json.dump(dict(seq=seq, clip=dict(file='audio/guide.mp3', map=cmap)), open('/tmp/eveil.json', 'w'), ensure_ascii=False)
open(f'{OUT}/data.js', 'w').write('window.EVEIL=' + json.dumps(dict(seq=seq, clip=dict(file='audio/guide.mp3', map=cmap)), ensure_ascii=False, separators=(',', ':')) + ';\n')
print(n, 'clips', round(pos / .94, 1), 's')
for sg in seq:
    if sg['k'] == 'voice': print(sg['title'], sg['min'], 'min, voix', round(sum(cmap[l['c']][1] for l in sg['lines']), 1), 's,', len(sg['lines']), 'lignes')
