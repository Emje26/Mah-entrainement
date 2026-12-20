#!/usr/bin/env python3
"""Hypnose d'apprentissage : orthographe, 15 min. Fabrique audio/guide.mp3 et data.js (texte affiché, synchronisé)."""
import json, subprocess, numpy as np, soundfile as sf, sherpa_onnx
M='/home/claude/build/vits-piper-fr_FR-tom-medium'; TARGET=900
tts=sherpa_onnx.OfflineTts(sherpa_onnx.OfflineTtsConfig(model=sherpa_onnx.OfflineTtsModelConfig(vits=sherpa_onnx.OfflineTtsVitsModelConfig(model=f'{M}/fr_FR-tom-medium.onnx',lexicon='',tokens=f'{M}/tokens.txt',data_dir=f'{M}/espeak-ng-data',length_scale=1.2,noise_scale=.45,noise_scale_w=.7),num_threads=2)))
SR=tts.generate('a',sid=0,speed=1.0).sample_rate
# (parole, texte affiché, silence après, type)   [mot] = mis en valeur à l'écran
ST=[]
def s(say,show,gap=1.2,kind='t'): ST.append([say,show,gap,kind])
def regle(n,titre,r,ex,quiz,ancre):
    s(f"Règle {n}.",f"Règle {n} · {titre}",.8,'h')
    for say,show in r: s(say,show,1.6)
    for say,show in ex: s(say,show,1.4)
    s("À toi. Réponds dans ta tête.","À toi",.6,'h')
    for q,qs,a,as_ in quiz:
        s(q,qs,3.6,'q'); s(a,as_,1.6,'a')
    s("Encore. "+r[1][0],r[1][1],1.4)
    for q,qs,a,as_ in quiz[::-1]:
        s(q,qs,2.6,'q'); s(a,as_,1.2,'a')
    for say,show in ex: s(say,show,1.0)
    s(ancre[0],ancre[1],2.6,'k')
s("Installe-toi. Regarde la boule. Inspire quand elle grandit. Expire quand elle se resserre.","Regarde la boule",7)
s("À chaque expiration, tes épaules descendent.","",8)
s("Tes paupières deviennent lourdes. Garde-les ouvertes juste assez pour lire.","",8)
s("Ton esprit devient calme, et très attentif. Tout ce que tu vas entendre s'imprime.","",7)
s("Huit règles. Huit tests. Tu les écoutes, tu les vois, tu réponds dans ta tête.","8 règles · 8 tests",4)
regle("un","é ou er",
 [("Participe ou infinitif. Remplace par vendre, ou par vendu.","Remplace par [vendre] ou [vendu]"),("Si vendre marche, écris E, R. Si vendu marche, écris É.","vendre → [er]   ·   vendu → [é]")],
 [("Il va manger. Il va vendre. E, R.","Il va mang[er] = il va [vendre]"),("Il a mangé. Il a vendu. É.","Il a mang[é] = il a [vendu]")],
 [("Elle veut travailler.","Elle veut travaill…","Elle veut vendre. E, R.","Elle veut travaill[er]"),("Ils ont travaillé.","Ils ont travaill…","Ils ont vendu. É.","Ils ont travaill[é]")],
 ("Vendre, vendu. C'est imprimé.","[vendre] · [vendu]"))
regle("deux","a ou à",
 [("A, ou À avec accent. Remplace par avait.","Remplace par [avait]"),("Si avait marche, pas d'accent. Sinon, accent.","avait marche → [a]   ·   sinon → [à]")],
 [("Il a faim. Il avait faim. Pas d'accent.","Il [a] faim = il [avait] faim"),("Il va à Paris. Il va avait Paris : impossible. Accent.","Il va [à] Paris")],
 [("Elle a raison.","Elle … raison","Elle avait raison. Pas d'accent.","Elle [a] raison"),("Je pense à toi.","Je pense … toi","Avait ne marche pas. Accent.","Je pense [à] toi")],
 ("Avait. C'est imprimé.","[avait]"))
regle("trois","et ou est",
 [("Et, ou est. Remplace par était.","Remplace par [était]"),("Si était marche, écris E, S, T. Sinon, E, T.","était marche → [est]   ·   sinon → [et]")],
 [("Il est grand. Il était grand. E, S, T.","Il [est] grand = il [était] grand"),("Grand et fort. Grand était fort : impossible. E, T.","grand [et] fort")],
 [("La copie est propre.","La copie … propre","La copie était propre. E, S, T.","La copie [est] propre"),("Le plan et l'exemple.","Le plan … l'exemple","Était ne marche pas. E, T.","Le plan [et] l'exemple")],
 ("Était. C'est imprimé.","[était]"))
regle("quatre","ou ou où",
 [("Ou, ou bien où avec accent. Remplace par ou bien.","Remplace par [ou bien]"),("Si ou bien marche, pas d'accent. Sinon, c'est un lieu ou un moment : accent.","ou bien marche → [ou]   ·   lieu, moment → [où]")],
 [("Thé ou café. Thé ou bien café. Pas d'accent.","thé [ou] café = thé [ou bien] café"),("La ville où je vis. Un lieu. Accent.","la ville [où] je vis")],
 [("Le jour où il est parti.","Le jour … il est parti","Un moment. Accent.","Le jour [où] il est parti"),("Vrai ou faux.","Vrai … faux","Vrai ou bien faux. Pas d'accent.","Vrai [ou] faux")],
 ("Ou bien. C'est imprimé.","[ou bien]"))
regle("cinq","ce ou se",
 [("Ce, ou se. Regarde le mot qui suit.","Regarde le mot qui suit"),("Devant un verbe : S, E. Devant un nom : C, E.","verbe → [se]   ·   nom → [ce]")],
 [("Il se lève. Lève est un verbe. S, E.","Il [se] lève"),("Ce livre. Livre est un nom. C, E.","[Ce] livre")],
 [("Elle se trompe.","Elle … trompe","Trompe est un verbe. S, E.","Elle [se] trompe"),("Ce matin.","… matin","Matin est un nom. C, E.","[Ce] matin")],
 ("Se lève, ce livre. C'est imprimé.","[se] lève · [ce] livre"))
regle("six","ces ou ses",
 [("Ces, ou ses. Demande-toi : les siens, ou ceux-là ?","[les siens] ou [ceux-là] ?"),("Les siens : S, E, S. Ceux-là : C, E, S.","les siens → [ses]   ·   ceux-là → [ces]")],
 [("Il range ses affaires. Les siennes. S, E, S.","Il range [ses] affaires"),("Ces jours-ci. Ceux-là. C, E, S.","[Ces] jours-ci")],
 [("Elle relit ses notes.","Elle relit … notes","Les siennes. S, E, S.","Elle relit [ses] notes"),("Ces exemples sont bons.","… exemples sont bons","Ceux-là. C, E, S.","[Ces] exemples sont bons")],
 ("Les siens, ceux-là. C'est imprimé.","[les siens] · [ceux-là]"))
regle("sept","ont et sont",
 [("On, ont. Son, sont. Deux tests.","Deux tests"),("Si avaient marche : O, N, T. Si étaient marche : S, O, N, T.","avaient → [ont]   ·   étaient → [sont]")],
 [("Ils ont fini. Ils avaient fini. O, N, T.","Ils [ont] fini = ils [avaient] fini"),("Ils sont partis. Ils étaient partis. S, O, N, T.","Ils [sont] partis = ils [étaient] partis")],
 [("On a compris.","… a compris","Avaient ne marche pas. O, N.","[On] a compris"),("Son plan est clair.","… plan est clair","Étaient ne marche pas. S, O, N.","[Son] plan est clair")],
 ("Avaient, étaient. C'est imprimé.","[avaient] · [étaient]"))
regle("huit","l'accord du participe",
 [("Le participe passé. Regarde l'auxiliaire.","Regarde l'auxiliaire"),("Avec être, il s'accorde avec le sujet. Avec avoir, il ne s'accorde pas avec le sujet.","être → [accord avec le sujet]   ·   avoir → [pas d'accord avec le sujet]")],
 [("Elles sont parties. Être. Féminin pluriel : E, S.","Elles sont parti[es]"),("Elles ont mangé. Avoir. É, tout seul.","Elles ont mang[é]")],
 [("Elle est arrivée.","Elle est arriv…","Être, sujet féminin. É, E.","Elle est arriv[ée]"),("Ils ont chanté.","Ils ont chant…","Avoir. É, tout seul.","Ils ont chant[é]")],
 ("Être s'accorde. C'est imprimé.","[être] s'accorde"))
s("Maintenant, les huit tests, d'une traite.","Les 8 tests",1.5,'h')
for say,show in [("Vendre, vendu.","[vendre] · [vendu]"),("Avait.","[avait]"),("Était.","[était]"),("Ou bien.","[ou bien]"),("Se lève, ce livre.","[se] lève · [ce] livre"),("Les siens, ceux-là.","[les siens] · [ceux-là]"),("Avaient, étaient.","[avaient] · [étaient]"),("Être s'accorde.","[être] s'accorde")]: s(say,show,2.2,'k')
s("Encore une fois.","",1,'h')
for say,show in [("Vendre, vendu.","[vendre] · [vendu]"),("Avait.","[avait]"),("Était.","[était]"),("Ou bien.","[ou bien]"),("Se lève, ce livre.","[se] lève · [ce] livre"),("Les siens, ceux-là.","[les siens] · [ceux-là]"),("Avaient, étaient.","[avaient] · [étaient]"),("Être s'accorde.","[être] s'accorde")]: s(say,show,1.6,'k')
s("À partir de maintenant, chaque fois que tu écris un de ces mots, ta main s'arrête une demi-seconde. Tu fais le test. Tu écris juste.","Ta main s'arrête. Tu fais le test.",4)
s("Cela se fait tout seul. En copie, en concours, partout.","",4)
s("Je compte jusqu'à trois. Un. Tu respires plus fort. Deux. Tes yeux s'ouvrent grand. Trois.","1 · 2 · 3",1.5)
s("C'est imprimé. Prends une feuille, et écris une phrase pour chaque règle.","Une feuille. Une phrase par règle.",4)
clips=[np.array(tts.generate(x[0],sid=0,speed=1.0).samples,dtype=np.float32) for x in ST]
speech=sum(len(c) for c in clips)/SR; gaps=sum(x[2] for x in ST); k=(TARGET-4-speech)/gaps
print(f'{len(ST)} phrases, parole {speech:.0f}s, silences x{k:.2f}')
buf=np.zeros(int((TARGET+2)*SR),dtype=np.float32); t=3.0; ev=[]
for (say,show,gap,kind),c in zip(ST,clips):
    i=int(t*SR); buf[i:i+len(c)]+=c; ev.append({"t":round(t,2),"d":round(len(c)/SR,2),"x":show,"k":kind}); t+=len(c)/SR+gap*k
sf.write('/tmp/o.wav',buf/max(1e-6,np.abs(buf).max())*.9,SR)
subprocess.run(['ffmpeg','-y','-loglevel','error','-i','/tmp/o.wav','-af','asetrate=%d*0.93,aresample=44100,atempo=1.0752688'%SR,'-ac','1','-b:a','48k','audio/guide.mp3'],check=True)
open('data.js','w').write('window.ORTHO='+json.dumps({"total":round(t+1,1),"ev":ev},ensure_ascii=False)+';\n')
print('total',round((t+1)/60,2),'min')
