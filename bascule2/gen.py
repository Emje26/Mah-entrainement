#!/usr/bin/env python3
"""Bascule prépa : une phrase vraie par série (voix Tom), installée par stimulation alternée."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
S=["Tu as lâché une alternance signée pour entrer en prépa. Personne ne t'y obligeait. Tu l'as choisi.",
 "Tu es entré par la phase complémentaire, en septembre, sans filet. Et tu es toujours là.",
 "En latin, tu partais de presque zéro. Une semaine après la rentrée, tu faisais une version de cinq heures.",
 "Je t'ai vu tenir trois heures d'affilée sur ton espagnol, sans décrocher.",
 "Dix-sept en colle de géographie. Ça, c'est toi quand tu sais quoi faire.",
 "Tes professeurs le disent : très bonne intuition. Ça ne s'apprend pas. Tu l'as déjà.",
 "Tu as inventé tes propres méthodes. Le one shot. Cinq fois cinq. Rush. Le palais de la dissertation. Très peu d'étudiants construisent leurs propres outils.",
 "Quand une méthode ne marche pas, tu ne t'arrêtes pas. Tu en fabriques une autre. Je t'ai vu le faire des dizaines de fois.",
 "Tu travailles pendant les vacances de décembre. Tu es là, aujourd'hui.",
 "Ton travail est en avance sur tes notes. Les notes suivent le travail, avec du retard.",
 "Tu as une pensée qui relie tout à tout. C'est rare. La méthode, elle, s'apprend. Et tu es en train de l'apprendre.",
 "Tu as déjà mené un projet jusqu'au bout. Un site livré, en ligne, qui tourne. Tu sais finir.",
 "Il y a deux ans, tu étais en Australie. Aujourd'hui tu traduis du latin et tu expliques Sarraute. Regarde la distance.",
 "Chaque définition apprise reste. Chaque heure compte. Rien de ce que tu fais n'est perdu.",
 "Tu veux HEC. Tu as le droit de le vouloir. Et chaque séance t'en rapproche.",
 "Tu es capable de travailler dur. Je l'ai vu. Maintenant, toi aussi, tu le sais."]
C={'intro':"Une manette dans chaque main. Suis la lumière des yeux, sans bouger la tête. Avant chaque série, je te dis une chose vraie sur toi, que j'ai vue. Garde-la en tête pendant que la lumière passe, et laisse-la s'installer.",
 'calm':"On ralentit. Garde tout ce que tu viens d'entendre. C'est à toi.",
 'out':"C'est terminé. Demain matin, tu ouvres ton cahier. Tu sais qui s'assoit devant."}
for i,x in enumerate(S): C[f's{i+1}']=x
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.22,noise_scale=.45,noise_scale_w=.7),num_threads=2)))
dur={}
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate);dur[k]=round(len(s)/a.sample_rate,1)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.92,aresample=44100,atempo=1.087'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
print(max(dur[f's{i+1}'] for i in range(16)),dur['intro'])
