# Le Flux 3 h : souffle connecte sans pause + apprentissage. Contenu : notions.json ([{"a": a apprendre, "b": sens}]).
# Lancer : PYTHONPATH=/home/claude/build/py1 python3 gen.py   (LANG_A = voix de "a" : es ou fr)
import json,random,re,subprocess,sys,os
import numpy as np, sherpa_onnx
B='/home/claude/build/'; SR=22050; LANG_A=os.environ.get('LANG_A','es'); random.seed(3)
N=json.load(open('notions.json')); NN=len(N); LOT=5; NC=NN//LOT
def voice(m,f):
    c=sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=B+m+'/'+f,lexicon='',tokens=B+m+'/tokens.txt',data_dir=B+m+'/espeak-ng-data'),num_threads=2))
    return sherpa_onnx.OfflineTts(c)
FR=voice('vits-piper-fr_FR-tom-medium','fr_FR-tom-medium.onnx'); ES=voice('vits-piper-es_ES-davefx-medium','es_ES-davefx-medium.onnx') if LANG_A=='es' else FR
cache={}
def say(v,txt,speed=1.0):
    k=(id(v),txt)
    if k not in cache:
        a=v.generate(txt,sid=0,speed=speed); x=np.asarray(a.samples,dtype=np.float32); sr=a.sample_rate
        if sr!=SR: x=np.interp(np.arange(0,len(x),sr/SR),np.arange(len(x)),x).astype(np.float32)
        cache[k]=x
    return cache[k]
clean=lambda t:re.sub(r'\[(\w+)\]',lambda m:{'1':'uno','2':'dos'}.get(m.group(1),m.group(1)),t)
gap=np.zeros(int(.35*SR),np.float32)
enc=lambda i:np.concatenate([say(ES,clean(N[i]['a'])),gap,say(FR,N[i]['b'])])
TOTAL=10800; CY=1620; T0=180
seg=[{'t0':0,'mode':'base','in':2,'out':2,'cy':0}]; lines=[]; quiz=[]; pics=[]; ev=[]  # ev=(t,samples)
def L(t,txt,clip=None,d=None):
    if clip is None: clip=say(FR,txt)
    ev.append((t,clip)); lines.append({'t':t,'d':round(d or len(clip)/SR,2),'x':txt})
def pic(t,dur,k,o=None,c=None):
    seg.append({'t0':t,'mode':'pic','in':1,'out':1,'cy':k}); pics.append([t,t+dur,k])
    if o: L(t+1,o)
    if dur>=60: L(t+dur//2,random.choice(MID))
    if c: L(t+dur-6,c)
def base(t,k): seg.append({'t0':t,'mode':'base','in':2,'out':2,'cy':k})
def ask(t,i,f=0):
    quiz.append({'t':t,'a':t+9,'e':t+16,'id':i,'f':f}); p=say(FR,N[i]['b']+' ?')
    ev.append((t,p)); lines.append({'t':t,'d':8.5,'x':N[i]['b']+' = ?'})
    ev.append((t+9,say(ES,clean(N[i]['a'])))); lines.append({'t':t+9,'d':6,'x':N[i]['a']+' = '+N[i]['b']})
def order(ids,n):
    out=[]
    while len(out)<n:
        r=ids[:]; random.shuffle(r)
        if out and r[0]==out[-1]: r.reverse()
        out+=r
    return out[:n]
OPEN=["Vague. Le souffle double.","Vague. Plus vite, plus plein.","Vague. Laisse monter.","Vague. Tout le corps respire.","Vague. Suis le point, rien d'autre.","Vague. Ouvre grand."]
MID=["Gâchette à chaque frisson.","Laisse la chaleur monter.","Plus plein.","Ne lâche rien.","Tu flottes. Continue.","C'est bon. Encore."]
for t,x in [(2,"Allonge-toi. Bras le long du corps. Tu restes allongé trois heures."),(9,"Une seule règle : le souffle ne s'arrête jamais. Aucune pause, ni en haut, ni en bas."),
 (18,"Bouche ouverte. Tu inspires plein, tu relâches. L'air tombe tout seul."),(27,"La boule grandit, tu inspires. Elle se resserre, tu relâches."),
 (36,"Inspire."),(38,"Relâche."),(40,"Inspire."),(42,"Relâche."),
 (46,"Des fourmis, la tête qui flotte, une chaleur : c'est l'état qui monte. Laisse faire."),(57,"Si tes mains se crispent, garde le rythme et respire moins profond. Tu ne t'arrêtes pas."),
 (70,"Régulièrement, une vague : le souffle double. C'est là que ça devient très bon."),(80,"Pendant les vagues, gâchette à chaque frisson."),
 (90,"Entre les vagues, la voix te donne des phrases. Tu les répètes dans ta tête, sur le souffle."),(102,"Puis elle t'interroge. Tu réponds dans ta tête, avant elle. Gâchette si tu l'avais."),
 (114,"Regarde le point au centre de la boule. Tout le reste peut flotter."),(130,"Ton corps respire. Ta tête apprend. Les deux en même temps."),
 (150,"Première vague dans trente secondes. Reste avec le point."),(172,"Maintenant.")]: L(t,x)
for k in range(NC):
    b=T0+k*CY; cur=list(range(k*LOT,k*LOT+LOT)); old=list(range(0,k*LOT))
    pic(b,60,k,random.choice(OPEN),"Reviens au rythme. Nouvelles phrases.")
    base(b+60,k)
    for j,i in enumerate(order(cur,25)): t=b+60+j*12; c=enc(i); ev.append((t,c)); lines.append({'t':t,'d':11,'x':N[i]['a']+' = '+N[i]['b']})
    pic(b+360,60,k,random.choice(OPEN),"Reviens au rythme. Je t'interroge.")
    base(b+420,k)
    for j,i in enumerate(order(cur,24)): ask(b+420+j*17,i)
    pic(b+828,60,k,random.choice(OPEN),"Reviens au rythme. Je mélange tout.")
    base(b+888,k)
    mix=order(cur,39) if not old else [x for p in zip(order(cur,20),order(old,20)) for x in p][:39]
    for j,i in enumerate(mix): ask(b+888+j*17,i)
    pic(b+1560,60,k,"Grande vague. Deux minutes.",None)
b=T0+NC*CY
pic(b,60,NC-1,None,"Reviens au rythme. Rappel final. Gâchette si tu l'avais.")
base(b+60,NC-1)
for j,i in enumerate(order(list(range(NN)),NN)): ask(b+72+j*17,i,1)
e=b+72+NN*17; e+=(-e)%4
pic(e,120,NC-1,"Dernière vague. La plus grande.","Reviens. Doucement.")
base(e+120,NC-1); L(e+124,"@score",clip=np.zeros(1,np.float32),d=40); L(e+126,"C'est fait. Trois heures.")
EV=TOTAL-120; assert e+170<EV,(e,EV)
seg.append({'t0':EV,'mode':'eveil','in':3,'out':3,'cy':NC-1})
L(EV+2,"Le souffle ralentit, sans s'arrêter."); wake=[]
for n,w in enumerate(["Un. Tes mains bougent.","Deux. Tes jambes.","Trois. Tu ouvres grand les yeux.","Quatre. Tu t'assieds d'abord.","Cinq. Debout, doucement."]): t=EV+24+n*16; wake.append(t); L(t,w)
L(EV+108,"Premier geste, maintenant.")
# chevauchements
evs=sorted(ev,key=lambda x:x[0])
for (t1,c1),(t2,c2) in zip(evs,evs[1:]):
    if t1+len(c1)/SR>t2+.05: print('CHEVAUCHE',t1,round(len(c1)/SR,1),t2)
lines.sort(key=lambda l:l['t'])
tr0=[0]+[T0+k*CY for k in range(NC)]+[T0+NC*CY]; tracks=[]
for n,t0 in enumerate(tr0):
    t1=tr0[n+1] if n+1<len(tr0) else TOTAL; buf=np.zeros(int((t1-t0)*SR),np.float32)
    for t,c in evs:
        if t0<=t<t1: i=int((t-t0)*SR); c=c[:len(buf)-i]; buf[i:i+len(c)]+=c
    f='audio/p%d.mp3'%n
    subprocess.run(['ffmpeg','-y','-loglevel','error','-f','s16le','-ar',str(SR),'-ac','1','-i','-','-b:a','32k',f],input=(np.clip(buf*1.1,-1,1)*32767).astype(np.int16).tobytes(),check=True)
    tracks.append({'t0':t0,'f':f}); print(f,t1-t0,flush=True)
D={'total':TOTAL,'seg':seg,'lines':lines,'quiz':quiz,'pics':pics,'tracks':tracks,'wake':wake,'nn':NN,'nc':NC}
open('data.js','w').write('window.FOCUS_DATA='+json.dumps(D,ensure_ascii=False)+';')
print('lignes',len(lines),'questions',len(quiz),'vagues',len(pics),'min de vague',sum(p[1]-p[0] for p in pics)/60)
