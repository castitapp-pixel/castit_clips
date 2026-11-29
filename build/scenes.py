import numpy as np, math
from PIL import Image
W,H=540,960
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); X=xx/W; Y=yy/H
def col(h): v=int(h,16); return np.array([(v>>16)&255,(v>>8)&255,v&255],np.float32)/255
def lerp(a,b,t): return a*(1-t)+b*t
def smooth(a,b,t):
    s=min(1,max(0,(t-a)/(b-a))); return s*s*(3-2*s)
def vg(top,bot,k): k=np.asarray(k,np.float32)[...,None]; return top*(1-k)+bot*k
def nz(w,h,seed,sc):
    r=np.random.default_rng(seed); b=r.random((h//sc+3,w//sc+3)).astype(np.float32)
    return np.asarray(Image.fromarray((b*255).astype(np.uint8)).resize((w,h),Image.BICUBIC),np.float32)/255
def fbm(w,h,seed): 
    a=0.5*nz(w,h,seed,120)+0.3*nz(w,h,seed+1,60)+0.2*nz(w,h,seed+2,24); return (a-a.min())/(a.max()-a.min())
VIG=np.clip(1-0.5*(((X-0.5)**2)*1.1+((Y-0.5)**2)*0.6),0.7,1)[...,None]
# soft dark band behind the text zone (no hard edges), keeps white text readable on bright scenes
SCRIM=(1-0.42*np.exp(-((Y-0.47)/0.22)**2))[...,None]
VAR=0
def C(d): return {k:(col(v) if isinstance(v,str) else v) for k,v in d.items()}
PAL=dict(
 storm=[C(dict(sk_top='4f8fd0',sk_bot='ffd7a6',cl_dark='5f7391',cl_light='d6e0ee',glow='fff0c0',glow2='ffe2a0',ray='fff0c8',hill_a='2c5a30',hill_b='5f9440',rim='fff0b8')),
        C(dict(sk_top='7b6cc4',sk_bot='ffb8a4',cl_dark='6d5f90',cl_light='ecc8d8',glow='ffe4c8',glow2='ffd0b0',ray='ffe6d0',hill_a='3a4a3e',hill_b='6a8a58',rim='ffe0c0')),
        C(dict(sk_top='2f93a6',sk_bot='ffe2a4',cl_dark='557c8c',cl_light='d4eaea',glow='fff2c4',glow2='ffe6a8',ray='fff4d0',hill_a='2a5c3e',hill_b='5a9a62',rim='fff2c0')),
        C(dict(sk_top='ff9a7a',sk_bot='ffe6b0',cl_dark='8a6a78',cl_light='f6d8d0',glow='fff4d0',glow2='ffd8a8',ray='fff2d8',hill_a='3a6a44',hill_b='78a850',rim='fff0c8')),
        C(dict(sk_top='5aa8e8',sk_bot='e6f4ff',cl_dark='7a8fb0',cl_light='f0f6ff',glow='ffffff',glow2='fff2c0',ray='fffbe8',hill_a='2f6a3a',hill_b='6aa84a',rim='fffbe0')),
        C(dict(sk_top='a58ae0',sk_bot='c8f0e0',cl_dark='7f78a8',cl_light='e8e0f6',glow='fff6dc',glow2='e8ffe8',ray='fff8e0',hill_a='3a5a58',hill_b='6aa08a',rim='fff6d0'))],
 lake=[C(dict(top='3374c8',lowa='9edaea',lowb='ffdca4',m1='6f90ba',m2='4c6c98',glow='ffeabc')),
       C(dict(top='6d5fd0',lowa='ffb6c6',lowb='ffdca8',m1='8a78b0',m2='6a5a98',glow='fff0d0')),
       C(dict(top='2299aa',lowa='a8e8da',lowb='fff2bc',m1='55969a',m2='3a7880',glow='fff6d0')),
       C(dict(top='3a5fb8',lowa='ff9a6a',lowb='ffd08a',m1='7a6a98',m2='5a4a78',glow='ffe0b0')),
       C(dict(top='58b8d8',lowa='d0f2e8',lowb='fff6d0',m1='6aa0a8',m2='4a8088',glow='fffae0')),
       C(dict(top='a56ac0',lowa='ffc2b0',lowb='ffe4b8',m1='9a7aa0',m2='7a5a88',glow='fff0d8'))],
 pasture=[C(dict(top='6fb8ee',bota='cfeaf4',botb='ffe8b8',g0='a6d496',g1='86c472',g2='5eab52',g3='3f8d3c',sun='fff4d4',path='ffefc8')),
          C(dict(top='f2a3b8',bota='ffd2c0',botb='ffeab8',g0='bcd882',g1='9cc862',g2='78ac48',g3='568c38',sun='fff0cc',path='fff0d0')),
          C(dict(top='86d6cf',bota='d8f2e4',botb='fff4c8',g0='96d4ae',g1='70c494',g2='4cac78',g3='328c60',sun='fff6d8',path='fff4d8')),
          C(dict(top='ffc470',bota='ffe2a8',botb='fff2c8',g0='d6d87a',g1='b8c85a',g2='98b04a',g3='789038',sun='fff6d0',path='fff4d4')),
          C(dict(top='4aa0e8',bota='bfe4f8',botb='fff0c0',g0='9ad88a',g1='70c868',g2='48b052',g3='2c9040',sun='fffae0',path='fff6d8')),
          C(dict(top='ffb08a',bota='ffd8b8',botb='fff0c8',g0='b4e08a',g1='8cd070',g2='64b85a',g3='429a44',sun='fff2d0',path='fff2d6'))],
 candle=[C(dict(top='5c3322',bot='94603a',g1='ffb85a',g2='ff9a48',tab_a='4a2a18',tab_b='7a4a28',wax='f4e4c4')),
         C(dict(top='56304e',bot='9a5868',g1='ffc8a4',g2='ffa88a',tab_a='482444',tab_b='7a4258',wax='f8e8d4')),
         C(dict(top='2c3c70',bot='5c5c94',g1='ffc878',g2='ffa860',tab_a='262a4c',tab_b='444474',wax='f6e6c8')),
         C(dict(top='6a4a20',bot='b08040',g1='ffd070',g2='ffb050',tab_a='5a3a18',tab_b='8a5a28',wax='f8ecd0')),
         C(dict(top='1f4a5a',bot='4a8a98',g1='ffd890',g2='ffb870',tab_a='1c3a48',tab_b='36707e',wax='f8ead0')),
         C(dict(top='6a3a68',bot='b86a80',g1='ffd0b0',g2='ffae98',tab_a='4e2a50',tab_b='8a4a6a',wax='faeadc'))],
)
def pal(n): return PAL[n][VAR%len(PAL[n])]
rng=np.random.default_rng(3)
CL=fbm(2*W,H,10); CL2=fbm(2*W,H,30)
# ---------- storm clearing, cross on hill ----------
def f_storm(t,D):
    Pp=pal('storm')
    p=smooth(0.2*D,0.85*D,t); off=int(t*6); c=CL[:,off:off+W]
    dens=np.clip((c-0.33)*2.2,0,1)
    sx,sy=0.5,0.55; d=np.sqrt((X-sx)**2+((Y-sy)*0.75)**2)
    gap=np.exp(-(d/0.30)**2)*p; dens=np.clip(dens-gap*1.25,0,1)[...,None]
    glow=np.exp(-(d/0.2)**2)[...,None]
    sky=vg(Pp['sk_top'],Pp['sk_bot'],np.clip(Y*1.15,0,1)**1.2)+glow*Pp['glow']*(0.3+0.6*p)
    cloud=vg(Pp['cl_dark'],Pp['cl_light'],Y)+glow*Pp['glow2']*0.7*(0.3+p)
    img=sky*(1-dens)+cloud*dens
    ang=np.arctan2(X-sx,Y-sy+1e-3)
    ray=np.clip(0.5+0.35*(np.sin(ang*38+t*0.12)+np.sin(ang*21+1.3-t*0.08)),0,1)**2
    rmask=np.clip((Y-(sy-0.16))/0.18,0,1); rmask=rmask*rmask*(3-2*rmask)
    img+=(ray*np.exp(-d*1.5)*(0.1+0.8*p)*rmask)[...,None]*Pp['ray']*0.5
    hy=0.80+0.03*np.sin(2*np.pi*X*0.9+1.0)+0.012*np.sin(2*np.pi*X*2.3)
    below=(Y>hy)[...,None]
    hill=lerp(Pp['hill_a'],Pp['hill_b'],np.clip((Y-hy)*7,0,1)[...,None])
    rim=np.exp(-((Y-hy)/0.006)**2)[...,None]*(0.15+0.85*p)*Pp['rim']
    img=np.where(below,hill+rim,img)
    cx=W/2; hyc=(0.80+0.03*math.sin(2*math.pi*0.5*0.9+1.0)+0.012*math.sin(2*math.pi*0.5*2.3))*H
    m=((abs(xx-cx)<6)&(yy>hyc-120)&(yy<hyc+4))|((abs(xx-cx)<34)&(yy>hyc-92)&(yy<hyc-76))
    img[m]=col('101828')
    return img*VIG
# ---------- still lake at dawn, breathing light ----------
def f_lake(t,D):
    Pp=pal('lake')
    p=smooth(0.5*D,0.95*D,t); hz=0.56
    ph=(t%10)/10; f=smooth(0,0.4,ph)*(1-smooth(0.4,1.0,ph))
    def skyc(yv): 
        k=np.clip(yv/hz,0,1)**1.4; return vg(Pp['top'],lerp(Pp['lowa'],Pp['lowb'],p),k)
    sx=0.5; R=0.15+0.10*f
    dsun=np.sqrt((X-sx)**2+((Y-(hz-0.01))*0.9)**2)
    sunglow=(np.exp(-(dsun/R)**2)*(0.5+0.3*f))[...,None]*Pp['glow']
    off=int(t*5); cl=CL2[:,off:off+W]
    img=skyc(Y)+sunglow
    streak=np.clip((cl-0.5)*2,0,1)*(Y<hz)*np.clip(1-Y/hz,0,1)
    img=img*(1-0.35*streak[...,None])+0.25*streak[...,None]*col('ffc88a')*np.exp(-(dsun/0.5)**2)[...,None]
    r1=hz-0.09-0.03*np.sin(2*np.pi*X*0.8+0.5)-0.012*np.sin(2*np.pi*X*2.1)
    r2=hz-0.03-0.02*np.sin(2*np.pi*X*1.2+2.0)-0.006*np.sin(2*np.pi*X*3.1)
    m1=(Y>r1)&(Y<hz+0.04); m2=(Y>r2)&(Y<hz+0.04)
    hazec=skyc(np.full_like(Y,hz*0.9))
    img=np.where(m1[...,None],lerp(Pp['m1'],hazec,0.40),img)
    img=np.where(m2[...,None],lerp(Pp['m2'],hazec,0.2),img)
    # water
    ym=2*hz-Y; wat=(Y>=hz)
    rip=np.sin(Y*520+t*1.6+X*9)*0.006+np.sin(Y*230-t*1.1+X*5)*0.01
    wc=skyc(np.clip(ym+rip,0,hz))*0.82+sunglow*0.5
    mr=((ym>r1)&(ym<hz)); wc=np.where(mr[...,None],lerp(Pp['m1'],wc,0.55),wc)
    mr2=((ym>r2)&(ym<hz)); wc=np.where(mr2[...,None],lerp(Pp['m2'],wc,0.4),wc)
    spread=0.04+(Y-hz)*0.35
    gl=np.exp(-((X-sx)/spread)**2)*(0.5+0.5*np.sin(Y*330-t*2.0+X*15))**3*(0.5+0.5*f)*np.clip(1-(Y-hz)*2.2,0,1)
    wc=wc+gl[...,None]*col('ffe0a8')*0.9
    ww=np.clip((Y-(hz-0.014))/0.028,0,1); ww=(ww*ww*(3-2*ww))[...,None]
    img=img*(1-ww)+wc*ww
    mist=np.exp(-((Y-hz)/0.045)**2)*(0.15+0.25*CL[:,off+40:off+40+W])
    img+=mist[...,None]*col('ffe9cc')*0.7
    return img*VIG
# ---------- green pasture, still stream, sunrise ----------
NP=70; P=dict(x=rng.uniform(0,W,NP),y=rng.uniform(0,H,NP),v=rng.uniform(6,22,NP),ph=rng.uniform(0,6.28,NP),a=rng.uniform(0.3,0.9,NP))
def f_pasture(t,D):
    Pp=pal('pasture')
    s=smooth(0,D,t); sx,sy=0.30,0.50
    d=np.sqrt((X-sx)**2+((Y-sy)*0.9)**2)
    img=vg(Pp['top'],lerp(Pp['bota'],Pp['botb'],s),np.clip(Y/0.6,0,1)**1.3)
    img+=(np.exp(-(d/(0.14+0.05*s))**2))[...,None]*Pp['sun']*0.55+(np.exp(-(d/0.45)**2)*0.18)[...,None]*Pp['botb']
    layers=[(0.55,0.03,1.1,'g0'),(0.63,0.035,1.7,'g1'),(0.73,0.04,1.3,'g2'),(0.86,0.05,0.9,'g3')]
    for i,(b,a,fr,c) in enumerate(layers):
        ridge=b+a*np.sin(2*np.pi*X*fr+i*1.7)+0.012*np.sin(2*np.pi*X*(fr*2.9)+i)
        base=Pp[c]
        lit=(0.85+0.4*np.exp(-((X-sx)/0.45)**2))[...,None]
        shade=lerp(base,base*0.7,np.clip((Y-ridge)*4,0,1)[...,None])*lit
        shade+=np.exp(-((Y-ridge)/0.006)**2)[...,None]*col('ffe0a0')*0.35
        img=np.where((Y>ridge)[...,None],shade,img)
        if i==2:
            xc=0.58+0.10*np.sin((Y-0.73)*14)
            w=0.018+0.55*(Y-0.74)
            st=(np.abs(X-xc)<w)&(Y>0.74)
            sk=lerp(Pp['botb'],Pp['path'],s)*(0.93+0.07*np.sin(Y*120-t*1.2+X*14))[...,None]
            img=np.where(st[...,None],sk,img)
    fg=(Y>0.86)
    sway=0.06*np.sin(X*190+t*1.3+Y*8)*np.sin(X*47-t*0.7)
    img=np.where(fg[...,None],img*(1+sway[...,None]),img)
    for i in range(NP):
        py=(P['y'][i]-P['v'][i]*t)%H; px=(P['x'][i]+16*math.sin(t*0.5+P['ph'][i]))%W
        a=P['a'][i]*(0.5+0.5*math.sin(t*1.7+P['ph'][i]))
        img[int(py):int(py)+2,int(px):int(px)+2]+=a*col('fff2cc')
    return img*VIG
# ---------- single candle, growing light ----------
NM=60; M=dict(a=rng.uniform(0,6.28,NM),r=rng.uniform(0.02,0.4,NM),v=rng.uniform(5,20,NM),ph=rng.uniform(0,6.28,NM))
def f_candle(t,D):
    Pp=pal('candle')
    p=smooth(0.15*D,0.9*D,t); fl=0.9+0.08*math.sin(t*9.0)+0.05*math.sin(t*14.3+1)
    cx=0.5*W; cy=0.56*H; sway=3*math.sin(t*6.5)+2*math.sin(t*11)
    d=np.sqrt(((xx-cx)/W)**2+((yy-cy)/H*0.8)**2)
    R=0.12+0.16*p
    img=vg(Pp['top'],Pp['bot'],Y).astype(np.float32)
    img+=(np.exp(-(d/R)**2)*0.75*fl)[...,None]*Pp['g1']
    img+=(np.exp(-(d/(R*2.4))**2)*0.28*fl)[...,None]*Pp['g2']
    ty=0.74
    tab=(Y>ty)
    wood=vg(Pp['tab_a'],Pp['tab_b'],np.clip((Y-ty)*4,0,1))*(0.8+1.0*np.exp(-(d/(R*1.6))**2)*fl)[...,None]
    tw=np.clip((Y-(ty-0.012))/0.024,0,1); tw=(tw*tw*(3-2*tw))[...,None]
    img=img*(1-tw)+wood*tw
    body=(np.abs(xx-cx)<14)&(yy>cy+18)&(yy<ty*H)
    bc=Pp['wax']*(0.55+0.5*np.exp(-((xx-cx)/16)**2)*fl)[...,None]
    img=np.where(body[...,None],bc,img)
    e1=(((xx-cx-sway*0.5)/12)**2+((yy-(cy-6))/34)**2)<1
    e2=(((xx-cx-sway*0.3)/6)**2+((yy-(cy+2))/18)**2)<1
    img[e1]=lerp(img[e1],col('ffb347'),0.9); img[e2]=col('fff3c4')
    for i in range(NM):
        ang=M['a'][i]+t*0.1*(1+M['r'][i]); rr=M['r'][i]*(0.6+0.5*p)
        px=cx+math.cos(ang)*rr*W*1.2; py=cy-((M['v'][i]*t)%260)+math.sin(ang)*rr*H*0.5
        if 0<=px<W-2 and 0<=py<H-2:
            a=0.8*math.exp(-rr*3)*(0.5+0.5*math.sin(t*2+M['ph'][i]))
            img[int(py):int(py)+2,int(px):int(px)+2]+=a*col('ffd49a')
    return img*VIG
SC=dict(storm=f_storm,lake=f_lake,pasture=f_pasture,candle=f_candle)
