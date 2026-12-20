#!/usr/bin/env python3
"""Bascule : trois phrases (voix Tom, lente). Le reste de la séance est sans parole."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
C={'intro':"Prends une manette dans chaque main. Choisis une chose qui te pèse aujourd'hui. Une contrariété, une tension. Garde-la en tête, et suis la lumière des yeux, sans bouger la tête. Entre les séries, respire, et laisse venir ce qui vient.",
 'calm':"On ralentit. Suis la lumière, lentement. Tu es en sécurité, ici, maintenant.",
 'out':"C'est terminé. Ce qui est sorti est sorti. Reviens doucement."}
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.3,noise_scale=.4,noise_scale_w=.7),num_threads=2)))
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.92,aresample=44100,atempo=1.087'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
