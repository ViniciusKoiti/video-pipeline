# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
# efeitos.py : som dos proprios clipes, nos mesmos trechos e velocidades do corte (sem as cenas em que ha rosto cantando)
import subprocess,sys;sys.path.insert(0,'prod')
from cortes import CL
MUDO={'padeira','olha','pote'};DUR=49.97
ins=[];fl=[];lab='';k=0
for n,(e,c,i,v,f) in enumerate(CL):
    z=(CL[n+1][0] if n+1<len(CL) else DUR);d=z-e
    if c in MUDO: continue
    ins+=['-i',f'prod/clip/p360/{c}.mp4'];at=v;t=[]
    while at>2: t.append('atempo=2');at/=2
    while at<.5: t.append('atempo=0.5');at/=.5
    t.append(f'atempo={at:.4f}')
    fl.append(f"[{k}:a]aresample=48000,atrim={i:.4f}:{i+d*v:.4f},asetpts=PTS-STARTPTS,{','.join(t)},atrim=0:{d:.4f},afade=t=in:d=0.02,afade=t=out:st={max(0,d-.06):.4f}:d=0.06,adelay={int(e*1000)}:all=1[a{k}]");lab+=f'[a{k}]';k+=1
subprocess.run(['ffmpeg','-v','error','-y',*ins,'-filter_complex',';'.join(fl)+f';{lab}amix=inputs={k}:duration=longest:normalize=0,apad=whole_dur={DUR},atrim=0:{DUR}[o]','-map','[o]','-ar','48000','prod/efeitos_filme.wav'],check=True);print('efeitos ok',k)
