#!/usr/bin/env python3
"""Pompe : phrases (voix Tom) pour la vague de 1 min 30 et le minuteur."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
C={'sit':"Pompe. Assieds-toi. Ça part dans dix secondes.",'go':"Inspire par le nez. Relâche par la bouche. À fond.",'d10':"Dix.",'d20':"Vingt.",'d30':"Trente.",
 'p0':"Plus ample.",'p1':"Ne ralentis pas.",'p2':"Remplis tout.",'last':"Trois dernières.",'hold':"Inspire à fond. Bloque.",'tiens':"Tiens. Quinze secondes.",
 'rel':"Relâche.",'fonce':"Tu es au maximum. Lève-toi doucement, et fonce.",'fin':"Séance terminée."}
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.05,noise_scale=.5,noise_scale_w=.7),num_threads=2)))
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.93,aresample=44100,atempo=1.0752688'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','10','-b:a','32k','audio/silence.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
