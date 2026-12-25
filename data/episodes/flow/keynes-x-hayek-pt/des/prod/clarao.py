# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
# clarao.py video : conta claroes por segundo (regra usual: ate 3 por segundo em mais de 1/4 da tela)
import sys,subprocess,numpy as np
v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-threads','3','-i',sys.argv[1],'-vf','scale=36:64,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,64*36).astype(float)
L=(v/255)**2.2
def trans(x):  # mudancas de luz alternadas >=10% onde o lado escuro <0.8
    n=[];ref=x[0];d=0
    for i,a in enumerate(x[1:],1):
        if d>=0 and a>ref: ref=a if d>0 else ref
        if d<=0 and a<ref: ref=a if d<0 else ref
        if a-ref>=.1 and min(a,ref)<.8 and d<=0: n.append(i);d=1;ref=a
        elif ref-a>=.1 and min(a,ref)<.8 and d>=0: n.append(i);d=-1;ref=a
    return n
M=np.zeros((len(L),L.shape[1]),bool)
for p in range(L.shape[1]):
    for i in trans(L[:,p]): M[i,p]=True
pior=[]
for i in range(len(L)-24):
    f=(M[i:i+24].sum(0)//2); pior.append(((f>3).mean(),(f>=3).mean()))
pior=np.array(pior);j=pior[:,0].argmax()
t0=float(sys.argv[2]) if len(sys.argv)>2 else 0
print('quadros',len(L),'pior area com mais de 3 claroes/s: %.1f%%'%(100*pior[:,0].max()))
i=0
while i<len(pior):
    if pior[i,0]>.08:
        k=i
        while k<len(pior) and pior[k,0]>.08:k+=1
        print('  janela %.2f a %.2f s: ate %.0f%% da tela'%(t0+i/24,t0+k/24+1,100*pior[i:k,0].max()));i=k
    i+=1
