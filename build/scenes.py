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
VIG=np.clip(1-0.8*(((X-0.5)**2)*1.1+((Y-0.5)**2)*0.6),0.4,1)[...,None]
rng=np.random.default_rng(3)
CL=fbm(2*W,H,10); CL2=fbm(2*W,H,30)
# ---------- storm clearing, cross on hill ----------
def f_storm(t,D):
    p=smooth(0.2*D,0.85*D,t); off=int(t*6); c=CL[:,off:off+W]
    dens=np.clip((c-0.33)*2.2,0,1)
    sx,sy=0.5,0.55; d=np.sqrt((X-sx)**2+((Y-sy)*0.75)**2)
    gap=np.exp(-(d/0.30)**2)*p; dens=np.clip(dens-gap*1.25,0,1)[...,None]
    glow=np.exp(-(d/0.2)**2)[...,None]
    sky=vg(col('27384f'),col('d6a97a'),np.clip(Y*1.15,0,1)**1.2)+glow*col('ffe2a8')*(0.3+0.6*p)
    cloud=vg(col('0b0f18'),col('55637a'),Y)+glow*col('ffd08a')*0.7*(0.3+p)
    img=sky*(1-dens)+cloud*dens
    ang=np.arctan2(X-sx,Y-sy+1e-3)
    ray=np.clip(0.5+0.35*(np.sin(ang*38+t*0.12)+np.sin(ang*21+1.3-t*0.08)),0,1)**2
    img+=(ray*np.exp(-d*1.5)*(0.1+0.8*p)*(Y>sy-0.02))[...,None]*col('ffd9a0')*0.5
    hy=0.80+0.03*np.sin(2*np.pi*X*0.9+1.0)+0.012*np.sin(2*np.pi*X*2.3)
    below=(Y>hy)[...,None]
    hill=lerp(col('070c06'),col('1b2a13'),np.clip((Y-hy)*7,0,1)[...,None])
    rim=np.exp(-((Y-hy)/0.006)**2)[...,None]*(0.15+0.85*p)*col('ffcf8a')
    img=np.where(below,hill+rim,img)
    cx=W/2; hyc=(0.80+0.03*math.sin(2*math.pi*0.5*0.9+1.0)+0.012*math.sin(2*math.pi*0.5*2.3))*H
    m=((abs(xx-cx)<6)&(yy>hyc-120)&(yy<hyc+4))|((abs(xx-cx)<34)&(yy>hyc-92)&(yy<hyc-76))
    img[m]=col('040404')
    return img*VIG
# ---------- still lake at dawn, breathing light ----------
def f_lake(t,D):
    p=smooth(0.5*D,0.95*D,t); hz=0.56
    ph=(t%10)/10; f=smooth(0,0.4,ph)*(1-smooth(0.4,1.0,ph))
    def skyc(yv): 
        k=np.clip(yv/hz,0,1)**1.4; return vg(col('1a2e58'),lerp(col('f2b56e'),col('ffd28a'),p),k)
    sx=0.5; R=0.15+0.10*f
    dsun=np.sqrt((X-sx)**2+((Y-(hz-0.01))*0.9)**2)
    sunglow=(np.exp(-(dsun/R)**2)*(0.5+0.3*f))[...,None]*col('ffe4b0')
    off=int(t*5); cl=CL2[:,off:off+W]
    img=skyc(Y)+sunglow
    streak=np.clip((cl-0.5)*2,0,1)*(Y<hz)*np.clip(1-Y/hz,0,1)
    img=img*(1-0.35*streak[...,None])+0.25*streak[...,None]*col('ffc88a')*np.exp(-(dsun/0.5)**2)[...,None]
    r1=hz-0.09-0.03*np.sin(2*np.pi*X*0.8+0.5)-0.012*np.sin(2*np.pi*X*2.1)
    r2=hz-0.03-0.02*np.sin(2*np.pi*X*1.2+2.0)-0.006*np.sin(2*np.pi*X*3.1)
    m1=(Y>r1)&(Y<hz); m2=(Y>r2)&(Y<hz)
    hazec=skyc(np.full_like(Y,hz*0.9))
    img=np.where(m1[...,None],lerp(col('3a4a6c'),hazec,0.45),img)
    img=np.where(m2[...,None],lerp(col('1a2438'),hazec,0.2),img)
    # water
    ym=2*hz-Y; wat=(Y>=hz)
    rip=np.sin(Y*520+t*1.6+X*9)*0.006+np.sin(Y*230-t*1.1+X*5)*0.01
    wc=skyc(np.clip(ym+rip,0,hz))*0.82+sunglow*0.5
    mr=((ym>r1)&(ym<hz)); wc=np.where(mr[...,None],lerp(col('2a3858'),wc,0.5),wc)
    mr2=((ym>r2)&(ym<hz)); wc=np.where(mr2[...,None],lerp(col('141c2c'),wc,0.3),wc)
    spread=0.04+(Y-hz)*0.35
    gl=np.exp(-((X-sx)/spread)**2)*(0.5+0.5*np.sin(Y*330-t*2.0+X*15))**3*(0.5+0.5*f)*np.clip(1-(Y-hz)*2.2,0,1)
    wc=wc+gl[...,None]*col('ffe0a8')*0.9
    img=np.where(wat[...,None],wc,img)
    mist=np.exp(-((Y-hz)/0.045)**2)*(0.15+0.25*CL[:,off+40:off+40+W])
    img+=mist[...,None]*col('ffe9cc')*0.7
    return img*VIG
# ---------- green pasture, still stream, sunrise ----------
NP=70; P=dict(x=rng.uniform(0,W,NP),y=rng.uniform(0,H,NP),v=rng.uniform(6,22,NP),ph=rng.uniform(0,6.28,NP),a=rng.uniform(0.3,0.9,NP))
def f_pasture(t,D):
    s=smooth(0,D,t); sx,sy=0.30,0.50
    d=np.sqrt((X-sx)**2+((Y-sy)*0.9)**2)
    img=vg(col('b68aa8'),lerp(col('f8c08a'),col('ffd9a0'),s),np.clip(Y/0.6,0,1)**1.3)
    img+=(np.exp(-(d/(0.14+0.05*s))**2))[...,None]*col('fff0cc')*0.55+(np.exp(-(d/0.45)**2)*0.22)[...,None]*col('ffb070')
    layers=[(0.55,0.03,1.1,'8aa386'),(0.63,0.035,1.7,'648f55'),(0.73,0.04,1.3,'3f7336'),(0.86,0.05,0.9,'285223')]
    for i,(b,a,fr,c) in enumerate(layers):
        ridge=b+a*np.sin(2*np.pi*X*fr+i*1.7)+0.012*np.sin(2*np.pi*X*(fr*2.9)+i)
        base=col(c)*(0.8+0.5*np.exp(-((X-sx)/0.5)**2))[...,None] if False else col(c)
        lit=(0.85+0.4*np.exp(-((X-sx)/0.45)**2))[...,None]
        shade=lerp(base,base*0.7,np.clip((Y-ridge)*4,0,1)[...,None])*lit
        shade+=np.exp(-((Y-ridge)/0.006)**2)[...,None]*col('ffe0a0')*0.35
        img=np.where((Y>ridge)[...,None],shade,img)
        if i==2:
            xc=0.58+0.10*np.sin((Y-0.73)*14)
            w=0.018+0.55*(Y-0.74)
            st=(np.abs(X-xc)<w)&(Y>0.74)
            sk=lerp(col('f4c28a'),col('ffe4b8'),s)*(0.93+0.07*np.sin(Y*120-t*1.2+X*14))[...,None]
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
    p=smooth(0.15*D,0.9*D,t); fl=0.9+0.08*math.sin(t*9.0)+0.05*math.sin(t*14.3+1)
    cx=0.5*W; cy=0.56*H; sway=3*math.sin(t*6.5)+2*math.sin(t*11)
    d=np.sqrt(((xx-cx)/W)**2+((yy-cy)/H*0.8)**2)
    R=0.12+0.16*p
    img=vg(col('070405'),col('150b08'),Y).astype(np.float32)
    img+=(np.exp(-(d/R)**2)*0.75*fl)[...,None]*col('ff9a3c')
    img+=(np.exp(-(d/(R*2.4))**2)*0.28*fl)[...,None]*col('ff7a2a')
    ty=0.74
    tab=(Y>ty)
    wood=vg(col('160c07'),col('2a190d'),np.clip((Y-ty)*4,0,1))*(0.6+1.6*np.exp(-(d/(R*1.6))**2)*fl)[...,None]
    img=np.where(tab[...,None],wood,img)
    body=(np.abs(xx-cx)<14)&(yy>cy+18)&(yy<ty*H)
    bc=col('e9d7b6')*(0.55+0.5*np.exp(-((xx-cx)/16)**2)*fl)[...,None]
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
