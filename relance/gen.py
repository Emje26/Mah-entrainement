#!/usr/bin/env python3
"""Relance : fabrique les phrases (voix Tom) en mp3 + clips.js."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
C={'go':"C'est parti. Range.",
 'in':"Pose tout. Regarde la boule. Respire avec elle.",
 'out':"À l'alarme, tu repars tout de suite. Continue à ranger.",
 'fin':"Séance terminée. Regarde ce que tu as fait.",
 'insp':"Inspire.",
 'exp':"Expire.",
 'pend':"La pause est finie. Lève-toi. Le premier objet t'attend.",
 'p':["Pause. Rien à faire. Regarde la boule, ou ferme les yeux.","Pas de téléphone. Pas de musique. Juste le calme.","Laisse l'ennui venir. C'est lui qui te recharge.","Plus c'est calme ici, plus ranger te paraîtra vivant.","Rien à voir. Rien à entendre. Tu descends.","Encore un peu de calme."],
 'i':["Continue à ranger.","Tu continues. Tu ne t'arrêtes pas.","L'objet. La main. Sa place.","Chaque objet rangé te donne de la force.","La flemme passe. Ta main continue.","Tu vas jusqu'au bout.","Pièce après pièce.","Tu ranges vite. Tu ranges bien.","Tu respires, et l'envie de ranger grandit.","Ton esprit est calme. Tes mains sont prêtes.","Toute idée acceptée se fait acte. Tu ranges.","Dans un instant, tu repars. Plus vite qu'avant.","Tu vois déjà la pièce finie.","Continue à ranger. Continue.","Rien d'autre n'existe. La boule, puis le rangement.","Tu ne prends pas ton téléphone. Tu ranges."]}
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.2,noise_scale=.45,noise_scale_w=.7),num_threads=2)))
def mk(name,txt):
    a=tts.generate(txt,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9
    sf.write('/tmp/c.wav',s,a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.93,aresample=44100,atempo=1.0752688'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{name}.mp3'],check=True)
out={'i':[]}
for k in ['go','in','out','fin','pend','insp','exp']: mk(k,C[k]); out[k]=C[k]
out['p']=[]
for n,t in enumerate(C['p']): mk(f'p{n}',t); out['p'].append(t)
for n,t in enumerate(C['i']): mk(f'i{n}',t); out['i'].append(t)
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','lavfi','-i','anullsrc=r=44100:cl=mono','-t','10','-b:a','32k','audio/silence.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(out,ensure_ascii=False)+';\n')
