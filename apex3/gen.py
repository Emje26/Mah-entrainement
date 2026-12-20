#!/usr/bin/env python3
"""Apex : souffle par vagues avec apnées (type Wim Hof / hyperventilation cyclique) + repos profond (NSDR) + relance.
Fabrique data.js (minutage) et audio/guide.mp3 (voix)."""
import json, os, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx
OUT = sys.argv[1]; MODE = sys.argv[2]; COURT = MODE == 'court'; M = '/home/claude/build/vits-piper-fr_FR-tom-medium'
tts = sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
    vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx', lexicon='', tokens=f'{M}/tokens.txt',
        data_dir=f'{M}/espeak-ng-data', length_scale=1.15, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
SR = tts.generate('a', sid=0, speed=1.0).sample_rate
cache = {}
def synth(x, sp):
    if (x, sp) not in cache: cache[(x, sp)] = np.array(tts.generate(x, sid=0, speed=sp).samples, dtype=np.float32)
    return cache[(x, sp)]
clips, lines, seg = [], [], []
last_end = 0.0
def say(t, x, sp=1.0, show=True):
    """Place une phrase à t (repoussée si la précédente n'est pas finie). Rend l'instant de fin."""
    global last_end
    s = synth(x, sp); t = max(t, last_end + .12); clips.append((t, s)); d = len(s) / SR
    if show: lines.append({"t": round(t, 2), "d": round(d, 2), "x": x})
    last_end = t + d; return last_end
def seq(t, L, sp=1.0, gap=.7):
    for x in L: t = say(t, x, sp) + gap
    return t

# ---------- ouverture ----------
INTRO_C = ["Allonge-toi sur le dos. Cette séance ne se fait jamais debout, ni dans l'eau.",
 "Douze minutes pour fabriquer ta motivation. Le souffle fait monter l'adrénaline. Le repos profond libère soixante-cinq pour cent de dopamine en plus. Les deux sont mesurés.",
 "Inspire à fond par le nez, relâche par la bouche, sans pousser. Après la vague, tu restes poumons vides. Reprends ton air dès que tu en as besoin."]
t = seq(2, INTRO_C if COURT else [
 "Allonge-toi sur le dos. Cette séance ne se fait jamais debout, ni dans l'eau.",
 "Tu vas fabriquer ta motivation toi-même, avec deux leviers que des chercheurs ont mesurés.",
 "Premier levier, le souffle. En deux mille quatorze, une équipe a mesuré le sang de gens qui respiraient comme tu vas le faire : leur adrénaline est montée en flèche. C'est ce qui te met en mouvement.",
 "Deuxième levier, le repos profond. En deux mille deux, on a mesuré le cerveau de personnes dans cet état : soixante-cinq pour cent de dopamine libérée en plus. C'est ce qui te donne envie de continuer.",
 "Quatre vagues de souffle. Dix minutes de repos profond. Une dernière vague, et tu te lèves.",
 "Dans chaque vague : inspire à fond par le nez, relâche par la bouche, sans pousser. Suis le son.",
 "À la fin de la vague, tu expires et tu restes poumons vides. Reprends ton air dès que tu en as besoin. On ne force jamais une apnée.",
 "Fourmillements, mains qui se crispent, tête légère : c'est normal. Si ça va trop loin, respire normalement.",
])
seg.append({"type": "intro", "t0": 0, "t1": round(t, 2)})

NOMS = ["Première", "Deuxième", "Troisième", "Quatrième"]
NB = {20: "Vingt", 25: "Vingt-cinq", 30: "Trente", 35: "Trente-cinq", 40: "Quarante"}
PUSH = ["À fond.", "Plus ample.", "Ne ralentis pas.", "Encore.", "Remplis tout.", "Tiens le rythme.", "Plus fort."]
def vague(t, r, n, per, hold, annonce, last=False):
    """Une vague : n respirations de période per, apnée poumons vides (hold s), inspiration bloquée 15 s."""
    t = say(t, annonce, 1.1) + 1.0
    seg.append({"type": "lead", "t0": round(seg[-1]["t1"], 2), "t1": round(t, 2)})
    t0 = t; seg.append({"type": "hv", "t0": round(t0, 2), "t1": round(t0 + n * per, 2), "n": n, "per": per, "round": r})
    k = 0
    for b in range(1, n + 1):                       # b = numéro de la respiration en cours
        tb = t0 + (b - 1) * per
        if b % 10 == 0 and b < n - 2: say(tb + per * .55, ["Dix.", "Vingt.", "Trente."][b // 10 - 1], 1.15, False)
        elif b % 10 == 5 and b < n - 4: say(tb + per * .55, PUSH[(r * 2 + k) % len(PUSH)], 1.15, False); k += 1
        elif b == n - 2: say(tb, "Trois dernières.", 1.15, False)
    t = t0 + n * per
    say(t - per * .45, "Expire tout. Et bloque.", 1.1)
    if hold:
        h0 = t; h1 = t + hold; seg.append({"type": "hold", "t0": round(h0, 2), "t1": round(h1, 2), "round": r})
        say(h0 + 5, "Poumons vides. Ne bouge plus.", .95)
        say(h0 + 18, ["Ton adrénaline monte en ce moment. Laisse-la monter.", "Détends la mâchoire. Ton corps fabrique l'énergie de ta journée.", "Le corps s'électrise. C'est exactement l'effet voulu.", "Calme absolu. La charge est pleine."][r % 4], .95)
        for m, x in ((30, "Trente secondes."), (60, "Une minute."), (90, "Une minute trente.")):
            if m <= hold - 12: say(h0 + m, x, .95)
        if hold >= 75: say(h0 + 45, "Si l'envie d'air arrive, prends-la. Sinon, reste.", .95)
        t = h1
    r0 = t; say(r0 - .2, "Inspire à fond. Bloque.", 1.1)
    say(r0 + 7, "Tiens. Quinze secondes.", 1.0); say(r0 + 18, "Relâche.", 1.0)
    seg.append({"type": "rec", "t0": round(r0, 2), "t1": round(r0 + 23, 2), "round": r})
    return r0 + 23
VAGUES = [(30, 1.8, 60), (40, 1.6, 90)] if COURT else [(30, 1.9, 60), (35, 1.8, 75), (40, 1.7, 90), (40, 1.6, 90)]
for r, (n, per, hold) in enumerate(VAGUES):
    fin = r == len(VAGUES) - 1
    t = vague(t + .5, r if not COURT else r * 3, n, per, hold, f"{NOMS[r]} vague. {NB[n]} respirations." + (" La dernière. Donne tout." if fin else " Plus fort." if r == 1 else " Encore plus fort." if r == 2 else ""))

# ---------- repos profond (10 min) ----------
n0 = t; N = 300 if COURT else 600
NS = [
 "Maintenant, le repos profond. C'est ici que la dopamine remonte. Ne fais plus rien.",
 "Respire par le nez. Expire lentement, plus longtemps que tu n'inspires.",
 "Encore une fois. Longue expiration.",
 "Laisse le souffle faire ce qu'il veut.",
 "En deux mille deux, des chercheurs ont regardé le cerveau de personnes exactement dans cet état : immobiles, au bord du sommeil. La libération de dopamine avait monté de soixante-cinq pour cent.",
 "Plus tu lâches l'envie d'agir, plus elle se recharge.",
 "Porte ton attention sur tes pieds. Laisse-les peser.",
 "Les mollets. Les genoux. Les cuisses. Lourds.",
 "Le bassin. Le ventre, qui monte et descend tout seul.",
 "La poitrine. Les épaules, qui s'enfoncent dans le sol.",
 "Les bras. Les mains. Chaque doigt.",
 "La nuque. La mâchoire, desserrée. La langue, posée.",
 "Les yeux, au fond des orbites. Le front, lisse.",
 "Tout le corps en même temps. Un seul bloc, lourd et chaud.",
 "Tu ne dors pas. Tu restes au bord du sommeil. L'esprit éveillé, le corps endormi.",
 "Sens la surface de ton corps contre le sol.",
 "Imagine que tu t'enfonces de quelques centimètres.",
 "Encore.",
 "Il n'y a rien à faire. Rien à réussir.",
 "Si une pensée vient, laisse-la passer. Reviens au poids du corps.",
 "Soixante-cinq pour cent. Ton cerveau refait ses réserves de motivation. Laisse-le faire.",
 "Reste là.",
 "Chaque minute ici, c'est de l'envie en plus pour tout à l'heure.",
 "Reste au bord du sommeil.",
 "Reviens doucement aux pieds. Puis aux mains.",
 "Toute l'énergie que tu as montée tout à l'heure est encore là. Elle attend.",
 "Quand tu te lèveras, les tâches ne te pèseront plus. Tu auras envie de les faire.",
 "Dans un instant, une dernière vague. Courte. Puis tu te lèves et tu agis.",
]
if COURT: NS = [NS[i] for i in (0, 1, 4, 5, 6, 7, 9, 10, 13, 14, 20, 22, 26, 27)]
sp = sum(len(synth(x, .88)) for x in NS) / SR; gap = (N - 12 - sp) / len(NS)
tt = n0 + 4
for x in NS: tt = say(tt, x, .88) + gap
seg.append({"type": "nsdr", "t0": round(n0, 2), "t1": round(n0 + N, 2)})
t = n0 + N
# ---------- relance ----------
t = vague(t + .5, 4, 25, 1.6, 0, "Dernière vague. Vingt-cinq respirations. À fond.")
o0 = t
t = seq(o0 + 1, ["Ouvre les yeux. Bouge les doigts. Bouge les pieds.", "Assieds-toi d'abord. Attends dix secondes. Puis lève-toi.", "Adrénaline pour démarrer. Dopamine pour continuer. Tu as les deux.", ("Quarante-cinq minutes" if COURT else "Une heure trente") + " de plateau devant toi. Recharge avant que ça retombe. Vas-y."], 1.0, 1.2)
seg.append({"type": "out", "t0": round(o0, 2), "t1": round(t + 3, 2)})
TOTAL = t + 3
buf = np.zeros(int((TOTAL + 1) * SR), dtype=np.float32)
for tc, s in clips:
    i = int(tc * SR); buf[i:i + len(s)] += s
os.makedirs(f'{OUT}/audio', exist_ok=True)
sf.write('/tmp/apex.wav', np.clip(buf / max(1e-6, np.abs(buf).max()) * .92, -1, 1), SR)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/apex.wav', '-af', 'asetrate=%d*0.93,aresample=44100,atempo=1.0752688' % SR, '-ac', '1', '-b:a', '48k', f'{OUT}/audio/guide-{MODE}.mp3'], check=True)
open(f'{OUT}/data-{MODE}.js', 'w').write(f'window.APEX_{MODE}=' + json.dumps({"total": round(TOTAL, 2), "seg": seg, "lines": lines}, ensure_ascii=False) + ';\n')
for s in seg: print(f"{s['type']:6} {s['t0']/60:5.2f} → {s['t1']/60:5.2f} min")
print('total %.1f min' % (TOTAL / 60))
