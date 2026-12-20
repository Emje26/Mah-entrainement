#!/usr/bin/env python3
"""Bascule prépa, version téléphone 15 min : phrases d'avantages + consignes (voix Tom). Les phrases s1… viennent de bascule2."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
old=json.loads(open('../bascule2/clips.js').read()[len('window.CLIPS='):-2])
C={'intro':"Mets tes écouteurs, tourne le téléphone à l'horizontale, tiens-le près du visage. Suis la lumière des yeux, sans bouger la tête. Avant chaque série, je te dis une chose vraie. Garde-la en tête pendant que la lumière passe.",
 'a1':"La plupart des gens subissent leur état. Toi, tu apprends à le changer sur commande.",
 'a2':"Tu démarres quand tu le décides. Tu as un bouton pour passer la première minute.",
 'a3':"Tu sais tenir l'inconfort. C'est le muscle qu'il faut pour rester sur une version de latin.",
 'a4':"Tu diriges ton attention. Chaque séance est une répétition du concours.",
 'a6':"Tu ne consommes pas tes outils. Tu les fabriques. C'est une démarche d'ingénieur, appliquée à ton propre cerveau.",
 'out':"La rampe, tu l'as. Tu l'as construite toi-même. La fusée, c'est le cahier ouvert juste après. Vas-y."}
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.22,noise_scale=.45,noise_scale_w=.7),num_threads=2)))
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.92,aresample=44100,atempo=1.087'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
for k in ('s1','s3','s4','s5','s6','s10','s16'): C[k]=old[k]
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
