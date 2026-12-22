#!/usr/bin/env python3
"""Fabrique estatua/data.js et estatua/voz.mp3 (clips FR + ES mis bout à bout)."""
import json, subprocess, sys
import numpy as np, soundfile as sf, sherpa_onnx
OUT = sys.argv[1]
B = '/home/claude/build/'
def mk(d, f, ls):
    return sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(
        vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{B}{d}/{f}.onnx', lexicon='', tokens=f'{B}{d}/tokens.txt',
            data_dir=f'{B}{d}/espeak-ng-data', length_scale=ls, noise_scale=.5, noise_scale_w=.7), num_threads=2)))
FR = mk('vits-piper-fr_FR-tom-medium', 'fr_FR-tom-medium', 1.1)
ES = mk('vits-piper-es_ES-davefx-medium', 'es_ES-davefx-medium', 1.2)
BLOCS = [
 ("Présenter le texte", [
  ("Le texte parle de…", "El texto trata de…"),
  ("Il s'agit d'un article", "Se trata de un artículo"),
  ("L'auteur dit que…", "El autor dice que…"),
  ("Le thème principal est…", "El tema principal es…"),
  ("Le texte a été publié en…", "El texto fue publicado en…")]),
 ("Structurer", [
  ("D'abord", "En primer lugar"),
  ("Ensuite", "A continuación"),
  ("Enfin", "Por último"),
  ("D'un côté, de l'autre", "Por un lado, por otro lado"),
  ("Pour conclure", "Para concluir")]),
 ("Donner son avis", [
  ("À mon avis", "En mi opinión"),
  ("Je pense que", "Pienso que"),
  ("Je suis d'accord avec", "Estoy de acuerdo con"),
  ("Je ne suis pas d'accord", "No estoy de acuerdo"),
  ("Il me semble que", "Me parece que")]),
 ("Connecteurs", [
  ("Cependant", "Sin embargo"),
  ("Donc", "Por lo tanto"),
  ("Parce que", "Porque"),
  ("Bien que", "Aunque"),
  ("De plus", "Además")]),
 ("Verbes d'analyse", [
  ("L'auteur critique", "El autor critica"),
  ("L'auteur montre", "El autor muestra"),
  ("L'auteur dénonce", "El autor denuncia"),
  ("L'auteur souligne", "El autor subraya"),
  ("L'auteur explique", "El autor explica")]),
 ("Présent irrégulier, 1", [
  ("Je suis (identité)", "Yo soy"),
  ("Je suis (état, lieu)", "Yo estoy"),
  ("J'ai", "Yo tengo"),
  ("Je fais", "Yo hago"),
  ("Je vais", "Yo voy")]),
 ("Présent irrégulier, 2", [
  ("Je peux", "Yo puedo"),
  ("Je veux", "Yo quiero"),
  ("Je dis", "Yo digo"),
  ("Je sais", "Yo sé"),
  ("Je vois", "Yo veo")]),
 ("Survivre à l'oral", [
  ("Pouvez-vous répéter, s'il vous plaît ?", "¿Puede repetir, por favor?"),
  ("Je n'ai pas compris la question", "No he entendido la pregunta"),
  ("Je veux dire que", "Quiero decir que"),
  ("Par exemple", "Por ejemplo"),
  ("C'est-à-dire", "Es decir")]),
]
SYS = {
 "intro": "Fixe le point. Ta tête ne bouge plus. Si elle bouge, le bloc recommence à zéro. Quand le point devient orange, dis l'espagnol à voix haute, avant la voix.",
 "calme": "Ne bouge plus.",
 "perdu": "Perdu. Tu as bougé. Le bloc recommence.",
 "nouveau": "Nouveau.", "rappel": "Rappel.", "anciennes": "Les anciennes.",
 "final": "Rappel final. Tout, sans aide.", "fin": "Séance terminée. Tu peux bouger.",
}
for i, n in enumerate(["un", "deux", "trois", "quatre", "cinq", "six", "sept", "huit"]): SYS[f"b{i}"] = f"Bloc {n}."
sr = FR.generate('a', sid=0, speed=1.0).sample_rate
parts, clips, pos = [], {}, 0
def add(k, tts, txt):
    global pos
    txt = txt.replace('…', '').replace('(', ', ').replace(')', '')
    a = tts.generate(txt, sid=0, speed=1.0)
    s = np.array(a.samples, dtype=np.float32)
    if a.sample_rate != sr:
        n = int(len(s) * sr / a.sample_rate)
        s = np.interp(np.linspace(0, len(s) - 1, n), np.arange(len(s)), s).astype(np.float32)
    s = s / max(1e-6, np.abs(s).max()) * .9
    gap = np.zeros(int(.35 * sr), dtype=np.float32)
    clips[k] = [round(pos / sr, 3), round(len(s) / sr, 3)]
    parts.extend([s, gap]); pos += len(s) + len(gap)
for k, t in SYS.items(): add(k, FR, t)
items = []
for b, (titre, its) in enumerate(BLOCS):
    for fr, es in its:
        n = len(items); add(f"f{n}", FR, fr); add(f"e{n}", ES, es)
        items.append({"fr": fr, "es": es, "b": b})
sf.write('/tmp/estatua.wav', np.concatenate(parts), sr)
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', '/tmp/estatua.wav', '-ac', '1', '-b:a', '64k', f'{OUT}/voz.mp3'], check=True)
open(f'{OUT}/data.js', 'w').write('window.DATA=' + json.dumps(
    {"blocs": [t for t, _ in BLOCS], "items": items, "clips": clips}, ensure_ascii=False) + ';\n')
print('ok', len(items), 'items', round(pos / sr), 's')
