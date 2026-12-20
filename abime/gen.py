#!/usr/bin/env python3
"""Abîme : phrases (voix Tom, lente) pour la séance de fixation visuelle."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'
C={'intro':"Allonge-toi, ou assieds-toi bien calé. Tu n'as qu'une chose à faire : fixer le point au centre. Quoi qu'il arrive autour, tes yeux restent sur le point.",
 'c1':"La spirale. Fixe le point. Laisse-toi aspirer.",
 'st':"Ne bouge pas les yeux. Regarde ce que fait l'image, toute seule.",
 'c2':"Le tunnel. Tu avances sans bouger. Ton corps devient lourd.",
 'c3':"Les anneaux tournent en sens contraire. Ne choisis pas. Laisse faire.",
 'c4':"Les ondes se croisent. Laisse ton regard se dissoudre dans le centre.",
 'c5':"La spirale s'ouvre. Tout s'éloigne. Tes pensées aussi.",
 'c6':"Tu flottes. Les étoiles passent. Rien à faire.",
 'c7':"Plus de formes. Seulement la couleur. Laisse-la t'envelopper. Si des images apparaissent, laisse-les venir.",
 'c8':"La rosace respire lentement. Respire avec elle, sans effort.",
 'c9':"La flamme. Un seul point de lumière. Tout le reste s'éteint.",
 'm1':"Plus profond.",'m2':"Tout ralentit.",'m3':"Tes paupières deviennent lourdes. Garde-les ouvertes, à peine.",'m4':"Le corps dort. Le regard reste.",'m5':"Rien à faire. Rien à penser.",'m6':"Encore plus profond.",
 'out':"Reviens doucement. Bouge les doigts. Ouvre grand les yeux. L'esprit calme, et parfaitement clair."}
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.38,noise_scale=.4,noise_scale_w=.7),num_threads=2)))
for k,t in C.items():
    a=tts.generate(t,sid=0,speed=1.0);s=np.array(a.samples,dtype=np.float32);s=s/max(1e-6,np.abs(s).max())*.9;sf.write('/tmp/c.wav',s,a.sample_rate)
    subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/c.wav','-af','asetrate=%d*0.9,aresample=44100,atempo=1.1111,aecho=0.8:0.6:90:0.25'%a.sample_rate,'-ac','1','-b:a','48k',f'audio/{k}.mp3'],check=True)
open('clips.js','w').write('window.CLIPS='+json.dumps(C,ensure_ascii=False)+';\n')
