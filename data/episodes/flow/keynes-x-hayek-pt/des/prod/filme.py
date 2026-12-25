# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
# filme.py <saida.mp4> | filme.py folha t0 t1 passo : monta o video inteiro (49,97 s) sobre a musica
import sys,subprocess,os,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageOps
sys.path.insert(0,'prod')
from planos import LETRA
W,H,FPS=720,1280,24;DUR=49.97;F=os.environ.get('FONTE_INTER','/usr/share/fonts/opentype/inter/Inter-Black.otf')
COR={'k':(178,92,255),'h':(60,220,140),'p':(255,190,70)}
# (entra, clipe, comeco no clipe, velocidade, espelha) ; ajustado depois de ver cada clipe
from cortes import CL,PB,ALTO,ZOOM,ALTOZ,SEMTREMOR,AVANCA
def quadros(c):
    d=f'prod/clip/q/{c}';os.makedirs(d,exist_ok=True)
    if not os.listdir(d):
        src=next(p for p in (f'prod/clip/p720/{c}.mp4',f'prod/clip/p360/{c}.mp4') if os.path.exists(p))
        subprocess.run(['ffmpeg','-v','error','-y','-threads','2','-i',src,'-vf',f'scale={W}:{H}','-q:v','2',d+'/%03d.jpg'],check=True)
    return sorted(os.listdir(d))
Q={}
for c in {x[1] for x in CL}:
    try: Q[c]=quadros(c)
    except StopIteration: print('falta',c)
def texto(s,cor):
    f=ImageFont.truetype(F,74)
    while f.getlength(s)>W-70: f=ImageFont.truetype(F,f.size-2)
    x=(W-int(f.getlength(s)))//2;I=Image.new('RGBA',(W,190),(0,0,0,0));g=Image.new('RGBA',I.size,cor+(0,))
    ImageDraw.Draw(g).text((x,50),s,font=f,fill=cor+(255,),stroke_width=14,stroke_fill=cor+(255,));I.alpha_composite(g.filter(ImageFilter.GaussianBlur(13)))
    ImageDraw.Draw(I).text((x,50),s,font=f,fill=(255,255,255,255),stroke_width=7,stroke_fill=(12,10,20,255));return I
TX={(s,c):texto(s,COR[c]) for _,_,s,c in LETRA}
def quadro(i):
    t=i/FPS;e=[c for c in CL if c[0]<=t+1e-6][-1];_,c,ini,v,esp=e;q=Q.get(c)
    if not q: im=Image.new('RGB',(W,H),(60,20,20));ImageDraw.Draw(im).text((40,300),c,font=ImageFont.truetype(F,60),fill='white')
    else: im=Image.open(f'prod/clip/q/{c}/'+q[min(len(q)-1,int((ini+(t-e[0])*v)*24+1e-6))]).convert('RGB')
    if esp: im=im.transpose(Image.FLIP_LEFT_RIGHT)
    if round(e[0],3) in ZOOM:
        z,cx,cy=ZOOM[round(e[0],3)];z+=AVANCA.get(round(e[0],3),0)*(t-e[0]);w,h=W/z,H/z;x=min(max(cx*W-w/2,0),W-w);y=min(max(cy*H-h/2,0),H-h);im=im.resize((W,H),Image.LANCZOS,box=(x,y,x+w,y+h))
    if any(a<=t<z for a,z in PB): im=ImageOps.autocontrast(ImageOps.grayscale(im),cutoff=12).point(lambda p:0 if p<105 else 255).convert('RGB')
    s=max(0,1-(t-e[0])/.22)
    if s>0 and round(e[0],2) not in SEMTREMOR and c not in ('padeira','pote','olha','sapato','fachada','gelo','pedreira') and t>0.3:
        z=1+.06*s;dx=10*s*math.sin(i*2.6);dy=10*s*math.cos(i*3.4);w,h=W/z,H/z;x=min(max((W-w)/2+dx,0),W-w);y=min(max((H-h)/2+dy,0),H-h);im=im.resize((W,H),Image.BICUBIC,box=(x,y,x+w,y+h))
    for a,z,s_,c_ in LETRA:
        if a<=t<z:
            M=TX[(s_,c_)];r=min(1,(t-a)/.1) if t>.2 else 1;k=1.10-.10*r
            if r<1: M=M.resize((int(W*k),int(190*k)))
            im.paste(M,((W-M.width)//2,int(H*(ALTOZ.get(round(e[0],3),ALTO.get(c,.66))))-(M.height-190)//2),M)
    return im
if __name__=='__main__':
    if sys.argv[1]=='folha':
        a,z,p=map(float,sys.argv[2:5]);ts=[];x=a
        while x<z-1e-6: ts.append(x);x+=p
        S=Image.new('RGB',(10*200,-(-len(ts)//10)*356))
        for n,x in enumerate(ts):
            m=quadro(int(x*FPS+.01)).resize((200,356));ImageDraw.Draw(m).text((4,2),f'{x:.2f}',fill='yellow');S.paste(m,((n%10)*200,(n//10)*356))
        S.save(f'prod/ff_{a:g}.jpg',quality=88);sys.exit()
    # faixa: filme.py parte a b saida  -> so imagem, para renderizar em paralelo
    a,b,s=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
    p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-threads','3','-c:v','libx264','-preset','veryfast','-crf','17','-pix_fmt','yuv420p',s],stdin=subprocess.PIPE)
    for i in range(a,b): p.stdin.write(quadro(i).tobytes())
    p.stdin.close();p.wait();print('pronto',s)
