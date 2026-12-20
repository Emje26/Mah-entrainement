#!/usr/bin/env python3
"""Hyperespace : phrases (voix Tom) pour la séance de souffle sans fin."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
C={'intro':"Allonge-toi sur le dos. Jamais debout, jamais dans l'eau. Une apnée ne se force pas : dès que tu veux de l'air, tu respires.",
 'p1':"L'Échelle. Le rythme accélère à chaque souffle. Suis-le.",
 'p2':"Le Double. Deux inspirations par le nez, coup sur coup. Une expiration par la bouche.",
 'p3':"Les Marches. Inspire en trois paliers : le ventre, les côtes, la poitrine. Puis lâche tout.",
 'p4':"Le Tambour. Trois rafales rapides, par le nez. Courtes et sèches.",
 'p5':"La Grande Vague. Dix respirations géantes. Les plus amples de ta vie.",
 'rafale':"Rafale.",'lent':"Deux souffles lents.",'d10':"Dix.",'d20':"Vingt.",'d30':"Trente.",
 'u0':"À fond.",'u1':"Plus ample.",'u2':"Ne ralentis pas.",'u3':"Remplis tout.",'u4':"Plus fort.",'u5':"Tiens le rythme.",
 'last':"Trois dernières.",'vide':"Expire tout. Et bloque.",'plein':"Inspire à fond. Bloque.",'tiens':"Tiens.",'rel':"Relâche. Lentement.",
 'h0':"Poumons vides. Laisse monter.",'h1':"Regarde. Ne fais rien.",'h2':"Ton adrénaline monte. Laisse-la monter.",'h30':"Trente secondes.",'h60':"Une minute.",
 'air':"Si tu veux de l'air, prends-le.",'libre':"Respire librement.",'suite':"Cycle suivant. Plus fort.",
 'land':"On atterrit. Respire lentement. Reste au sol une minute avant de te lever.",'fin':"C'est fini. Tu es au maximum."}
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.05,noise_scale=.5,noise_scale_w=.7),num_threads=2)))
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.93,aresample=44100,atempo=1.0752688'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
