# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
"""Motor de montagem: tela virtual 720x1280 multiplicada por S. Tudo em numpy uint8/float32 e PIL."""
import os,math,functools,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
S=float(os.environ.get('S','0.75'));W,H=round(720*S),round(1280*S);FPS=24
D='prod/img/';F2=os.environ.get('FONTE_INTER','/usr/share/fonts/opentype/inter/Inter-Black.otf')
LIL,VER,BR,PT,OURO=(186,120,255),(60,224,170),(255,255,255),(14,12,24),(255,206,84)
@functools.lru_cache(None)
def fonte(n):return ImageFont.truetype(F2,max(6,round(n*S)))
@functools.lru_cache(40)
def img(n):
    for p in (f'prod/cheio/{n}.jpg',f'{D}{n}.jpg',f'flow/{n}.jpg'):
        if os.path.exists(p):
            i=Image.open(p).convert('RGB');k=max(W*1.5/i.width,H*1.5/i.height)
            if k<.9:i=i.resize((round(i.width*k),round(i.height*k)),Image.LANCZOS)
            return i
    raise FileNotFoundError(n)
@functools.lru_cache(24)
def pasta(c):
    d=f'prod/clip/{c}';return sorted(f'{d}/{x}' for x in os.listdir(d) if x.endswith('.jpg')) if os.path.isdir(d) else []
@functools.lru_cache(6)
def _qd(p):return Image.open(p).convert('RGB')
def clipe(c,seg):
    q=pasta(c);return _qd(q[min(len(q)-1,max(0,round(seg*FPS)))])
def cam(i,z=1.,x=.5,y=.5,dx=0.,dy=0.,rot=0.):
    """recorte com aproximacao z centrado em (x,y); dx,dy em px virtuais (tremor)"""
    w,h=i.size;bw=min(w,h*W/H)/z;bh=bw*H/W;cx=x*w-dx/720*bw;cy=y*h-dy/1280*bh
    cx=min(max(cx,bw/2),w-bw/2);cy=min(max(cy,bh/2),h-bh/2)
    if rot:i=i.rotate(rot,Image.BILINEAR,center=(cx,cy))
    return i.resize((W,H),Image.BICUBIC if S>1 else Image.BILINEAR,box=(cx-bw/2,cy-bh/2,cx+bw/2,cy+bh/2))
def pt(x,y,z=1.,cx=.5,cy=.5):
    """ponto da imagem (0-1) para a tela virtual, com a mesma camera"""
    cx=min(max(cx,.5/z),1-.5/z);cy=min(max(cy,.5/z),1-.5/z);return ((x-cx)*z+.5)*720,((y-cy)*z+.5)*1280
def lim(v,a=0.,b=1.):return max(a,min(b,v))
def sub(t,a,b):return lim((t-a)/(b-a)) if b>a else float(t>=a)
def suave(p):return p*p*(3-2*p)
def fora(p):return 1-(1-p)**3
def mola(p):return 1+2.2*(p-1)**3+1.2*(p-1)**2 if p<1 else 1.
@functools.lru_cache(64)
def mascara(nome,pol,bl=.012,w=270,h=480):
    m=Image.new('L',(w,h),0);d=ImageDraw.Draw(m)
    for p in pol:d.polygon([(a*w,b*h) for a,b in p],fill=255)
    return m.filter(ImageFilter.GaussianBlur(bl*w)) if bl else m
def mistura(a,b,m,f=1.):
    """b sobre a, com mascara L (qualquer tamanho) vezes f"""
    if f<=0:return a
    if m is None:return Image.blend(a,b,lim(f))
    m=m if m.size==(W,H) else m.resize((W,H),Image.BILINEAR)
    if f<1:m=m.point(lambda v:int(v*f))
    return Image.composite(b,a,m)
def cor(i,c,f):return Image.blend(i,Image.new('RGB',i.size,c),lim(f)) if f>0 else i
def brilho(i,f):return i.point(lambda v:min(255,int(v*f))) if abs(f-1)>.004 else i
def tremor(t,am,sem=0):
    k=int(t*FPS);r=np.random.default_rng(k*7+sem);return tuple((r.random(2)-.5)*2*am)
def pancada(t,t0,am=26,dur=.42,sem=0):
    p=(t-t0)/dur;return tremor(t,am*(1-p)**2,sem) if 0<=p<1 else (0.,0.)
@functools.lru_cache(8)
def _linhas(sem,n,cx,cy,r0):
    k=2;m=Image.new('L',(360*k//2,640*k//2),0);w,h=m.size;d=ImageDraw.Draw(m);r=np.random.default_rng(sem)
    for a in np.sort(r.random(n)*2*math.pi):
        l=(.004+.016*r.random());q=r0*(1+.5*r.random());R=1.3*h
        X,Y=cx*w,cy*h;d.polygon([(X+math.cos(a)*q*h,Y+math.sin(a)*q*h),(X+math.cos(a-l)*R,Y+math.sin(a-l)*R),(X+math.cos(a+l)*R,Y+math.sin(a+l)*R)],fill=255)
    return m
def linhas(i,t,f=.6,c=BR,cx=.5,cy=.5,r0=.3,n=70):
    """linhas de velocidade, trocadas a cada 2 quadros"""
    return mistura(i,Image.new('RGB',(W,H),c),_linhas(int(t*FPS/2)%4,n,cx,cy,r0),f)
def anel(i,x,y,p,c=OURO,R=560,g=26):
    if not 0<p<1:return i
    m=Image.new('L',(W//2,H//2),0);d=ImageDraw.Draw(m);k=S/2;r=R*fora(p)*k;e=max(1,g*(1-p)*k);d.ellipse([x*k-r,y*k-r*.55,x*k+r,y*k+r*.55],outline=int(230*(1-p)),width=round(e)+1)
    return mistura(i,Image.new('RGB',(W,H),c),m.filter(ImageFilter.GaussianBlur(1.5*S)))
@functools.lru_cache(16)
def _bolinha(r,c):
    n=r*6;y,x=np.mgrid[0:n,0:n]-(n-1)/2.;q=np.sqrt(x*x+y*y)/r;a=np.exp(-q*q*1.1)*.75+np.clip(1.2-q,0,1);return (np.clip(a,0,1)[...,None]*np.array(c,np.float32))
def luz(i,pts):
    """pontos de luz somados: (x,y,raio,cor,forca) em px virtuais"""
    a=np.asarray(i).astype(np.float32)
    for x,y,r,c,f in pts:
        r=max(1,round(r*S));b=_bolinha(r,c);n=b.shape[0];X,Y=round(x*S-n/2),round(y*S-n/2);x0,y0,x1,y1=max(0,X),max(0,Y),min(W,X+n),min(H,Y+n)
        if x1>x0 and y1>y0:a[y0:y1,x0:x1]+=b[y0-Y:y1-Y,x0-X:x1-X]*f
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def faiscas(i,t,t0,x,y,n=40,v=620,g=900,dur=.9,c=OURO,sem=1,r=5,ab=(0,2*math.pi)):
    p=t-t0
    if not 0<=p<dur:return i
    q=np.random.default_rng(sem);a=ab[0]+q.random(n)*(ab[1]-ab[0]);k=v*(.3+.7*q.random(n));d=dur*(.5+.5*q.random(n))
    return luz(i,[(x+math.cos(a[j])*k[j]*p,y+math.sin(a[j])*k[j]*p+g*p*p/2,r*(.6+.8*((j*37)%10)/10),c,1-p/d[j]) for j in range(n) if p<d[j]])
def estrela(i,x,y,r,f,c=BR):
    """brilho de quatro pontas com borda suave"""
    if f<=0 or r<1:return i
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);X,Y,R=x*S,y*S,r*S;e=R*.09
    for a,b in ((R,e),(e,R)):d.polygon([(X-a,Y),(X,Y-b),(X+a,Y),(X,Y+b)],fill=255)
    q=(max(0,int(X-2*R)),max(0,int(Y-2*R)),min(W,int(X+2*R)+1),min(H,int(Y+2*R)+1))
    if q[2]<=q[0] or q[3]<=q[1]:return i
    k=m.crop(q);g=k.filter(ImageFilter.GaussianBlur(max(1,R*.10)));k=ImageChops.lighter(k.filter(ImageFilter.GaussianBlur(.6*S)),g.point(lambda v:min(255,int(v*1.6))));k=k.point(lambda v:int(v*min(1,f)));i=i.copy();i.paste(Image.new('RGB',k.size,c),q[:2],k);return i
def aura(i,t,qual,f=.5):
    """faz a aura ja desenhada pulsar: so os pontos saturados e claros da cor dela"""
    a=np.asarray(i).astype(np.float32);R,G,B=a[...,0],a[...,1],a[...,2]
    m=np.clip((np.minimum(R,B)-G-60)/60,0,1)*np.clip((B-190)/40,0,1) if qual=='l' else np.clip((G-R-70)/60,0,1)*np.clip((G-150)/50,0,1)
    s=Image.fromarray((m*255).astype(np.uint8)).resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(7*S)).resize((W,H),Image.BILINEAR)
    k=f*(.55+.45*math.sin(t*19)+.25*math.sin(t*47));c=np.array(LIL if qual=='l' else VER,np.float32)
    return Image.fromarray(np.clip(a+(np.asarray(s,np.float32)/255*max(0,k))[...,None]*c,0,255).astype(np.uint8))
def pb(i,inv=False):
    """quadro de impacto preto e branco"""
    g=i.convert('L').point(lambda v:255 if v>92 else 0);g=ImageChops.invert(g) if inv else g;return g.convert('RGB')
# ---------------- letras e barras ----------------
@functools.lru_cache(200)
def etiqueta(s,n,c,b=6,larg=9999):
    f=fonte(n)
    while f.getlength(s)>larg*S and n>16:n-=2;f=fonte(n)
    e=max(1,round(b*S));w=round(f.getlength(s))+4*e+4;h=round(n*S*1.5)+4*e;m=Image.new('RGBA',(w,h),(0,0,0,0));d=ImageDraw.Draw(m)
    d.text((w/2+2*S,h/2+3*S),s,font=f,fill=PT,anchor='mm',stroke_width=e,stroke_fill=PT);d.text((w/2,h/2),s,font=f,fill=c,anchor='mm',stroke_width=e,stroke_fill=PT);return m
def cola(i,m,x,y,z=1.,op=1.,rot=0.):
    if op<=0 or z<=.02:return
    if abs(z-1)>.004:m=m.resize((max(1,round(m.width*z)),max(1,round(m.height*z))),Image.BICUBIC)
    if rot:m=m.rotate(rot,Image.BICUBIC,expand=True)
    if op<1:m=m.copy();m.putalpha(m.getchannel('A').point(lambda v:int(v*op)))
    i.paste(m,(round(x*S-m.width/2),round(y*S-m.height/2)),m)
def frase(i,t,t0,t1,ls,c=BR,y=None,n=50):
    if not t0<=t<t1:return
    y=y or (930 if len(ls)>1 else 962);z=.72+.28*mola(sub(t,t0,t0+.2));op=min(1,sub(t,t0-.01,t0+.08))*(1-sub(t,t1-.1,t1))
    for k,l in enumerate(ls):cola(i,etiqueta(l,n,c,7,580),336,y+62*k,z,op)
def golpe(i,t,t0,t1,nome,c):
    """nome entra grande no meio e sobe para o lugar pequeno"""
    if not t0<=t<t1:return
    p=suave(sub(t,t0+.85,t0+1.1));ent=mola(sub(t,t0,t0+.22));z=(1-p)*1.18*(1.9-.9*ent)+p*.74;tr=tremor(t,5*(1-sub(t,t0,t0+.5)),3)
    c=tuple(min(255,q+round(50*(p>.5))) for q in c)
    cola(i,etiqueta(nome,74,c,9,555),(350*(1-p)+360*p)+tr[0],(282*(1-p)+264*p)+tr[1],z,min(1,sub(t,t0-.02,t0+.1))*(1-sub(t,t1-.12,t1)),rot=3*(1-p))
@functools.lru_cache(4)
def _grad(_):
    y=np.linspace(0,1280,H);g=175*np.clip(1-y/330,0,1)+185*np.clip((y-820)/460,0,1);return Image.fromarray(np.repeat(g[:,None],W,1).astype(np.uint8))
@functools.lru_cache(6)
def rosto(q):
    """carinha da barra"""
    i=img('h1' if q==0 else 'h3');w,h=i.size;x,y,l=((.56,.235,.30) if q==0 else (.52,.44,.30));l*=w;f=i.crop((round(x*w-l/2),round(y*h-l*.42),round(x*w+l/2),round(y*h+l*.58)));n=round(74*S);f=f.resize((n,n),Image.LANCZOS)
    m=Image.new('L',(n*2,n*2),0);ImageDraw.Draw(m).ellipse([3,3,2*n-4,2*n-4],fill=255);o=Image.new('RGBA',(n+round(8*S),)*2,(0,0,0,0));d=ImageDraw.Draw(o);d.ellipse([0,0,o.width-1,o.height-1],fill=BR);o.paste(f,(round(4*S),)*2,m.resize((n,n),Image.LANCZOS));return o
def hud(i,t,vk,vh,fk,fh,ent=1.,tk=99.,th=99.):
    """vk,vh vida mostrada; fk,fh rastro branco; tk,th segundos desde a ultima pancada"""
    d=ImageDraw.Draw(i);sh=-150*(1-fora(ent))
    for lado,nome,lema,v,r,c,q in ((0,'KEYNES','GASTA PRA GIRAR',vk,fk,LIL,tk),(1,'HAYEK','GUARDA PRA CRESCER',vh,fh,VER,th)):
        tx,ty=tremor(t,12*(1-q/.35),lado) if q<.35 else (0,0);ty+=sh;x0,x1=(24,326) if lado==0 else (394,696);y=138+ty;k=14;x0+=tx;x1+=tx
        P=lambda a,b,ya,yb:[(u*S,w*S) for u,w in ([(a+k,ya),(b+k,ya),(b,yb),(a,yb)] if lado==0 else [(a-k,ya),(b-k,ya),(b,yb),(a,yb)])]
        d.polygon(P(x0-4,x1+4,y-5,y+39),fill=(255,90,90) if q<.14 else BR);d.polygon(P(x0,x1,y,y+34),fill=(38,30,52))
        for val,co in ((r,(255,255,255)),(v,c if v>10.5 else ((255,70,70) if int(t*4)%2 else (255,130,110)))):
            if val>.3:
                L=(x1-x0)*val/100;a,b=(x1-L,x1) if lado==0 else (x0,x0+L);d.polygon(P(a,b,y,y+34),fill=co)
        L=(x1-x0)*v/100;a,b=(x1-L,x1) if lado==0 else (x0,x0+L);cl=tuple(min(255,q2+60) for q2 in c)
        if v>10.5:d.polygon([(p[0],p[1]) for p in P(a+(9 if lado==0 else -9),b+(9 if lado==0 else -9),y+4,y+12)],fill=cl)
        nx=etiqueta(nome,40,BR,5);lx=etiqueta(lema,27,tuple(min(255,q2+45) for q2 in c),4);e=S
        cola(i,nx,(x0+12+nx.width/e/2-10) if lado==0 else (x1-12-nx.width/e/2+10),y-28);cola(i,lx,(x0+8+lx.width/e/2-8) if lado==0 else (x1-8-lx.width/e/2+8),y+60)
        cola(i,etiqueta(str(round(v)),30,BR,4),x1-52 if lado==0 else x0+52,y+17)
    cola(i,etiqueta('VS',38,(255,210,70),6),360,155+sh)
