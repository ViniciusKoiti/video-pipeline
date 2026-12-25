# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
# picos.py clipe... : instantes de impacto (salto de imagem e batida do som) de cada clipe
import sys,subprocess,numpy as np
for c in sys.argv[1:]:
    f=f'prod/clip/p360/{c}.mp4'
    v=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-threads','2','-i',f,'-vf','scale=36:64,format=gray','-f','rawvideo','-'],capture_output=True).stdout,np.uint8).reshape(-1,64,36).astype(float)
    d=np.r_[0,np.abs(np.diff(v,axis=0)).mean((1,2))]
    a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar','12000','-f','f32le','-'],capture_output=True).stdout,np.float32)
    n=500;r=np.sqrt((a[:len(a)//n*n].reshape(-1,n)**2).mean(1)+1e-9);o=np.r_[0,np.maximum(0,np.diff(np.log(r)))]*r**.5
    def top(x,k,g,fps):
        x=x.copy();s=[]
        for _ in range(k):
            i=int(x.argmax());s.append((round(i/fps,2),round(float(x[i]),2)));x[max(0,i-g):i+g+1]=0
        return sorted(s)
    print(f'{c:9s} {len(v)/24:.2f}s media {v.mean():.0f} | imagem',top(d,5,4,24),'| som',[t for t,_ in top(o,5,4,24)])
