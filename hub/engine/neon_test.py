"""A moving test of the Neon style: everything the look is made of, in eight seconds. Figures move on every second frame, the camera on every frame."""
import sys,math,subprocess as sp,numpy as np,cv2,skia,concurrent.futures as cf,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); import stage
S=os.environ["NEON_DIR"]+"/"; W,H,FPS,END=1080,1920,24,8.4; B=.6
MAG,CYA,YEL,NAV,VIO,WHI,INK="#ff2fa8","#22e6ff","#fff04a","#0b1040","#6a35ff","#ffffff","#08061c"
C=lambda h,a=1.: skia.Color(int(h[1:3],16),int(h[3:5],16),int(h[5:],16),int(255*max(0,min(1,a))))
P=lambda h,a=1.,**k: skia.Paint(AntiAlias=True,Color=C(h,a),**k)
L=lambda h,w,a=1.: P(h,a,Style=skia.Paint.kStroke_Style,StrokeWidth=w,StrokeJoin=skia.Paint.kRound_Join,StrokeCap=skia.Paint.kRound_Cap)
cl=lambda v,a=0.,b=1.: max(a,min(b,v)); out=lambda q:1-(1-cl(q))**3; io=lambda q:(lambda q:q*q*(3-2*q))(cl(q)); back=lambda q,s=1.9:(lambda q:1+(s+1)*(q-1)**3+s*(q-1)**2)(cl(q))
LIN=skia.SamplingOptions(skia.FilterMode.kLinear,skia.MipmapMode.kLinear)
def img(a): a=a.astype(np.float32); a[...,:3]*=a[...,3:]/255; return skia.Image.fromarray(a.clip(0,255).astype(np.uint8).copy(),skia.kRGBA_8888_ColorType,skia.kPremul_AlphaType)
_g={}
def load():
    if _g: return _g
    for n in("girl","wheel","bee","stick"):
        for i,a in enumerate(stage.cutout(S+f"art/s-{n}.jpg")): _g[f"{n}{i}"]=img(a); _g[f"{n}{i}a"]=a[...,3]
    for i in(1,2):
        a=_g[f"girl{i}a"]; h=a.shape[0]; ys,xs=np.where(a[:int(h*.075)]>128); _g[f"fist{i}"]=(xs.mean()/a.shape[1],.055)
    c=cv2.cvtColor(cv2.imread(S+"art/city.jpg"),cv2.COLOR_BGR2RGB); _g["city"]=skia.Image.fromarray(np.dstack([c,np.full(c.shape[:2],255,np.uint8)]).copy(),skia.kRGBA_8888_ColorType)
    k=np.indices((160,120)).transpose(1,2,0).reshape(-1,2)-[80,60]; r=math.radians(18); k=k@np.array([[math.cos(r),-math.sin(r)],[math.sin(r),math.cos(r)]]); _g["grid"]=k[:,::-1]*19+[W/2,H/2]
    _g["font"]=skia.Font(skia.Typeface.MakeFromFile(S+"bungee.ttf"),100); return _g
def dots(c,field,h,a,cell=19,mode=None):
    """Printed dots: each one as big as the light says at that spot."""
    q=load()["grid"]; q=q[(q[:,0]>-20)&(q[:,0]<W+20)&(q[:,1]>-20)&(q[:,1]<H+20)]; r=np.clip(field(q[:,0],q[:,1]),0,1)*cell*.60; p=P(h,a)
    if mode: p.setBlendMode(mode)
    k=skia.Path()
    for x,y,z in zip(q[:,0],q[:,1],r):
        if z>1.2: k.addCircle(float(x),float(y),float(z))
    c.drawPath(k,p)
def star(c,x,y,r1,r2,n,seed,h,edge=None,rot=0):
    g=np.random.default_rng(seed); p=skia.Path()
    for i in range(2*n):
        a=math.pi*i/n+rot+g.uniform(-.06,.06); r=(r1 if i%2 else r2)*g.uniform(.78,1.18); (p.lineTo if i else p.moveTo)(x+math.cos(a)*r,y+math.sin(a)*r)
    p.close(); c.drawPath(p,P(h)); edge and c.drawPath(p,L(INK,edge))
def rush(c,x,y,t,a,n=46,h=WHI):
    g=np.random.default_rng(int(t*12)+7)
    for i in range(n):
        q=g.uniform(0,6.283); r=g.uniform(520,900); w=g.uniform(.004,.016); p=skia.Path(); p.moveTo(x+math.cos(q)*r,y+math.sin(q)*r); p.lineTo(x+math.cos(q-w)*1700,y+math.sin(q-w)*1700); p.lineTo(x+math.cos(q+w)*1700,y+math.sin(q+w)*1700); p.close(); c.drawPath(p,P([h,CYA,MAG][i%3],a))
def sprite(c,n,h,shade=True,flat=None,a=1.):
    """Feet at 0,0. A dark dotted shadow is printed on the side away from the light."""
    m=load()[n]; w=h*m.width()/m.height(); R=skia.Rect(-w/2,-h,w/2,0); p=skia.Paint(AntiAlias=True); p.setAlphaf(a)
    if flat: p.setColorFilter(skia.ColorFilters.Blend(C(flat),skia.BlendMode.kSrcIn)); c.drawImageRect(m,R,LIN,p); return w
    c.saveLayer(R.makeOutset(4,4)); c.drawImageRect(m,R,LIN,p)
    if shade:
        k=skia.Path(); e=11
        for i in range(int(w/e)+1):
            for j in range(int(h/e)+1):
                X,Y=-w/2+(i+.5*(j%2))*e,-h+j*e; v=.95-1.5*(X+w/2)/w-.5*(1-(Y+h)/h)+.30*((Y+h)/h)
                if v>.06: k.addCircle(X,Y,min(1,v)*e*.52)
        q=P("#2a1370",.42); q.setBlendMode(skia.BlendMode.kSrcATop); c.drawPath(k,q)
    c.restore(); return w
def wheel(c,r,t,speed=560,flat=None):
    m=load()["wheel0"]; k=2*r/max(m.width(),m.height()); a=t*speed
    if flat: c.save(); c.rotate(a); p=skia.Paint(AntiAlias=True,ColorFilter=skia.ColorFilters.Blend(C(flat),skia.BlendMode.kSrcIn)); c.drawImageRect(m,skia.Rect.MakeXYWH(-m.width()*k/2,-m.height()*k/2,m.width()*k,m.height()*k),LIN,p); c.restore(); return
    for i,(h,q,w) in enumerate(((CYA,1.10,13),(MAG,1.24,9),(WHI,1.00,5),(CYA,.86,7))):
        for j in range(2): c.drawArc(skia.Rect(-r*q,-r*q,r*q,r*q),a*1.3+i*67+j*180,82-13*i,False,L(h,w,.85))
    for d,al in((-26,.22),(-13,.40),(0,1)):
        c.save(); c.rotate(a+d); p=skia.Paint(AntiAlias=True); p.setAlphaf(al); c.drawImageRect(m,skia.Rect.MakeXYWH(-m.width()*k/2,-m.height()*k/2,m.width()*k,m.height()*k),LIN,p); c.restore()
def girl(c,i,h,t,flat=None,holds=True):
    g=load(); m=g[f"girl{i}"]; w=h*m.width()/m.height()
    if i and holds:
        fx,fy=g[f"fist{i}"]; X,Y=-w/2+fx*w,-h+fy*h; c.save(); c.translate(X,Y); c.rotate(7+3*math.sin(t*3)); s=g["stick0"]; k=skia.Rect(-h*.017,-h*.27,h*.017,h*.13); c.drawImageRect(s,k,LIN,skia.Paint(AntiAlias=True,ColorFilter=skia.ColorFilters.Blend(C(flat),skia.BlendMode.kSrcIn)) if flat else None); c.restore()
    sprite(c,f"girl{i}",h,flat=flat)
    if i and holds: c.save(); c.translate(X,Y); c.rotate(7+3*math.sin(t*3)); c.translate(0,-h*.27); wheel(c,h*.185,t,flat=flat); c.restore()
def glowline(c,p,h,w):
    c.drawPath(p,skia.Paint(AntiAlias=True,Color=C(h,.55),Style=skia.Paint.kStroke_Style,StrokeWidth=w*3,StrokeCap=skia.Paint.kRound_Cap,MaskFilter=skia.MaskFilter.MakeBlur(skia.kNormal_BlurStyle,w*1.6))); c.drawPath(p,L(h,w)); c.drawPath(p,L(WHI,w*.35))
def bee(c,t,t0,t1,h=150):
    if not t0<t<t1+.5: return
    way=lambda q:(W*(-.12+1.30*q),H*(.52-.36*math.sin(q*2.7)+.05*math.sin(q*9))); q=(t-t0)/(t1-t0); pts=[way(max(0,q-i*.018)) for i in range(16)]
    for i in range(15): c.drawLine(*pts[i],*pts[i+1],L(YEL if i%2 else "#ffb52e",(15-i)*1.7+2,(15-i)/15))
    x,y=pts[0]; x2,y2=way(q+.01); c.save(); c.translate(x,y+h/2); c.rotate(math.degrees(math.atan2(y2-y,x2-x))*.6); sprite(c,"bee0",h,shade=False); c.restore()
def city(c,z,x,y,a=0):
    m=load()["city"]; k=max(W/m.width(),H/m.height())*z; c.save(); c.translate(W/2+x,H/2+y); c.rotate(a); c.drawImageRect(m,skia.Rect.MakeXYWH(-m.width()*k/2,-m.height()*k/2,m.width()*k,m.height()*k),LIN); c.restore()
def panel(c,pts,q,dx,dy,t,bg,dot,draw):
    """A slanted comic panel that slams in from one side."""
    k=1-back(q,1.2); c.save(); c.translate(dx*W*k,dy*H*k); p=skia.Path(); p.addPoly([skia.Point(x*W,y*H) for x,y in pts],True); c.save(); c.clipPath(p,True); c.drawPaint(P(bg)); x0=sum(a for a,_ in pts)/4*W; y0=sum(b for _,b in pts)/4*H
    dots(c,lambda X,Y:1.15-np.hypot(X-x0,(Y-y0)*1.5)/560,dot,.9); draw(x0,y0); c.restore(); c.drawPath(p,L(WHI,20)); c.drawPath(p,L(INK,6)); c.restore()
def frame(n):
    t=n/FPS; t2=int(t*12)/12; g=load(); a=np.zeros((H,W,4),np.uint8); c=skia.Surface(a,colorType=skia.kRGBA_8888_ColorType).getCanvas(); hit=0; j=np.random.default_rng(int(t*12)); jx,jy=j.uniform(-4,4),j.uniform(-4,4)
    beat=max(0,1-((t%B)/.22)); LEAP,PAN,LAND=2*B,7*B,9.5*B
    if t<LEAP:
        q=out(t/LEAP); city(c,1.75-.55*q,30*math.sin(t*3),-330*(1-q),-7*(1-q)); dots(c,lambda X,Y:.75-abs(Y-H*.56)/620,MAG,.40,mode=skia.BlendMode.kScreen)
        if t<.75: rush(c,W/2,H*.42,t,.55*(1-t/.75))
        if t>.45: s=back((t2-.45)/.25); d=cl((t2-.85)/.25); star(c,W/2,H*.80,300*s,560*s,13,int(t*8),MAG,9); star(c,W/2,H*.80,210*s,400*s,11,int(t*8)+50,CYA,7); c.save(); c.translate(W/2+jx,H*.965+(1-s)*600); c.scale(1+.10*d,1-.16*d); girl(c,0,920,t2); c.restore()
        hit=4 if t<.1 else 2
    elif t<LEAP+.125: c.drawPaint(P(YEL)); rush(c,W/2,H*.5,t,1,60,INK); c.save(); c.translate(W/2,H*.90); girl(c,1,1000,t2,flat=INK); c.restore()
    elif t<PAN:
        q=t-LEAP-.125; q2=t2-LEAP-.125; u=out(q/.45); city(c,1.2+.05*q,-40*math.sin(q*.9),130*u+26*q,2.2*math.sin(q*1.2)); dots(c,lambda X,Y:.95-np.hypot(X-W/2,(Y-H*.46)*.8)/760+.12*beat,MAG,.55,mode=skia.BlendMode.kScreen); dots(c,lambda X,Y:(Y-H*.70)/900,INK,.7)
        s=back(q/.3)*(1+.07*beat); star(c,W/2,H*.50,330*s,690*s,15,int(t*8),MAG,10,.2); star(c,W/2+16,H*.50,235*s,500*s,12,int(t*8)+9,CYA,8); star(c,W/2-8,H*.50,150*s,330*s,10,int(t*8)+19,YEL,6)
        if q<.55: rush(c,W/2,H*.5,t,.8*(1-q/.55))
        y=H*(1.42-.585*out(q2/.42))-34*q2; r=-9+7*io(q2/2.4); h=960
        if q<.42:
            for k,col in((.14,MAG),(.08,CYA)): c.save(); c.translate(W/2-30,H*(1.42-.585*out((q2-k)/.42))); c.rotate(r); girl(c,1,h,t2,flat=col,holds=False); c.restore()
        c.save(); c.translate(W/2-30+jx,y+jy); c.rotate(r); girl(c,1,h,t); c.restore(); bee(c,t,LEAP+.8,LEAP+2.1); hit=6*max(0,1-q/.4)+2*beat+1.5
        if t>PAN-.04: hit=9
    elif t<LAND:
        q=t-PAN; c.drawPaint(P(INK)); z=1+.05*q; hit=2+7*max([0]+[1-(q-k*B*.75)/.16 for k in range(3) if q>=k*B*.75])
        def face(x,y): c.save(); c.translate(x+110+jx,y+1490+30*q); c.scale(z,z); c.rotate(4); girl(c,1,2350,t2,holds=False); c.restore()
        def spin(x,y): c.save(); c.translate(x,y); wheel(c,330*z,t,700); c.restore()
        def buzz(x,y): c.save(); c.translate(x-40+110*q+jx,y+235+10*math.sin(t2*20)); sprite(c,"bee0",470*z,shade=False); c.restore()
        panel(c,[(-.05,-.05),(1.05,-.05),(1.05,.36),(-.05,.45)],q/.2,-1.2,0,t,VIO,MAG,lambda x,y:face(x,y))
        if q>B*.75: panel(c,[(-.05,.465),(1.05,.375),(1.05,.64),(-.05,.72)],(q-B*.75)/.2,1.2,0,t,NAV,CYA,lambda x,y:spin(x,y))
        if q>B*1.5: panel(c,[(-.05,.735),(1.05,.655),(1.05,1.05),(-.05,1.05)],(q-B*1.5)/.2,0,.6,t,MAG,YEL,lambda x,y:buzz(x,y))
    elif t<LAND+.125: c.drawPaint(P(CYA)); rush(c,W/2,H*.6,t,1,60,YEL); c.save(); c.translate(W/2,H*.96); girl(c,2,960,t2,flat=INK); c.restore()
    else:
        q=t-LAND-.125; q2=t2-LAND-.125; city(c,1.16+.02*q,20*math.sin(q),150,0); dots(c,lambda X,Y:.85-np.hypot(X-W/2,(Y-H*.62)*.8)/760+.12*beat,VIO,.7,mode=skia.BlendMode.kScreen)
        s=back(q/.3)*(1+.07*beat); star(c,W/2,H*.67,340*s,700*s,15,int(t*8),MAG,10,.1); star(c,W/2-14,H*.67,240*s,500*s,12,int(t*8)+9,CYA,8); star(c,W/2+8,H*.67,150*s,330*s,10,int(t*8)+19,YEL,6)
        if q<.4: rush(c,W/2,H*.62,t,.8*(1-q/.4))
        d=math.exp(-q2*7)*math.cos(q2*22)*.12; c.save(); c.translate(W/2+10,H*.965); c.scale((1+d)*(1+.012*beat),(1-d)*(1+.02*beat)); girl(c,2,900,t); c.restore(); hit=6*max(0,1-q/.35)+3*beat+1.5
        f=g["font"]; f.setSize(255); word="NEON"; wd=[f.measureText(x) for x in word]; x=W/2-sum(wd)/2
        for i,ch in enumerate(word):
            k=q-.25-i*.12
            if k>0:
                z=1+1.6*max(0,1-out(k/.16)); c.save(); c.translate(x+wd[i]/2,H*.205+(9*math.sin(t2*5+i*1.3))); c.rotate([-5,3,-3,5][i]); c.scale(z,z); X=-wd[i]/2; Y=92; o=skia.Path(); o=f.getPath(f.textToGlyphs(ch)[0]); o.offset(X,Y); e=9+7*beat
                for dx,h in((-e,CYA),(e,MAG)): w_=skia.Path(o); w_.offset(dx,dx*.4); c.drawPath(w_,P(h)); c.drawPath(w_,L(h,12))
                c.drawPath(o,L(INK,20)); c.drawPath(o,P(YEL)); c.save(); c.clipPath(o,True); k2=skia.Path(); [k2.addCircle(X+u*15+(v%2)*7,Y-200+v*13,max(0,(v-6)*.72)) for u in range(20) for v in range(18)]; c.drawPath(k2,P("#ff8a1f")); c.restore(); c.restore()
            x+=wd[i]
            if 0<k<.12: hit=max(hit,7)
        if q>1.0: b=out((q-1.0)/.35); c.save(); c.translate(W*(-.15+.33*b),H*.42+14*math.sin(t2*6)); sprite(c,"bee0",170,shade=False); c.restore()
    im=a[...,:3].copy(); d=int(round(3+hit)); w=np.clip((np.hypot(*np.meshgrid(np.linspace(-1,1,W),np.linspace(-1,1,H)))-.22)*1.1+hit*.07,0,1).astype(np.float32) if "w" not in _g else 0
    R=np.roll(im[...,0],d,1); Bl=np.roll(im[...,2],-d,1); im[...,0]=im[...,0]*(1-w)+R*w; im[...,2]=im[...,2]*(1-w)+Bl*w; return im
def enc(a):
    k,n=a; p=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","24","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","medium","-crf","18","-threads","1","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",S+f"p{k}.mp4"],stdin=sp.PIPE)
    for i in n: p.stdin.write(frame(i).tobytes())
    p.stdin.close(); return p.wait()
if __name__=="__main__":
    if sys.argv[1]=="still":
        T=[float(x) for x in sys.argv[2].split(",")]
        with cf.ProcessPoolExecutor(3) as ex: F=list(ex.map(frame,[round(t*24) for t in T]))
        F=[cv2.resize(cv2.cvtColor(f,cv2.COLOR_RGB2BGR),(405,720),interpolation=3) for f in F]; F+=[F[0]*0]*((-len(F))%5); cv2.imwrite(S+"still.jpg",np.vstack([np.hstack(F[i:i+5]) for i in range(0,len(F),5)]),[1,86])
    else:
        N=int(END*24); m=8; ks=[(k,range(N*k//m,N*(k+1)//m)) for k in range(m)]
        with cf.ProcessPoolExecutor(3) as ex: assert not any(ex.map(enc,ks))
        open(S+"l.txt","w").write("".join(f"file 'p{k}.mp4'\n" for k in range(m))); sp.run(["ffmpeg","-v","error","-y","-f","concat","-i",S+"l.txt","-ss",sys.argv[2],"-i",S+"m/beat.mp3","-map","0:v","-map","1:a","-t",str(END),"-c:v","copy","-af",f"loudnorm=I=-15:TP=-1.5,afade=t=out:st={END-.5}:d=0.5","-ar","48000","-c:a","aac","-b:a","192k","-movflags","+faststart",S+"neon-test.mp4"],check=True); print("ok")
