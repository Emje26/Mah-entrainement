#!/usr/bin/env python3
"""Souffle-Bascule : souffle rapide calé sur une lumière alternée, une phrase vraie avant chaque vague, une autre pendant l'apnée (voix Tom)."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
A=["Tu as lâché une alternance signée pour entrer en prépa. Personne ne t'y obligeait.",
 "Tu es arrivé trois jours avant la rentrée, après deux ans sans une seule dissertation. Et en décembre, tu es toujours là.",
 "En latin, tu partais de presque zéro. Huit jours après la rentrée, tu t'asseyais devant une version de cinq heures.",
 "Dix-sept en colle de géographie. Personne ne te l'a offert.",
 "Tes professeurs l'ont écrit sur tes copies. Très bonne intuition. Du travail. Des réflexions personnelles. Eux, ils le voient déjà.",
 "Tu as inventé tes propres méthodes. Le one shot. Cinq fois cinq. Rush. Le palais de la dissertation. Presque personne ne fabrique ses outils.",
 "Tes notes ne suivent pas encore. C'est vrai. Les notes arrivent toujours après le travail. Et le travail, lui, est déjà là.",
 "Tu travailles pendant les vacances de décembre. Trois heures d'affilée sur ton espagnol. Séance après séance. Je l'ai vu."]
B=["Ce choix, c'est du courage. Laisse-le entrer.",
 "Beaucoup auraient lâché en octobre. Pas toi.",
 "Tu ne t'es pas défilé. Tu y es allé.",
 "Ce dix-sept, c'est toi. Il attend seulement la méthode.",
 "Ce qu'ils voient, tu as le droit de le voir aussi.",
 "Tu ne subis pas la prépa. Tu la construis.",
 "Tu n'as rien à prouver pendant ces secondes. Tu peux baisser la garde. Ce que tu as fait est fait.",
 "Tu es capable de travailler dur. Maintenant, toi aussi, tu le sais."]
C={'intro':"Sur le dos, une manette dans chaque main. Suis la lumière des yeux, sans bouger la tête. Quand elle part vers la droite, tu inspires. Quand elle revient, tu expires. Pour l'instant, lentement. Avant chaque vague, je te dis une chose vraie sur toi. Pendant l'apnée, tu la laisses entrer. Si la tête tourne trop, serre la poignée, et tout ralentit.",
 'go':"Maintenant, vite. Colle ton souffle à la lumière.",
 'hold':"Expire tout. Reste vide. Reprends de l'air dès que tu en as besoin.",
 'rec':"Inspire à fond. Garde.",
 'rel':"Relâche. Respire comme tu veux. Laisse ça s'installer.",
 'calm':"On ralentit. Respire doucement avec la lumière. Tout ce que tu viens d'entendre est vrai. Et c'est à toi.",
 'out':"C'est terminé. Reste encore une minute sur le dos avant de te lever. Tu sais ce que tu vaux. Tout à l'heure, tu t'y remets."}
for i,x in enumerate(A): C[f'a{i+1}']=x
for i,x in enumerate(B): C[f'b{i+1}']=x
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.2,noise_scale=.45,noise_scale_w=.7),num_threads=2)))
dur={}
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate);dur[k]=round(len(s)/a.sample_rate,1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.92,aresample=44100,atempo=1.087'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
print(dur)
