# ruff: noqa  (script de montagem guardado como rodou, em linhas compactas)
"""Keynes x Hayek: cenas na grade de 96 batidas (0,3125 s por meia batida)."""
import sys,subprocess,json
sys.path.insert(0,'prod')
from motor import *
from motor import _grad
N={'abre':'h2','moeda':'h1','bolha':'h3','cidade':'r1_3','escura':'r2_3','torneira':'r2_2','bolhona':'r2_1','estouro':'r2_4','rua':'r1_2','rua_esc':'r3_3','rua_gelo':'r3_2','obra':'r1_1','tronco':'r3_1','chute':'r1_4'}
N.update(json.load(open('prod/nomes.json')))
G=lambda n:img(N[n])
C=json.load(open('prod/clipes.json'))   # cena -> [pasta, segundo do clipe que casa com o tempo-ancora, tempo-ancora, velocidade]
def V(c,t,reserva):
    if c in C and pasta(C[c][0]):q=C[c];return clipe(q[0],q[1]+(t-q[2])*q[3]),True
    return G(reserva),False
Q=lambda x0,y0,x1,y1:((x0,y0),(x1,y0),(x1,y1),(x0,y1))
BAIRROS=[(Q(0,.30,1,.455),),(Q(0,.455,.40,.60),),(Q(.40,.455,1,.70),),(Q(0,.60,.50,1),),(Q(.50,.70,1,1),)]
JANELA=(Q(.66,.755,.96,.955),)
LOJAS=[(Q(0,0,.235,1),),(Q(.235,0,.36,1),),(Q(.36,0,.62,1),),(Q(.62,0,.755,1),),(Q(.755,0,1,1),)]
PORTA=[(.12,.68),(.29,.66),(.50,.65),(.70,.66),(.88,.68)]
def apaga(a,b,t,ts,reg,dur=.10,z=1.,x=.5,y=.5,**k):
    """troca a por b regiao por regiao, uma em cada tempo de ts, com uma piscada"""
    A,B=cam(a,z,x,y,**k),cam(b,z,x,y,**k)
    for i,q in enumerate(ts):
        f=sub(t,q,q+dur);f=f if f in(0,1) else (f*.6+.4*(int(t*FPS)%2))
        if f>0:A=mistura(A,B,cam(mascara(f'r{len(reg)}{i}',reg[i],.02).convert('RGB'),z,x,y,**k).convert('L'),f)
    return A
MB=.3125
def razao(i,ts,t,reg,k,tr,lit='estouro',esc='escura_fechada',z=1.,x=.5,y=.5,dur=.09,quente=None,ref=None):
    """apaga as janelas em cima de imagem em movimento: multiplica pela razao entre a cidade escura e a acesa"""
    fs=[sub(t,q,q+dur) for q in ts]
    if max(fs)<=0:return i
    a=np.asarray(i).astype(np.float32);L=np.asarray(cam(G(lit),z,x,y,*tr),np.float32);R=np.clip((np.asarray(cam(G(esc),z,x,y,*tr),np.float32)+6)/(L+6),.12,1.)
    o=a if ref is None else np.asarray(ref).astype(np.float32);fr=np.clip((o[...,2]-L[...,2]-45)/40,0,1)*np.clip((o.max(2)-o.min(2)-18)/25,0,1)*np.clip((o[...,2]-o[...,0]*.8)/20,0,1);fr=np.asarray(Image.fromarray((fr*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(2)),np.float32)[...,None]/255;R=R+(1-R)*fr   # poupa a aura, que passa na frente da cidade
    if quente:   # nas partes so de cidade, apaga tambem o resto de luz amarela
        q=np.asarray(cam(mascara('q'+k,quente,.012).convert('RGB'),z,x,y,*tr).convert('L').resize((W,H)),np.float32)[...,None]/255*(1-fr);lu=a.mean(2,keepdims=True);w=np.clip((a[...,:1]-a[...,2:]-4)/34,0,1)*q
        E=a*R*(1-w)+np.minimum(a*R,lu*np.array([.26,.33,.47],np.float32))*w
    else:E=a*R
    if quente:E=E*(1-.28*q)
    for j,f in enumerate(fs):
        if f>0:
            f=1 if f>=1 else f*.6+.4*(int(t*FPS)%2);m=np.asarray(cam(mascara(f'{k}{j}',reg[j],.02).convert('RGB'),z,x,y,*tr).convert('L').resize((W,H)),np.float32)[...,None]/255*f;a=a*(1-m)+E*m
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def acende(i,z,x,y):
    """reforca as luzes amarelas da cidade antes do apagao, para a queda aparecer"""
    a=np.asarray(i).astype(np.float32);q=np.asarray(cam(mascara('qf',SO_CIDADE,.012).convert('RGB'),z,x,y).convert('L').resize((W,H)),np.float32)[...,None]/255
    w=np.clip((a[...,:1]-a[...,2:]-12)/45,0,1)*np.clip((a[...,:1]-70)/70,0,1)*q;g=Image.fromarray((w[...,0]*255).astype(np.uint8)).resize((W//4,H//4)).filter(ImageFilter.GaussianBlur(5*S)).resize((W,H),Image.BILINEAR)
    return Image.fromarray(np.clip(a*(1+.75*w)+np.asarray(g,np.float32)[...,None]/255*np.array([120,78,26],np.float32),0,255).astype(np.uint8))
def cola2(i,s,x,y,op):
    i=i if i.size==(W,H) else i.resize((W,H));cola(i,etiqueta(s,44,(255,226,150),6),x,y,.7+.3*mola(op),op);return i
# ---- 1. apagao
APAGAR=[0,MB,2*MB,3*MB,3*MB]
def c1(t):
    if t<4*MB:
        z=1.0+.05*t;i,v=V('largo',t,'largo')
        if v:i0=cam(i,z,.5,.55);i=razao(acende(i0,z,.5,.55),APAGAR,t,FAIXAS,'f',(0,0),'largo','largo_esc',z,.5,.55,.12,SO_CIDADE,i0)
        else:i=aura(aura(apaga(G('largo'),G('largo_esc'),t,APAGAR,FAIXAS,.12,z,.5,.55),t,'l',.4),t,'v',.4)
        for k in range(5):
            if 0<=t-k*MB<.1:i=brilho(i,.86)
        return i
    p=(t-4*MB)/1.25;z=1.35+.6*suave(p);i=apaga(G('escura_fechada') if 'escura_fechada' in N else G('escura'),G('escura'),t,[4*MB],[JANELA],.1,z,.80,.86);x,y=pt(.835,.875,z,.80,.86)
    return luz(i,[(x-10,y,70+150*(1-sub(t,1.25,1.45)),(255,190,100),.28+.08*math.sin(t*31)+.45*(1-sub(t,1.25,1.42)))])
# ---- 2. moeda domino
def c2(t):
    if t<3.75:
        i,v=V('moeda',t,'moeda');i=cam(i,1.12+.04*(t-2.5),.5,.40,*pancada(t,2.5,14));i=i if v else aura(i,t,'l',.5)
        if t<2.75:i=linhas(i,t,.5*(1-(t-2.5)/.25),LIL,.5,.45,.34)
        return i
    i,v=V('chute',t,'chute');q=pancada(t,4.76,30,.24);i=cam(i,1.0+.12*sub(t,3.75,4.7)-.06*sub(t,4.76,4.85),.55,.5,*q)
    if t>4.76:i=linhas(i,t,.55,OURO,.72,.48,.22)
    if 4.755<=t<4.84:i=pb(i,t<4.79)
    return i
SOBE=.168
@functools.lru_cache(4)
def _pe(y0):
    y=np.linspace(0,1280,H);return Image.fromarray(np.repeat((np.clip((y-y0+90)/150,0,1)*190)[:,None],W,1).astype(np.uint8))
def rodape(i,y0):
    """escurece dali para baixo, onde o desenho foi completado"""
    return mistura(i,Image.new('RGB',(W,H),(8,6,18)),_pe(y0))
@functools.lru_cache(4)
def subida(n,f=.168):
    i=G(n);h=round(f*i.height);o=Image.new('RGB',i.size);o.paste(i.crop((0,h,i.width,i.height)),(0,0));o.paste(i.crop((0,i.height-h,i.width,i.height)).transpose(Image.FLIP_TOP_BOTTOM),(0,i.height-h));return o
def c3(t):
    ts=[5.46875+MB/2*k for k in range(5)];tr=pancada(t,5,34,.45);z=1.14-.12*suave(sub(t,5,5.9));cy=.60
    A=cam(subida('rua_moeda'),z,.5,cy,*tr);L=cam(subida('rua'),z,.5,cy,*tr);pts=[]
    for k in range(5):
        f=sub(t,ts[k]-.02,ts[k]+.09)
        if f>0:A=mistura(A,L,cam(mascara(f'l{k}',LOJAS[k],.03).convert('RGB'),z,.5,cy,*tr).convert('L'),min(1,f)*(1 if f>=1 else .7+.3*(int(t*FPS)%2)))
    M=cam(subida('rua_moeda'),z,.5,cy,*tr);x0,y0=pt(MOEDA_CHAO[0],MOEDA_CHAO[1]-SOBE,z,.5,cy)
    A=mistura(A,M,cam(mascara('chao',(Q(MOEDA_CHAO[0]-.2,MOEDA_CHAO[1]-SOBE-.075,MOEDA_CHAO[0]+.2,MOEDA_CHAO[1]-SOBE+.075),),.03).convert('RGB'),z,.5,cy,*tr).convert('L'),1)
    cam_=[(x0,y0-30)]+[pt(PORTA[k][0],PORTA[k][1]-SOBE,z,.5,cy) for k in range(5)]
    for k in range(5):
        a,b=(5.15 if k==0 else ts[k]-MB/2),ts[k]
        for e in range(6):
            p=(t-e*.018-a)/(b-a)
            if 0<=p<=1 and t>=a:
                X=cam_[k][0]*(1-p)+cam_[k+1][0]*p;Y=cam_[k][1]*(1-p)+cam_[k+1][1]*p-190*4*p*(1-p)*(.5 if k else .9);pts.append((X,Y,13-1.6*e,OURO,1.-.15*e))
        if 0<=t-ts[k]<.3:pts.append((*cam_[k+1],70*(1+2*(t-ts[k])),(255,190,90),.55*(1-(t-ts[k])/.3)))
    A=rodape(luz(A,pts) if pts else A,1110)
    for k in range(5):A=faiscas(A,t,ts[k],*cam_[k+1],n=16,v=330,g=700,dur=.5,sem=k+3,r=4)
    A=anel(A,x0,y0,(t-5)/.55);A=faiscas(A,t,5,x0,y0,60,900,1500,.8,sem=9,r=6,ab=(math.pi*1.05,math.pi*1.95))
    if t<5.045:A=pb(A,True)
    return cor(A,(255,236,190),(.75*(1-sub(t,5.08,5.25)) if t>=5.045 else 0))
def c4(t):
    if pasta('C'):
        if t<6.77:i=cam(clipe('C',.02+(t-6.25)*.62),1.04+.05*sub(t,6.25,6.77),.55,.52,*pancada(t,6.25,30,.5))
        else:i=cam(clipe('C2',2.28+(t-6.77)*.97),1.55+.05*(t-6.77),.62,.47)
    else:i=cam(G('empurrao'),1.03+.08*sub(t,6.25,7.5),.55,.55,*pancada(t,6.25,30,.5))
    i=linhas(i,t,.35*(1-sub(t,6.6,6.77)),(255,226,150),.0,.5,.55)
    return cor(i,(255,232,170),.8*(1-sub(t,6.25,6.42)))
# ---- 3. bolha
def c5(t):
    i=cam(G('bolha'),1.22-.12*fora(sub(t,7.5,8.75)),.5,.46,*pancada(t,7.5,12));i=aura(i,t,'v',.5)
    if t<7.75:i=linhas(i,t,.5*(1-(t-7.5)/.25),VER,.5,.42,.36)
    g=sub(t,8.0,8.35)
    if 0<g<1:
        x,y=pt(.60,.435,1.12,.5,.46);r=math.sin(g*math.pi);i=estrela(i,x-60+120*g,y+20-40*g,58*r,r)
    return i
def placa(i,z,x,y,tr,op=1.):
    X,Y=pt(*BANCO,z,x,y);cola(i,etiqueta('BANCO',30,(255,236,190),5),X+tr[0],Y+tr[1],z*.86,op);return i
RACHA=[[(.30,.245),(.335,.30),(.315,.345),(.37,.40),(.35,.46)],[(.335,.30),(.41,.315),(.45,.36)],[(.315,.345),(.25,.37),(.21,.43)],[(.37,.40),(.46,.43),(.50,.50),(.58,.52)],[(.35,.46),(.29,.52),(.30,.58)],[(.45,.36),(.55,.35),(.63,.29)],[(.63,.29),(.70,.33),(.80,.32)]]
def racha(i,t,z,x,y,tr):
    n=sub(t,11.875,11.95)*2+sub(t,12.1,12.45)*(len(RACHA)-2)
    if n<=0:return i
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m)
    for k,l in enumerate(RACHA):
        f=lim(n-k)
        if f>0:
            q=[tuple((a+b)*S for a,b in zip(pt(*u,z,x,y),tr)) for u in l];q=q[:max(2,round(1+f*(len(q)-1)))];d.line(q,fill=255,width=round(5*S),joint='curve')
    g=m.filter(ImageFilter.GaussianBlur(7*S));i=mistura(i,Image.new('RGB',(W,H),OURO),g,.9);return mistura(i,Image.new('RGB',(W,H),BR),m)
def c6(t):
    if t<11.25:
        i,v=V('torneira',t,'torneira');tr=tremor(t,2.5*sub(t,9.6,11.2));z=1.0
        if not v:i=Image.blend(G('torneira'),G('bolhona'),suave(sub(t,9.2,11.1)))
        return placa(cam(i,1.,.5,.5,*tr),1.,.5,.5,tr)
    z=1.0+.10*suave(sub(t,11.25,12.45));tr=pancada(t,11.875,10,.2,5) if t<12.1 else tremor(t,8*sub(t,12.1,12.5));i=cam(G('bolhona'),z,.45,.42,*tr)
    i=Image.blend(i,i.convert('L').convert('RGB'),.35*sub(t,11.25,11.5));return racha(placa(i,z,.45,.42,tr),t,z,.45,.42,tr)
def c7(t):
    tr=pancada(t,12.5,40,.6);i,v=V('estouro',t,'estouro');i=razao(cam(i,1.,.5,.5,*tr),[13.125,13.4375],t,[(Q(0,.30,.42,.60),),(Q(0,.60,.50,1),)],'z',tr)
    i=placa(i,1.,.5,.5,tr);i=i if v else faiscas(i,t,12.5,340,520,110,1150,900,1.25,(255,214,110),4,7);i=anel(i,340,560,(t-12.5)/.6,(255,230,170),760,34)
    if t<12.545:i=pb(i)
    elif t<12.59:i=pb(i,True)
    return cor(i,(255,240,205),(.85*(1-sub(t,12.62,12.85)) if t>=12.59 else 0))
def c8(t):
    if t<14.4625:
        i,v=V('cacos',t,'cacos');i=cam(i,1.04+.10*sub(t,13.75,14.4),.5,.42,*pancada(t,13.75,32,.5));i=faiscas(i,t,13.75,40,420,60,1300,700,.8,sem=12,r=6,ab=(-.7,.6))
        return cor(i,(255,236,190),.8*(1-sub(t,13.75,13.9)))
    i=cam(G('seco'),1.12+.05*(t-14.46),.5,.45);return i
# ---- 4. inverno
def c9(t):
    if t<15.9375:
        i=cam(G('ordem'),1.02+.10*fora(sub(t,15,16.2)),.5,.45,*pancada(t,15,14));i=aura(i,t,'l',.5)
        if t<15.25:i=linhas(i,t,.5*(1-(t-15)/.25),LIL,.5,.45,.34)
        g=sub(t,15.55,15.95)
        if 0<g<1:x,y=pt(*BIGODE,1.02+.10*fora(sub(t,15,16.2)),.5,.45);r=math.sin(g*math.pi);i=estrela(i,x,y,64*r,r,(255,240,190))
        return i
    f=sub(t,16.24,16.25);z=1.20+.10*sub(t,15.94,16.25)+.05*sub(t,16.25,17.5);tr=pancada(t,16.25,24,.3);a=cam(G('bolsa_aberta'),z,.5,.62,*tr);b=cam(G('bolsa_fechada'),z,.5,.62,*tr);i=mistura(a,b,None,f)
    if t>=16.25:i=linhas(i,t,.5*(1-sub(t,16.25,16.45)),(150,190,255),.5,.6,.32)
    return cor(i,(20,40,90),.22*sub(t,16.4,17.4))
@functools.lru_cache(1)
def _ruido():
    r=np.random.default_rng(5);a=sum(np.asarray(Image.fromarray((r.random((2**k*2,2**k))*255).astype(np.uint8)).resize((270,480),Image.BICUBIC),np.float32)/2**(k*.7) for k in range(2,8));a-=a.min();a/=a.max();y,x=np.mgrid[0:480,0:270];d=np.hypot((x/270-.5)*1.1,(y/480-.62)*1.25);return a*.35+(1-np.clip(d/.85,0,1))*.65
def gelo(i,j,p):
    n=_ruido();m=np.clip((p*1.25-n)/.07,0,1);b=np.clip(1-np.abs(p*1.25-n)/.05,0,1)*(0<p<1);i=mistura(i,j,Image.fromarray((m*255).astype(np.uint8)))
    return mistura(i,Image.new('RGB',(W,H),(214,242,255)),Image.fromarray((b*255).astype(np.uint8)),.9)
def neve(i,t,n=60,f=.8):
    r=np.random.default_rng(2);a=r.random((n,4));return luz(i,[(((a[k,0]*760+40*math.sin(t*1.3+k))%760)-20,(a[k,1]*1300+t*(90+150*a[k,2]))%1300-10,2+3*a[k,3],(210,235,255),f*(.4+.6*a[k,3])) for k in range(n)])
def c10(t):
    tr=pancada(t,17.5,26,.4);z=1.02+.05*(t-17.5);A=cam(G('rua'),z,.5,.55,*tr);E=cam(G('rua_esc'),z,.5,.55,*tr);A=cor(A,(40,90,170),.18*sub(t,17.5,17.7))
    for k,q in enumerate((18.125,18.4375)):
        for l in ((0,4),(1,2,3))[k]:A=mistura(A,E,cam(mascara(f'l{l}',LOJAS[l],.03).convert('RGB'),z,.5,.55,*tr).convert('L'),sub(t,q-.02,q+.07))
    A=gelo(A,cam(G('rua_gelo'),z,.5,.55,*tr),suave(sub(t,17.5,18.6)));A=neve(A,t)
    return cor(A,(215,240,255),.8*(1-sub(t,17.5,17.72)))
def c11(t):
    i,v=V('gelo',t,'gelo');tr=pancada(t,18.75,22,.35)
    if not v:tr=(tr[0]+2.6*(1 if int(t*FPS)%2 else -1),tr[1])
    z=1.10+.14*suave(sub(t,18.75,19.9));i=cam(i,z,.5,.44,*tr);i=neve(i,t,40,.6);return cor(i,(215,240,255),.75*(1-sub(t,18.75,18.95)))
# ---- 5. jardim
PINGO=[20.3125,20.9375,21.5625,22.1875]
@functools.lru_cache(2)
def estica(n,f):
    """sobe a imagem f da altura e estica a faixa de baixo para preencher"""
    i=G(n);h=round(f*i.height);o=Image.new('RGB',i.size);o.paste(i.crop((0,h,i.width,i.height)),(0,0));o.paste(i.crop((0,i.height-24,i.width,i.height-4)).resize((i.width,h+6),Image.BILINEAR),(0,i.height-h-6));return o
def c12b(t):
    z=1.04+.10*(t-20.625);tr=pancada(t,20.625,9,.2);i=rodape(cam(estica('enche',.08),z,.5,.5,*tr),1110);x,y=pt(*BOCA,z,.5,.5);p=[]
    for k in range(18):
        q=((t-20.6)*2.1+k/18)%1;l=k%3-1;X=x+l*(150*(1-q))+((k*.618)%1-.5)*46;p.append((X,y-190*(1-q)*(1 if l else 1.25),7,OURO,.75))
    i=luz(i,p+[(x,y,110+16*math.sin(t*23),(255,200,90),.30)]);return faiscas(i,t,20.9375,x,y,22,330,650,.45,sem=8,r=4,ab=(math.pi*1.1,math.pi*1.9))
def c12(t):
    if 20.625<=t<21.25 and 'enche' in N:return c12b(t)
    if t<21.875:
        i,v=V('regador',t,'regador');i=cam(i,1.30+.06*sub(t,20,21.875),.62,.475,*pancada(t,20,12))
        if t<20.25:i=linhas(i,t,.45*(1-(t-20)/.25),VER,.5,.45,.36)
        return aura(i,t,'v',.35)
    z=1.06+.10*suave(sub(t,21.875,22.45));tr=tremor(t,7*sub(t,22.0,22.5)**2);i=cam(G('obra'),z,.5,.66,*tr);x,y=pt(.51,.62,z,.5,.66);p=[]
    for k in range(26):
        q=((t-21.25)*1.7+k/26)%1;X=x+(((k*.618034)%1)*2-1)*88;p.append((X,120+(y-120)*q*q,8,OURO,.9*(q<.98)))
    p.append((x,y,120+20*math.sin(t*9),(255,196,80),.30+.40*sub(t,21.9,22.45)));i=luz(i,p)
    for q in PINGO:i=faiscas(i,t,q,x,y,14,260,600,.45,sem=int(q*10),r=4,ab=(math.pi,2*math.pi))
    return i
def c13(t):
    if t>=23.125 and 'gente' in N:
        z=1.03+.07*suave(sub(t,23.125,23.75));i=cam(subida('gente',.20),z,.5,.5,*pancada(t,23.125,8,.2));return cor(i,(255,240,205),.45*(1-sub(t,23.125,23.27)))
    i,v=V('tronco',t,'tronco');tr=pancada(t,22.5,38,.55)
    if not v:
        p=fora(sub(t,22.5,22.85));z=1.02;A=cam(G('obra'),z,.5,.5,*tr);B=cam(G('tronco'),z,.5,.5,*tr);yy=round(480*(.80-.85*p));m=Image.new('L',(270,480),0);ImageDraw.Draw(m).rectangle([45,yy,225,480],fill=255);i=mistura(A,B,m.filter(ImageFilter.GaussianBlur(7)))
        for k,q in enumerate((23.125,23.4375)):i=mistura(i,B,mascara(f'v{k}',((Q(0,.38,.20,.75),),(Q(.78,.38,1,.75),))[k],.02),sub(t,q-.02,q+.07))
    else:i=cam(i,1.,.5,.5,*tr)
    x,y=pt(.5,.62);i=faiscas(i,t,22.5,x,y,90,1100,1300,1.1,(190,255,150),21,6,(math.pi*1.05,math.pi*1.95));i=anel(i,x,y,(t-22.5)/.6,(180,255,170),700,32)
    if t<22.545:i=pb(i,True)
    return cor(i,(224,255,210),(.8*(1-sub(t,22.58,22.8)) if t>=22.545 else 0))
def c14(t):
    i,v=V('cipo',t,'cipo');z=(1.5 if v else 1.04)+.10*suave(sub(t,24.3,24.8));cx=.43 if v else .5;i=cam(i,z,cx,.40,*pancada(t,23.75,26,.4))
    x,y=pt(*FLOR,z,cx,.40);i=faiscas(i,t,24.68,x,y,14,330,250,.45,(255,240,190),31,3);return cor(i,(224,255,210),.75*(1-sub(t,23.75,23.95)))
# ---- 6 e 7
def meio(a,b,t,x):
    """tela dividida com faixa inclinada; x = posicao do corte 0-1"""
    m=Image.new('L',(W,H),0);d=ImageDraw.Draw(m);o=70*S;X=x*W;d.polygon([(X+o,0),(W+9,0),(W+9,H),(X-o,H)],fill=255);i=mistura(a,b,m);ImageDraw.Draw(i).line([(X+o,0),(X-o,H)],fill=BR,width=round(8*S));return i
def lado(n,q,z,tr,y=.44,t=None):
    """metade da tela: figura centrada na imagem, deslocada para o meio da metade q (0 esquerda, 1 direita)"""
    i=clipe(C[n][0],C[n][1]+(t-C[n][2])*C[n][3]) if t is not None and n in C and pasta(C[n][0]) else G(n)
    return ImageChops.offset(cam(i,z,.5,y,*tr),round((-.25 if q==0 else .25)*W),0)
def c15(t):
    q=sub(t,25,27.4);am=3+17*q*q;ab=1-fora(sub(t,25,25.22));a=lado('final_k',0,1.14+.10*q,tremor(t,am,1),t=t);b=lado('final_h',1,1.03+.10*q,tremor(t,am,2),t=t)
    a=aura(a,t,'l',.35+.35*q);b=aura(b,t,'v',.35+.35*q);a=linhas(a,t,.25+.35*q,(214,170,255),.25,.40,.30);b=linhas(b,t+.02,.25+.35*q,(150,255,215),.75,.40,.30)
    i=meio(a,b,t,.5+.5*ab*(1 if t<25.1 else .4));return cor(i,BR,.75*(1-sub(t,25,25.12))+.55*sub(t,27.2,27.5)**3)
def painel(n,q,z,x,y):return ImageChops.offset(cam(G(n),z,x,y),round((-.25 if q==0 else .25)*W),0)
def c16(t):
    if t<28.125:   # de perto: a flor de Hayek na moeda, o gelo de Keynes no regador
        z=2.42+.12*suave(sub(t,27.5,28.1));a=painel('final_k_flor' if t>=27.72 else 'final_k_boto',0,z,*PMOEDA);b=painel('final_h_sem' if t>=27.9 else 'final_h_nada',1,z,*PGELO);i=meio(a,b,t,.5)
        x,y=pt(*FLORM,z,*PMOEDA);i=estrela(i,x-180,y,110*math.sin(math.pi*sub(t,27.72,28.0)),.9,(255,250,220)) if 27.72<t<28.0 else i;i=faiscas(i,t,27.72,x-180,y,14,300,260,.4,(255,250,230),17,4)
        if t>=27.9:x,y=pt(*GELO,z,*PGELO);p=(t-27.9)/.225;cola(i,sprite(),x+180,y+(1400-y)*p*p,z/1.13,rot=60*p)
        return i
    a=lado('final_k_flor',0,1.24,(0,0));b=lado('final_h_sem',1,1.13,(0,0));i=meio(a,b,t,.5)
    if t<28.55:X=pt(*GELO,1.13,.5,.44)[0]+180;i=faiscas(i,t,28.125,X,CHAO,20,360,900,.4,(200,240,255),41,5,(math.pi,2*math.pi))
    return i
SPRITE=True
@functools.lru_cache(1)
def sprite():return Image.open('prod/cheio/gelo_sprite.png').resize((round(112*S),)*2,Image.LANCZOS)
def c17(t):
    return cam(G('empate'),1.0+.04*(t-28.75),.5,.5,*pancada(t,28.75,8,.2))
# ---- 8
def c18(t):
    if t<31.25:p=suave(sub(t,30,31.25));return cam(G('cidade_fim'),1.+.9*p,.5+.32*p,.5+.36*p)
    z=1.30+.06*(t-31.25);i=cam(G('ze'),z,.5,.70);x,y=pt(*VELA,z,.5,.70);return luz(i,[(x,y,95,(255,170,70),.22+.07*math.sin(t*29)+.04*math.sin(t*53))])
def c19(t):
    z=1.24+.08*suave(sub(t,32.5,34.9));tr=pancada(t,32.5,10,.12,2) if t<32.62 else pancada(t,32.62,14,.3);i=cam(G('apontam'),z,.5,.53,*tr)
    i=aura(aura(i,t,'l',.4),t,'v',.4)
    for k in range(4):
        q=33.75+MB*k
        if 0<=t-q<.12:i=brilho(i,1.12)
    return i
CENAS=[(0,c1),(2.5,c2),(5,c3),(6.25,c4),(7.5,c5),(8.75,c6),(12.5,c7),(13.75,c8),(15,c9),(17.5,c10),(18.75,c11),(20,c12),(22.5,c13),(23.75,c14),(25,c15),(27.5,c16),(28.75,c17),(30,c18),(32.5,c19)]
FAIXAS=BAIRROS;SO_CIDADE=(Q(.14,.30,.86,.465),Q(.43,.44,.62,.555),Q(.62,.44,.70,.53),Q(.385,.635,.565,.745),Q(.565,.68,.70,.745),Q(.30,.44,.45,.478),Q(.74,.44,.90,.50));MOEDA_CHAO=(.5,.80);BANCO=(.575,.492);BIGODE=(.62,.33);FLOR=(.385,.365);KX=.5;HX=.5;GELO=(.2,.5);CHAO=1010;VELA=(.45,.5);BOCA=(.5,.68);PMOEDA=(.40,.262);PGELO=(.60,.232);FLORM=(.435,.295)
tp=lambda v:tuple(map(tp,v)) if isinstance(v,list) else v
globals().update({k:tp(v) for k,v in json.load(open('prod/pontos.json')).items()})
def vida(t,ev):
    v=r=100.;q=99.
    for q0,de,para in ev:
        if t>=q0:v=de+(para-de)*fora(sub(t,q0,q0+.18));r=de+(para-de)*suave(sub(t,q0+.35,q0+.75));q=t-q0
    return v,r,q
def quadro(n):
    t=n/FPS;f=[c for a,c in CENAS if a<=t+1e-6][-1];i=f(t+1e-6);i=i if i.size==(W,H) else i.resize((W,H));i=mistura(i,Image.new('RGB',(W,H),(8,6,18)),_grad(0));t+=1e-6
    vk,fk,qk=vida(t,[(13.75,100,40),(23.75,40,10)]);vh,fh,qh=vida(t,[(6.25,100,70),(18.75,70,10)])
    if t<30:hud(i,t,vk,vh,fk,fh,1.,qk,qh)
    elif t<30.3:hud(i,t,vk,vh,fk,fh,1-sub(t,30,30.3),99,99)
    T=lambda *a,**k:frase(i,t,*a,**k)
    if t<2.5:cola(i,etiqueta('DUELO DE ECONOMISTAS',34,(255,226,150),6),360,256,1.,1-sub(t,2.4,2.5))
    if 1.42<=t<2.5:
        z=1.35+.6*suave((t-1.25)/1.25);x,y=pt(.835,.875,z,.80,.86);cola(i,etiqueta('ZÉ',60,(255,236,170),7),x-128,y-66,.7+.3*mola(sub(t,1.42,1.6)),sub(t,1.42,1.5)*(1-sub(t,2.42,2.5)))
    T(-.2,1.27,['A CIDADE QUEBROU.']);T(1.25,2.5,['QUEM CONSERTA?'],(255,226,120),y=560,n=58)
    golpe(i,t,2.5,7.5,'MOEDA DOMINÓ',LIL);T(5.3,7.5,['UM GASTA, OUTRO','RECEBE E GASTA'])
    golpe(i,t,7.5,15,'ESTOURO DA BOLHA',VER);T(9.0,11.6,['CRÉDITO FÁCIL','INCHA...']);T(12.55,14.4,['...E ESTOURA!'])
    golpe(i,t,15,20,'INVERNO DA POUPANÇA',LIL);T(16.27,17.95,['TODOS GUARDARAM','JUNTOS']);T(18.0,19.9,['NINGUÉM COMPRA'])
    golpe(i,t,20,25,'JARDIM SELVAGEM',VER);T(20.65,23.1,['DINHEIRO GUARDADO',*(['VIRA OBRA'] if t>=21.875 else [])],y=396);T(23.125,24.9,['OBRA VIRA','EMPREGO'])
    if 25<=t<27.5:
        z=mola(sub(t,25,25.25));tr=tremor(t,3+9*sub(t,26,27.5),8);cola(i,etiqueta('GOLPE FINAL!',84,(255,214,80),10,560),345+tr[0],990+tr[1],(1.7-.7*z)*(1+.12*sub(t,26,27.5)),sub(t,24.98,25.08))
    T(27.6,28.7,['UM TRAVOU','O OUTRO'])
    if 28.75<=t<30:cola(i,etiqueta('EMPATE',92,BR,10),350,960,1.5-.5*mola(sub(t,28.75,28.95)),sub(t,28.72,28.8)*(1-sub(t,29.85,30)))
    T(30.6,32.5,['E A LUZ DO ZÉ?'],y=430,n=62);T(32.9,35.2,['GASTAR OU','GUARDAR?'],(255,226,120))
    return i
if __name__=='__main__':
    if sys.argv[1]=='folha':   # folha saida t1 t2 ...
        q=[quadro(round(float(x)*FPS)) for x in sys.argv[3:]];c=min(len(q),int(os.environ.get('COL','7')));l=-(-len(q)//c);F=Image.new('RGB',(c*(W+6),l*(H+6)),'white');[F.paste(a,((k%c)*(W+6),(k//c)*(H+6))) for k,a in enumerate(q)];F.save(sys.argv[2],quality=88)
    else:   # bloco saida.mp4 de ate
        a,b=int(sys.argv[3]),int(sys.argv[4]);p=subprocess.Popen(['ffmpeg','-v','error','-y','-threads','2','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','24','-i','-','-c:v','libx264','-preset',os.environ.get('PRE','veryfast'),'-crf',os.environ.get('CRF','18'),'-pix_fmt','yuv420p',sys.argv[2]],stdin=subprocess.PIPE)
        for n in range(a,b):p.stdin.write(quadro(n).tobytes())
        p.stdin.close();sys.exit(p.wait())
