# Calme 5 min (telephone) : detente + confiance avant le latin. PYTHONPATH=/home/claude/build/py1 python3 gen.py
import json,subprocess,numpy as np,sherpa_onnx
B='/home/claude/build/vits-piper-fr_FR-tom-medium/'; SR=22050; TOTAL=300
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=B+'fr_FR-tom-medium.onnx',lexicon='',tokens=B+'tokens.txt',data_dir=B+'espeak-ng-data'),num_threads=2)))
L=[(2,"Installe-toi. Sur le dos, ou sur une chaise. Le téléphone devant toi."),(9,"Regarde le point au centre. La boule grandit, tu inspires. Elle se resserre, tu relâches."),
(20,"Inspire."),(24,"Relâche."),(30,"Inspire."),(34,"Relâche."),(44,"Tes épaules descendent."),(54,"Ta mâchoire se desserre."),
(64,"L'expiration s'allonge. Laisse-la tomber toute seule."),(76,"Ton front se lisse. Tes mains pèsent."),(88,"À chaque souffle, tu descends d'un cran."),
(100,"Cinq."),(112,"Quatre. Plus lourd."),(124,"Trois. Plus calme."),(136,"Deux."),(148,"Un. Tout est posé."),
(160,"Demain, le latin. Regarde-le d'ici, calmement."),(170,"Tu sais déjà comment faire. Un mot après l'autre."),(180,"Tu repères le verbe. Puis son sujet. Le reste se range tout seul."),
(192,"Ce que tu as appris est là. Il revient quand tu en as besoin."),(204,"Si un mot résiste, tu respires, et tu passes au suivant."),(216,"Demain, tu ouvres le texte, et tu commences par le premier mot."),
(228,"Calme dessous. Net dessus."),(238,"Dis-le dans ta tête : je sais faire. Un mot après l'autre."),(252,"Encore trois souffles. Laisse tout se poser."),
(270,"Garde ce calme. Il est à toi demain matin."),(284,"C'est fini. Tu peux poser le téléphone.")]
buf=np.zeros(TOTAL*SR,np.float32); lines=[]; end=0
for t,x in L:
    a=tts.generate(x,sid=0,speed=0.9); c=np.asarray(a.samples,dtype=np.float32); sr=a.sample_rate
    if sr!=SR: c=np.interp(np.arange(0,len(c),sr/SR),np.arange(len(c)),c).astype(np.float32)
    if t<end: print('CHEVAUCHE',t,x)
    end=t+len(c)/SR; i=t*SR; buf[i:i+len(c)]+=c; lines.append({'t':t,'d':round(len(c)/SR,2),'x':x})
subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','48k','audio/guide.mp3'],input=(np.clip(buf*1.1,-1,1)*32767).astype(np.int16).tobytes(),check=True)
open('data.js','w').write('window.CALME='+json.dumps({'total':TOTAL,'seg':[{'t0':0,'in':4,'out':6},{'t0':60,'in':4,'out':8}],'lines':lines},ensure_ascii=False)+';'); print('ok',len(lines),round(end,1))
