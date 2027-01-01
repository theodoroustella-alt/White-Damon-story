import numpy as np, math, random, sys, subprocess, colorsys
from PIL import Image, ImageDraw, ImageFont, ImageFilter
W,H,SS,FPS=1080,1920,2,30
BG=(10,19,21); ORG=(240,130,50); SIL=(200,205,190); WHT=(238,232,205); DIM=(120,128,120); RED=(206,40,42); INK=(4,7,8); CREAM=(234,224,182)
FD='/usr/share/fonts/opentype/inter/'
def F(n,sz): return ImageFont.truetype(FD+n,int(sz*SS))
def lerp(a,b,t): return a+(b-a)*t
def clamp(x,a=0,b=1): return max(a,min(b,x))
def ease(t): t=clamp(t); return t*t*(3-2*t)
def mix(a,b,t): return tuple(int(lerp(x,y,t)) for x,y in zip(a,b))
def P(pts): return [(x*SS,y*SS) for x,y in pts]
class C:
    def __init__(s): s.img=Image.new('RGB',(W*SS,H*SS),BG); s.d=ImageDraw.Draw(s.img,'RGBA')
    def glow(s,items,blur=7):
        L=Image.new('RGB',(W//8,H//8),(0,0,0)); d=ImageDraw.Draw(L)
        for x,y,r,c,a in items: d.ellipse([(x-r)/8,(y-r)/8,(x+r)/8,(y+r)/8],fill=tuple(int(v*clamp(a)*.55) for v in c))
        L=L.filter(ImageFilter.GaussianBlur(blur)).resize((W*SS,H*SS),Image.BILINEAR)
        a=np.asarray(s.img,dtype=np.int16)+np.asarray(L,dtype=np.int16)
        s.img=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); s.d=ImageDraw.Draw(s.img,'RGBA')
def poly(d,pts,fill=None,outline=None,w=2):
    d.polygon(P(pts),fill=fill)
    if outline: d.line(P(pts+[pts[0]]),fill=outline,width=int(w*1.8*SS),joint='curve')
def circ(d,x,y,r,fill=None,outline=None,w=2):
    d.ellipse([(x-r)*SS,(y-r)*SS,(x+r)*SS,(y+r)*SS],fill=fill,outline=outline,width=int(w*SS))
def ell(d,x,y,rx,ry,fill=None,outline=None,w=2,rot=0,n=48):
    c,s=math.cos(rot),math.sin(rot); pts=[(x+rx*math.cos(a)*c-ry*math.sin(a)*s,y+rx*math.cos(a)*s+ry*math.sin(a)*c) for a in np.linspace(0,2*math.pi,n,endpoint=False)]
    poly(d,pts,fill,outline,w)
def line(d,pts,w,fill): d.line(P(pts),fill=fill,width=max(1,int(w*1.5*SS)),joint='curve')
def bez(p0,p1,p2,p3,n=40):
    o=[]
    for i in range(n+1):
        t=i/n;u=1-t; o.append((u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0],u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1]))
    return o
def arc(cx,cy,r,a0,a1,n=60): return [(cx+r*math.cos(math.radians(a0+(a1-a0)*i/n)),cy+r*math.sin(math.radians(a0+(a1-a0)*i/n))) for i in range(n+1)]
def flame(d,x,y,h,t,seed=0,col=ORG,a=255):
    f=1+.08*math.sin(t*11+seed)+.05*math.sin(t*17+seed*2)
    for k,(s,cc) in enumerate([(1,col),(.68,(255,190,80)),(.38,(255,245,220))]):
        hh=h*s*f; ww=h*.28*s; sw=math.sin(t*7+seed+k)*ww*.25
        poly(d,[(x,y),(x-ww,y-hh*.35),(x-ww*.4+sw,y-hh*.75),(x+sw,y-hh),(x+ww*.4+sw,y-hh*.75),(x+ww,y-hh*.35)],cc+(a,))
def hazel(d,x,y,s,fill=(14,14,18),outline=SIL,w=3):
    poly(d,[(x-14*s,y-98*s),(x+14*s,y-98*s),(x+34*s,y),(x-34*s,y)],fill,outline,w)
    circ(d,x,y-112*s,13*s,fill,outline,w)
    poly(d,[(x-18*s,y-120*s),(x+18*s,y-120*s),(x+3*s,y-172*s)],fill,outline,w)
    ell(d,x,y-120*s,26*s,5*s,fill,outline,w)
CY=780
# ---------------- symbols
def s1(c,u,t):
    pr=ease((u-.5)/1.8)
    c.glow([(780,CY,230,(255,255,250),.45*pr)])
    for x,k in [(300,'w'),(780,'b')]:
        base=(236,236,232) if k=='w' else (20,20,24); inner=(6,6,8) if k=='w' else (255,255,250)
        ell(c.d,x,CY,120,160,base,(120,120,130) if k=='b' else None,3)
        if pr>0:
            zz=[(x-6,CY-155),(x+10,CY-110),(x-12,CY-60),(x+12,CY-10),(x-10,CY+40),(x+8,CY+90)]
            n=max(2,int(len(zz)*clamp(pr*1.6))); line(c.d,zz[:n],4,(255,170,60) if k=='b' else (40,40,48))
            rx,ry=70*pr,105*pr
            ell(c.d,x,CY-10,rx,ry,inner)
            if k=='w':
                for i in range(7):
                    r=random.Random(i); age=(t*.5+i/7)%1; circ(c.d,x+r.uniform(-50,50)*pr,CY-10-age*210*pr,(20+30*age)*pr,(70,70,78,int(190*(1-age))))
            else:
                for i in range(14):
                    a=i*math.pi/7+t*.2; line(c.d,[(x+math.cos(a)*90*pr,CY-10+math.sin(a)*125*pr),(x+math.cos(a)*(90+120*pr),CY-10+math.sin(a)*(125+160*pr))],3,(255,255,250,int(150*pr)))
def s2(c,u,t):
    k=ease((u-.2)/2.4)
    for i in range(9):
        a=i*.7+u*.6; R=lerp(420,70,k)+30*math.sin(i)
        x=540+math.cos(a)*R*1.0; y=700+math.sin(a*1.2)*R*.8
        ell(c.d,x,y,lerp(150,60,k),lerp(40,70,k),(0,0,0,235),SIL+(int(150*(1-k)),),2,a)
    hazel(c.d,540,1060,3.5,(0,0,0),SIL,4)
    cl=ease((u-2.2)/1.2)
    poly(c.d,[(500,700),(580,700),(720,1060),(360,1060)],(0,0,0,int(255*cl)),SIL+(int(200*cl),),3)
    c.glow([(540,1060,300,(80,90,120),.25*cl)])
def s3(c,u,t):
    hx,hy=540,1060; s=1.3
    ell(c.d,hx,hy,80*s,100*s,(20,20,24),SIL,3)
    for i,a in enumerate([-70,-35,0,35,70]): 
        ang=math.radians(a-90); line(c.d,[(hx+math.cos(ang)*60*s,hy+math.sin(ang)*60*s),(hx+math.cos(ang)*170*s,hy+math.sin(ang)*170*s)],26*s,SIL)
    fade=1-ease((u-2.2)/1.0)
    L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); dd=ImageDraw.Draw(L)
    for i in range(34):
        r=random.Random(i); x=r.uniform(120,960)+math.sin(t*1.3+i)*30; y=(r.uniform(300,1300)-t*70*r.uniform(.5,1.2))%1100+250
        col=[ORG,(255,210,120),(255,255,255)][i%3]; rad=r.uniform(30,90)
        dd.ellipse([(x-rad)*SS,(y-rad)*SS,(x+rad)*SS,(y+rad)*SS],fill=col+(int(150*fade),))
    L=L.filter(ImageFilter.GaussianBlur(14*SS)); c.img.paste(L,(0,0),L); c.d=ImageDraw.Draw(c.img,'RGBA')
    for i in range(50):
        r=random.Random(i+99); x=r.uniform(100,980); y=(r.uniform(300,1300)-t*110)%1100+250; circ(c.d,x,y,r.uniform(2,5),ORG+(int(255*fade),))
    bl=ease((u-2.4)/1.0)
    if bl>0:
        line(c.d,[(hx,hy-170*s),(hx+6,hy-300*s*bl),(hx,hy-380*s*bl)],5,(110,235,160,int(255*bl)))
        for i in range(8):
            a=i*math.pi/4; circ(c.d,hx+math.cos(a)*34*bl,hy-380*s*bl+math.sin(a)*34*bl,20*bl,(255,200,230,int(255*bl)))
        circ(c.d,hx,hy-380*s*bl,18*bl,(255,240,170,int(255*bl)))
def s4(c,u,t):
    circ(c.d,380,930,190,(14,14,18),(70,70,80),3)
    for k in range(1,6): circ(c.d,380,930,190-k*28,None,(50,50,58),2)
    circ(c.d,380,930,52,(200,50,60)); circ(c.d,380,930,8,(14,14,18))
    for x,y,rx,ry in [(250,1020,120,70),(380,1060,140,60),(500,1000,110,80),(190,930,70,90),(330,1000,100,70)]: ell(c.d,x,y,rx,ry,(60,60,66),(90,90,98),3)
    for k in range(6):
        pts=[]
        for i in range(60):
            s=i/59; x=lerp(500,1030,s); y=lerp(840,430,s)+math.sin(s*14-t*5+k)*(16+k*3)+k*14
            pts.append((x,y))
        for i in range(0,59,2):
            s=i/59; vis=((s*3-t*.9+k*.23)%1)<.6
            if vis: line(c.d,[pts[i],pts[i+1]],4,WHT+(int(230*(1-s)),))
def s5(c,u,t):
    p=t%1.2; pulse=math.exp(-((p)/.07)**2)+.7*math.exp(-((p-.3)/.07)**2)
    c.glow([(540,CY,200+60*pulse,(255,255,255),.12+.1*pulse)])
    for k in range(5):
        age=(t*.8+k/5)%1; r=120+age*400; circ(c.d,540,CY,r,None,WHT+(int(230*(1-age)),),3)
    sc=1+.06*pulse; ell(c.d,540,CY,90*sc,120*sc,(70,70,78),(150,150,160),3)
    ell(c.d,520,CY-30,28*sc,45*sc,(110,110,118,160))
def s6(c,u,t):
    px,py=540,380; L=760; th=.55*math.sin(2*math.pi*t/2.4)
    for i in range(14):
        tt=t-i*.03; a=.55*math.sin(2*math.pi*tt/2.4); circ(c.d,px+L*math.sin(a),py+L*math.cos(a),70-i*3,None,SIL+(int(70*(1-i/14)),),2)
    for s in (-1,1): circ(c.d,px+s*L*math.sin(.55),py+L*math.cos(.55),6,DIM)
    bx,by=px+L*math.sin(th),py+L*math.cos(th)
    line(c.d,[(px,py),(bx,by)],3,DIM); circ(c.d,px,py,10,SIL)
    c.glow([(bx,by,150,(190,210,255),.5)])
    circ(c.d,bx,by,70,(236,238,230)); circ(c.d,bx+22,by-8,64,(14,14,20)) if False else None
    for dx,dy,r in [(-20,-15,13),(18,22,9),(24,-24,7)]: circ(c.d,bx+dx,by+dy,r,(200,202,194))
    if abs(th)<.06: circ(c.d,bx,by,70+((t*3)%1)*90,None,WHT+(120,),2)
def s7(c,u,t):
    pu=.6+.4*math.sin(t*2.6)
    c.glow([(540,CY,260,ORG,.28+.25*pu)])
    pts=[(540+r*math.cos(a),CY+r*math.sin(a)) for a,r in [(i*math.pi/5+.2,[230,200,240,190,230,210,250,200,235,215][i]) for i in range(10)]]
    poly(c.d,pts,(14,14,16),(80,80,88),4)
    for cr in [[(520,CY-130),(540,CY-40),(500,CY+20),(545,CY+110)],[(540,CY-40),(620,CY-10),(640,CY+60)],[(500,CY+20),(430,CY+40)]]:
        line(c.d,cr,10,ORG+(int(160+90*pu),)); line(c.d,cr,4,(255,225,160))
    for i in range(14):
        r=random.Random(i); age=(t*.4+i/14)%1; circ(c.d,540+r.uniform(-120,120),CY-200-age*330,3+2*(1-age),ORG+(int(230*(1-age)),))
    for k in range(3):
        pts=[(300+k*240+math.sin(i/4+t*3+k)*14,CY-330-i*9) for i in range(26)]; line(c.d,pts,3,WHT+(40,))
def s8(c,u,t):
    pos=[(320,560),(760,560),(320,1040),(760,1040)]; lab=['SEE','WARM','BURN','GUIDE']
    for i,(x,y) in enumerate(pos):
        a=ease((u-.2-i*.5)/.5)
        if a<=0: continue
        if i==0:
            c.glow([(x,y-70,150,ORG,.35*a)]); c.d.rectangle([(x-10)*SS,(y)*SS,(x+10)*SS,(y+120)*SS],fill=(210,210,205,int(255*a))); flame(c.d,x,y,90,t,1,a=int(255*a))
        elif i==1:
            c.glow([(x,y,200,ORG,.35*a)]); poly(c.d,[(x-110,y+110),(x-100,y-20),(x-50,y-70),(x+50,y-70),(x+100,y-20),(x+110,y+110)],(20,20,24,int(255*a)),SIL+(int(255*a),),3); flame(c.d,x,y+100,110,t,2,a=int(255*a))
        elif i==2:
            c.glow([(x,y-40,260,(255,70,20),.45*a)])
            for j,dx in enumerate([-110,0,110]):
                poly(c.d,[(x+dx-50,y+110),(x+dx,y-30-j%2*30),(x+dx+50,y+110)],(12,22,22,int(255*a)),SIL+(int(140*a),),2)
                flame(c.d,x+dx,y-20-j%2*30,130,t,3+j,(255,80,30),int(255*a)); flame(c.d,x+dx+30,y+30,90,t,9+j,(255,80,30),int(255*a))
        else:
            ang=math.radians(-90)+math.sin(t*1.2)*1.2
            poly(c.d,[(x,y-50),(x+math.cos(ang-.15)*360,y-50+math.sin(ang-.15)*360),(x+math.cos(ang+.15)*360,y-50+math.sin(ang+.15)*360)],(255,240,170,int(70*a)))
            poly(c.d,[(x-30,y+120),(x+30,y+120),(x+18,y-20),(x-18,y-20)],(235,235,232,int(255*a)),None); poly(c.d,[(x-24,y-20),(x+24,y-20),(x,y-50)],(220,70,60,int(255*a)))
            circ(c.d,x,y-34,9,(255,245,190,int(255*a)))
            line(c.d,[(x-130,y+130),(x-60,y+120),(x+60,y+136),(x+130,y+126)],4,SIL+(int(150*a),))
        c.d.text((x*SS,(y+190)*SS),lab[i],font=F('Inter-SemiBold.otf',34),fill=(WHT if i!=2 else (255,110,80))+(int(255*a),),anchor='ma')
def s9(c,u,t):
    xs=[110+i*110 for i in range(8)]; rest={3,7}; ph=u/3.2*8
    for i,x in enumerate(xs):
        d0=ph-i
        if i in rest:
            c.d.rectangle([(x-34)*SS,(CY-60)*SS,(x+34)*SS,(CY+60)*SS],outline=DIM+(150,),width=2*SS)
            if 0<d0<.6: c.d.text((x*SS,(CY-100)*SS),'rest',font=F('Inter-SemiBold.otf',26),fill=DIM+(int(255*(1-d0/.6)),),anchor='ma')
        else:
            hit=math.exp(-max(0,d0)*4) if d0>=0 else 0; h=60+70*hit
            c.glow([(x,CY,110,(255,255,255),.35*hit)]) if hit>.2 else None
            c.d.rectangle([(x-34)*SS,(CY-h)*SS,(x+34)*SS,(CY+h)*SS],fill=WHT+(int(120+135*hit) if d0>=0 else 70,))
    px=lerp(60,1020,clamp(ph/8)); line(c.d,[(px,CY-180),(px,CY+180)],3,SIL+(120,))
def s10(c,u,t):
    pu=.5+.5*math.sin(t*2.2); b=ease((u-.4)/1.5)
    c.glow([(540,CY+40,120+60*pu,ORG,.25+.35*pu*(1+b))])
    poly(c.d,[(250,CY+260),(330,CY+120),(440,CY+60),(540,CY+40),(640,CY+60),(750,CY+120),(830,CY+260)],(70,70,76),(110,110,118),3)
    for i in range(160):
        r=random.Random(i); x=r.uniform(300,780); y=CY+60+r.uniform(0,190); 
        if abs(x-540)<(y-CY-40)*1.2+30: circ(c.d,x,y,r.uniform(1.5,4),(140,140,148,200))
    circ(c.d,540,CY+55,16,ORG+(int(200+55*pu),)); circ(c.d,540,CY+55,7,(255,230,170))
    for k in range(5):
        s=((t*.35+k/5)%1); x=lerp(130,520,s); y=CY-40+k*34+math.sin(s*8+k)*18
        line(c.d,[(x-60,y),(x,y-6),(x+60,y)],3,WHT+(int(120*(1-abs(s-.5)*2)*(.3+.7*b)),))
def s11(c,u,t):
    a=ease(u/1.8)*(1-ease((u-2.2)/.7)); sc=1+.3*ease(u/2.2)
    c.d.text((540*SS,(CY-110)*SS),'DEMON',font=F('InterDisplay-Bold.otf',230*sc),fill=(255,255,255,int(120*a)),anchor='ma')
    w=ease((u-2.3)/.8)
    c.glow([(540,CY+60,220,ORG,.15+.35*w)])
    circ(c.d,540,CY+60,70,(16,16,18),(90,90,98),3); circ(c.d,540,CY+60,24+4*math.sin(t*3),ORG+(int(200+40*w),))
    if w>0: c.d.text((540*SS,(CY+230)*SS),'COAL',font=F('InterDisplay-Bold.otf',120),fill=ORG+(int(255*w),),anchor='ma')
def s12(c,u,t):
    o=ease(u/.9); 
    for ex,col,dark,txt in [(300,SIL,(70,80,96),'sees the good'),(780,ORG,(120,50,20),'sees the harm')]:
        c.glow([(ex,CY,170,col,.22*o)])
        h=130*o; top=bez((ex-170,CY),(ex-80,CY-h*1.4),(ex+80,CY-h*1.4),(ex+170,CY)); bot=bez((ex+170,CY),(ex+80,CY+h*1.2),(ex-80,CY+h*1.2),(ex-170,CY))
        poly(c.d,top+bot,(18,18,22),col,4)
        if o>.3:
            px=ex+math.sin(t*.9+ex)*30
            for k in range(6): circ(c.d,px,CY,70-k*7,mix(dark,col,k/5))
            circ(c.d,px,CY,24,(6,6,8)); circ(c.d,px-18,CY-20,9,(255,255,255,230))
            c.d.text((ex*SS,(CY+190)*SS),txt,font=F('Inter-SemiBold.otf',34),fill=col+(int(255*ease((u-1)/.6)),),anchor='ma')
    a=ease((u-1.8)/.8); line(c.d,[(540,CY-120),(540,CY+120)],2,WHT+(int(120*a),))
    c.d.text((540*SS,(CY+330)*SS),'LIGHT + SHADOW = THE WHOLE PICTURE',font=F('Inter-SemiBold.otf',32),fill=WHT+(int(255*a),),anchor='ma')
def s13(c,u,t):
    q=ease((u-.9)/2.1); base=(540,1200); tip=(540,400)
    stem=bez(base,(540,1000),(520,700),tip)
    if u>.2: c.glow([(540,1260,170,ORG,.4*ease((u-.2)/.5))]); flame(c.d,540,1280,100,t,1,a=int(255*ease((u-.2)/.5)))
    if q>0: c.glow([(540,520,260,(160,120,255),.25*q)])
    for i in range(10,len(stem)-3,1):
        x0,y0=stem[i]; x1,y1=stem[i+1]; sN=i/len(stem); length=230*math.sin(math.pi*clamp((sN-.12)/.9))**.7+20
        hnorm=1-(y0-tip[1])/(base[1]-tip[1])
        for sgn in (-1,1):
            ang=math.radians(-90+sgn*62); ex=x0+math.cos(ang)*length*.62*1.0*(1 if True else 1); ey=y0+math.sin(ang)*length*.55-30
            ex=x0+sgn*length*.8; ey=y0-length*.35
            rgb=SIL
            if hnorm<q: r,g,b=colorsys.hsv_to_rgb((1-hnorm)*.8%1,.75,1); rgb=(int(r*255),int(g*255),int(b*255))
            line(c.d,[(x0,y0),(ex,ey)],3,rgb+(215,))
    line(c.d,stem,6,WHT)
    for k,(rx,ry,col) in enumerate([(70,100,(20,70,150)),(48,74,(30,160,140)),(30,48,(245,205,70)),(14,26,(8,8,30))]): ell(c.d,tip[0],tip[1]+10,rx,ry,col+(255,))
    circ(c.d,tip[0]-8,tip[1]-6,6,(255,255,255,230))
def s14(c,u,t):
    xs=np.linspace(60,1020,160)
    def wave(y,amp,f,w,col,kind):
        pts=[]
        for x in xs:
            ph=(x/1080*f*2*math.pi)-t*f*1.6
            v=math.sin(ph) if kind=='s' else (2/math.pi)*math.asin(math.sin(ph*1.7)) + .2*math.sin(ph*5.3)
            pts.append((x,y+amp*v))
        line(c.d,pts,w,col); return pts
    for y,amp,f,w,col,kind,lab in [(560,70,1.2,12,WHT,'s','BASS · Luna'),(780,60,3.1,6,ORG,'t','LEAD · Coal'),(1000,40,2.2,4,SIL,'s','VOICE · Hazel')]:
        a=ease((u-.1-(y-560)/220*.5)/.5); 
        if a>0: wave(y,amp,f,w,col+(int(255*a),),kind); c.d.text((70*SS,(y-110)*SS),lab,font=F('Inter-SemiBold.otf',32),fill=col+(int(255*a),))
    sm=ease((u-2.0)/.8)
    if sm>0:
        pts=[]
        for x in xs:
            p1=math.sin((x/1080*1.2*2*math.pi)-t*1.2*1.6)*70; p2=(2/math.pi)*math.asin(math.sin(((x/1080*3.1*2*math.pi)-t*3.1*1.6)*1.7))*60; p3=math.sin((x/1080*2.2*2*math.pi)-t*2.2*1.6)*40
            pts.append((x,1240+(p1+p2+p3)*.55))
        c.glow([(540,1240,260,WHT,.12*sm)]); line(c.d,pts,7,WHT+(int(255*sm),)); c.d.text((70*SS,1120*SS),'ONE BAND',font=F('Inter-SemiBold.otf',32),fill=WHT+(int(255*sm),))
def s15(c,u,t):
    on=[]
    for r in range(8):
        for k in range(7):
            x=150+k*130; y=420+r*105; rr=random.Random(r*7+k).uniform(.1,2.9)
            lit=u>rr
            c.d.rectangle([(x-6)*SS,(y)*SS,(x+6)*SS,(y+34)*SS],fill=(150,150,146))
            if lit: on.append((x,y-8,60,(255,190,90),.4*ease((u-rr)/.3))); 
    c.glow(on,6)
    for r in range(8):
        for k in range(7):
            x=150+k*130; y=420+r*105; rr=random.Random(r*7+k).uniform(.1,2.9)
            if u>rr: flame(c.d,x,y,40*ease((u-rr)/.3),t,r*7+k,a=255)
def s16(c,u,t):
    k=ease((u-.2)/1.4); off=450*(1-k); rot=ease((u-1.8)/1.8)*math.pi
    c.glow([(540,CY,280,(255,255,255),.5*max(0,1-abs(u-1.6)*3))])
    if k<1 or True:
        c.glow([(540-off,CY,230,SIL,.15),(540+off,CY,230,ORG,.2)])
    line(c.d,arc(540-off,CY,250,90+math.degrees(rot),270+math.degrees(rot)),40,SIL)
    line(c.d,arc(540+off,CY,250,-90+math.degrees(rot),90+math.degrees(rot)),40,ORG)
    c.glow([(540,CY+30,150,(255,255,255),.18*k)])
    hazel(c.d,540,CY+110,1.2,(20,20,24),WHT,3)
def s17(c,u,t):
    for i in range(160):
        r=random.Random(i); x=r.uniform(0,W); y=r.uniform(0,1300); circ(c.d,x,y,r.uniform(1,3),WHT+(int(255*(.3+.7*math.sin(t*1.4+i)**2)*ease(u/1.5)),))
    k=ease((u-.8)/2)
    for j in range(5):
        pts=[(x,420+60*math.sin(x/160+t*.5+j)+j*34) for x in range(-20,1100,40)]
        for (x,y) in pts: ell(c.d,x,y,70,26,[(90,255,190),(110,190,255),(200,140,255),(255,160,200),(90,255,190)][j]+(int(16*k),))
    # throne left
    ta=1-.75*ease((u-.5)/2)
    sa=int(255*ta); col=SIL+(sa,)
    c.d.rectangle([160*SS,(CY+120)*SS,330*SS,(CY+150)*SS],outline=col,width=3*SS); c.d.rectangle([180*SS,(CY-120)*SS,310*SS,(CY+120)*SS],outline=col,width=3*SS)
    c.d.line(P([(180,CY+150),(170,CY+260)]),fill=col,width=3*SS); c.d.line(P([(310,CY+150),(320,CY+260)]),fill=col,width=3*SS)
    poly(c.d,[(620,CY+290),(660,CY+150),(820,CY+130),(900,CY+290)],(18,18,22),SIL,3)
    c.glow([(740,CY-60,300,(255,240,200),.2*k)])
    hazel(c.d,740,CY+135,1.4,(8,8,10),SIL,4)
    for i in range(7):
        a=math.radians(200+i*23); x=740+math.cos(a)*210; y=CY-80+math.sin(a)*210; circ(c.d,x,y,6+4*k,(255,240,190,int(255*k)))

def cloud(c,x,y,sc,a=240,eyes=True,t=0):
    for dx,dy,rx,ry in [(-150,10,150,70),(0,-30,190,95),(150,10,150,70),(-60,40,160,60),(70,40,160,60)]:
        ell(c.d,x+dx*sc,y+dy*sc,rx*sc,ry*sc,(0,0,0,a),SIL+(70,),2)
    if eyes:
        for ex in (-45,45): circ(c.d,x+ex*sc,y-10*sc,7*sc,ORG+(int(200+50*math.sin(t*2)),))
def lantern_hand(c,x,y,t,sc=1.0,lvl=.35):
    c.glow([(x,y,70+80*lvl,ORG,.35+.3*lvl)],5)
    c.d.rectangle([(x-14*sc)*SS,(y-18*sc)*SS,(x+14*sc)*SS,(y+22*sc)*SS],outline=SIL+(255,),width=2*SS)
    flame(c.d,x,y+14*sc,40*lvl*sc+8,t,5)
    line(c.d,[(x-10*sc,y-18*sc),(x,y-34*sc),(x+10*sc,y-18*sc)],2,SIL)
def s_above(c,u,t):
    k=ease(u/1.2); sag=8*math.sin(t*1.5)
    c.glow([(540,560,300,(40,40,50),.35*k)])
    cloud(c,540,560+sag,1.6*k+.01,240,True,t)
    hazel(c.d,540,1180,3.6,(10,10,14),SIL,4)
    lantern_hand(c,640,1010,t,1.4,.3)
def s_beside(c,u,t):
    k=ease((u-.5)/2.2)
    bx=lerp(540,170,k); by=lerp(560,960,k); sc=lerp(1.6,.95,k)
    cloud(c,bx,by,sc,240,True,t)
    o=ease((u-1.2)/1.8)
    c.glow([(540,420,330,(255,255,250),.5*o)])
    for i in range(9):
        a=math.radians(200+i*17.5); line(c.d,[(540+math.cos(a)*120,520+math.sin(a)*120),(540+math.cos(a)*(200+160*o),520+math.sin(a)*(200+160*o))],3,(255,255,250,int(140*o)))
    for dx,dy,rx,ry in [(-60,0,70,38),(0,-18,90,48),(60,0,70,38)]:
        ell(c.d,910+dx*.9,960+dy*.9,rx*.9*o+.1,ry*.9*o+.1,(238,238,234,int(255*o)))
    hazel(c.d,540,1180,3.6,(10,10,14),SIL,4)
def s_coal(c,u,t):
    r=lerp(14,58,ease(u/2.6)); pu=.6+.4*math.sin(t*3)
    for k in range(7):
        a=k*.9; poly(c.d,[(540+math.cos(a)*420,CY+260+math.sin(a)*90),(540+math.cos(a+.5)*520,CY+330+math.sin(a)*60),(540+math.cos(a+.3)*470,CY+400)],(16,16,20),(40,40,46),2)
    c.glow([(540,CY+120,r*4,ORG,(.15+.25*pu)*ease(u/2.6))])
    ell(c.d,540,CY+120,r,r*.8,(14,14,16),(90,60,40),3)
    circ(c.d,540,CY+120,r*.45,ORG+(int(120+120*pu),))
    fl=ease((u-2.2)/1.2)
    if fl>0: flame(c.d,540,CY+110,200*fl,t,2)
def s_corr(c,u,t):
    vx,vy=540,720
    for sg in (-1,1):
        line(c.d,[(vx+sg*470,120),(vx+sg*40,vy-30)],3,(60,60,68)); line(c.d,[(vx+sg*470,1250),(vx+sg*40,vy+30)],3,(60,60,68)); line(c.d,[(vx+sg*470,120),(vx+sg*470,1250)],3,(60,60,68))
    for f in range(6):
        sc=1/(1+.5*f); y=vy+(1250-vy)*sc; line(c.d,[(vx-470*sc,y),(vx+470*sc,y)],2,(34,34,40))
    items=[]
    for i in range(6):
        sc=1/(1+.55*i); lit=ease((u-.2-i*.42)/.5)
        for sg in (-1,1):
            x=vx+sg*400*sc; y=vy-120*sc*0+ (300*sc-150)*0+ (vy-200*sc+60)
            y=vy-190*sc
            c.d.rectangle([(x-8*sc)*SS,(y)*SS,(x+8*sc)*SS,(y+70*sc)*SS],fill=(80,70,64))
            if lit>0:
                items.append((x,y-20*sc,120*sc,ORG,.45*lit)); 
    c.glow(items,6)
    for i in range(6):
        sc=1/(1+.55*i); lit=ease((u-.2-i*.42)/.5)
        for sg in (-1,1):
            x=vx+sg*400*sc; y=vy-190*sc
            if lit>0: flame(c.d,x,y,70*sc*lit,t,i+sg)
    wk=ease(u/1.2); c.glow([(540,1180,200,ORG,.3*wk)])
    flame(c.d,540,1220,90*wk,t,7)
def s_dim(c,u,t):
    lv=.5+.5*math.sin(2*math.pi*u/3.6-math.pi/2)
    x,y=540,860
    c.glow([(x,y-90*lv-40,100+300*lv,ORG,.15+.45*lv)])
    c.d.rectangle([(x-14)*SS,y*SS,(x+14)*SS,(y+260)*SS],fill=(90,70,56))
    poly(c.d,[(x-40,y),(x+40,y),(x+28,y-30),(x-28,y-30)],(70,60,50))
    flame(c.d,x,y-24,40+230*lv,t,3)
    sx0,sx1=240,840; sy=1290; line(c.d,[(sx0,sy),(sx1,sy)],8,(50,50,58)); kx=lerp(sx0,sx1,lv); circ(c.d,kx,sy,26,ORG)
    c.d.text((sx0*SS,(sy+40)*SS),'HOME',font=F('Inter-SemiBold.otf',32),fill=DIM+(255,),anchor='ma'); c.d.text((sx1*SS,(sy+40)*SS),'CAVE',font=F('Inter-SemiBold.otf',32),fill=WHT+(255,),anchor='ma')
def s_tl(c,u,t):
    c.glow([(250,880,160,ORG,.5)],6)
    cloud(c,215,1010,.8,235,True,t)
    line(c.d,[(250,990),(262,900)],6,(90,70,56)); flame(c.d,262,900,95,t,4)
    cone=ease((u-.3)/.7)
    poly(c.d,[(280,880),(1050,700),(1050,1100)],(255,200,110,int(55*cone)))
    for i,x in enumerate([640,800,960]):
        hd=ease((u-1.0-i*.4)/.6)
        poly(c.d,[(x-30,1250),(x-22,1110),(x+22,1110),(x+30,1250)],(20,20,24),SIL+(110,),2)
        circ(c.d,x,1085,30,(120,90,60,int(220*cone)),SIL+(110,),2)
        ell(c.d,x,1090,20*hd+.1,10*hd+.1,(0,0,0,int(230*hd)))
    hazel(c.d,430,1250,1.8,(8,8,10),SIL,3)
def s_lan(c,u,t):
    for i in range(140):
        r=random.Random(i); circ(c.d,r.uniform(0,W),r.uniform(0,1250),r.uniform(1,3),WHT+(int(255*(.3+.7*math.sin(t*1.3+i)**2)),))
    items=[]; L=[]
    for i in range(34):
        r=random.Random(i+5); sp=r.uniform(.6,1.2); st=r.uniform(0,2.4); lx=r.choice([r.uniform(60,380),r.uniform(700,1020),r.uniform(380,700)])
        if u<st: continue
        y=1180-(u-st)*sp*330+math.sin(t*1.2+i)*0; x=lx+math.sin(t*.8+i)*14
        if y<150: continue
        al=clamp((1180-y)/200)*clamp((y-150)/150)
        items.append((x,y,60,(255,170,70),.5*al)); L.append((x,y,al))
    c.glow(items,6)
    for x,y,al in L:
        poly(c.d,[(x-11,y-18),(x+11,y-18),(x+15,y+20),(x-15,y+20)],(255,190,100,int(255*al)),(255,230,170,int(255*al)),1)
        circ(c.d,x,y+8,5,(255,245,200,int(255*al)))
    poly(c.d,[(250,1300),(250,1130),(540,1010),(830,1130),(830,1300)],(0,0,0),SIL+(130,),3)
    hazel(c.d,540,1300,1.9,(0,0,0),SIL,3)
    for x in (130,190,880,950): poly(c.d,[(x-14,1300),(x-10,1230),(x+10,1230),(x+14,1300)],(24,24,28),SIL+(90,),2); circ(c.d,x,1214,11,(24,24,28),SIL+(90,),2)
SYM=[('Inverted shell','Color of the shell tells nothing about what lives inside.','“From the white egg came a black dragon.”',s1),
('Above her head','At first the black dragon hung over her. She needed it to climb out of the dark. Her light was one small lantern.','Creator’s note · first depression',s_above),
('Then beside her','The black dragon moves next to her, never over her. The sky above her head opens.','Creator’s note · the white dragon arrives',s_beside),
('Music finds a way','Hidden under stones, desire still plays. Red is desire.','“Music always finds its way.”',s4),
('Luna · moon, silver, bass','She keeps the rhythm so the others can dance.','“She kept the rhythm.”',s6),
('Coal wakes','In a black cave, a small coal slowly becomes a flame.','The saddest and most hopeful point',s_coal),
('The torches relight','He walks the castle-cave halls, and the torches light again one by one.','Creator’s note · the central symbol',s_corr),
('The torch is a dimmer','Turned up to enter the cave. Turned down to walk through the house at night.','Creator’s note',s_dim),
('The rest between beats','Silence is part of the music.','“The space between the beats is music too.”',s9),
('Seeing the dark, not becoming it','His light shows the shadow in others. It never stains her.','Creator’s note · black beside, never on her',s_tl),
('Two lenses','White dragon sees the good. Black dragon sees the harm. See both.','Central theme of this video',s12),
('Peacock wings','The colors were always there, waiting for light.','“They only waited to find their light.”',s13),
('Three voices','Bass, lead, voice: one band, nobody drowns the others.','“She held the bass. He played the lead. Hazel sang.”',s14),
('Lanterns to her sky','The villagers stay outside. They do not care for her. They honor her by sending light up to her sky.','Creator’s note · she never wanted to be cared for',s_lan),
('Never a half','Silver and fire complete the circle around her, not instead of her.','“She had never been half.”',s16),
('No prince needed','Empty throne, full sky.','“She had already learned to rule her own sky.”',s17)]
N=len(SYM); TITLE=3.5; SEG=3.6; END=4.2; T=TITLE+SEG*N+END
def wrap(d,txt,f,mw):
    ws=txt.split(' '); ls=[]; cur=''
    for w in ws:
        tt=(cur+' '+w).strip()
        if d.textlength(tt,font=f)<=mw*SS: cur=tt
        else: ls.append(cur); cur=w
    ls.append(cur); return ls
from PIL import ImageChops
_yy,_xx=np.mgrid[0:H,0:W].astype(np.float32)
_pat=np.cos((_xx+_yy)*.7*.78)*np.cos((_xx-_yy)*.7*.78)
def post(img,t):
    a=np.asarray(img,dtype=np.float32)
    a=a*.95+np.array([1,5,5],dtype=np.float32)
    a=np.round(a/255*6)/6*255
    lum=a.mean(2)/255
    m=(_pat>(lum*2.3-.75))&(lum<.5)&(lum>.03)
    a[m]*=.6
    g=np.abs(np.diff(lum,axis=0,prepend=0))+np.abs(np.diff(lum,axis=1,prepend=0))
    e=Image.fromarray(((g>.2)*255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
    em=np.asarray(e)>0
    a[em]=np.array(INK)
    rng=np.random.default_rng(int(t*8)); a+=rng.normal(0,5,a.shape[:2])[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def lettering(d,xy,txt,font,fill,anchor='ma',stroke=6):
    d.text(xy,txt,font=font,fill=fill,anchor=anchor,stroke_width=stroke*SS,stroke_fill=INK+(255,))
def caption_layer(i,u):
    L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(L)
    name,mean,quote,_=SYM[i]
    x0,y0,x1,y1=50,1420,1030,1840
    d.rectangle([(x0+14)*SS,(y0+14)*SS,(x1+14)*SS,(y1+14)*SS],fill=INK+(255,))
    d.rectangle([x0*SS,y0*SS,x1*SS,y1*SS],fill=CREAM+(255,),outline=INK+(255,),width=7*SS)
    d.rectangle([(x0+30)*SS,(y0-38)*SS,(x0+230)*SS,(y0+22)*SS],fill=RED+(255,),outline=INK+(255,),width=6*SS)
    d.text(((x0+130)*SS,(y0-8)*SS),f'{i+1:02d} / {N}',font=F('Inter-Bold.otf',38),fill=CREAM+(255,),anchor='mm')
    y=y0+58; f=F('InterDisplay-Bold.otf',60)
    for l in wrap(d,name.upper(),f,900): d.text((540*SS,y*SS),l,font=f,fill=INK+(255,),anchor='ma'); y+=68
    y+=6; d.line([(120*SS,y*SS),(960*SS,y*SS)],fill=RED+(255,),width=7*SS); y+=22
    f=F('Inter-SemiBold.otf',35)
    for l in wrap(d,mean,f,880): d.text((540*SS,y*SS),l,font=f,fill=(18,30,32,255),anchor='ma'); y+=46
    y+=14; f=F('Inter-SemiBoldItalic.otf',30)
    for l in wrap(d,quote,f,880): d.text((540*SS,y*SS),l,font=f,fill=RED+(255,),anchor='ma'); y+=40
    bx0,bx1=90,990; d.rectangle([bx0*SS,60*SS,bx1*SS,78*SS],fill=INK+(255,)); d.rectangle([(bx0+3)*SS,63*SS,max(bx0+6,lerp(bx0,bx1,(i+u/SEG)/N))*SS,75*SS],fill=RED+(255,))
    return L.resize((W,H),Image.LANCZOS)
def title(t):
    c=C(); a=min(clamp(t/.8),clamp((TITLE-t)/.5))
    c.d.rectangle([140*SS,380*SS,940*SS,1080*SS],fill=(150,24,28))
    for k,(col,ph) in enumerate([(WHT,0),(ORG,math.pi)]):
        x=540+math.cos(t*1.3+ph)*140; y=700+math.sin(t*1.3+ph)*140; c.glow([(x,y,130,col,.5*a)]); circ(c.d,x,y,24,col+(255,))
    img=post(c.img.resize((W,H),Image.LANCZOS),t)
    L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(L)
    lettering(d,(540*SS,1130*SS),'THE WHITE DRAGON',F('InterDisplay-Bold.otf',82),CREAM+(255,),stroke=9)
    lettering(d,(540*SS,1260*SS),'& THE BLACK DRAGON',F('InterDisplay-Bold.otf',82),RED+(255,),stroke=9)
    lettering(d,(540*SS,1430*SS),f'A SYMBOL STUDY · {N} DETAILS',F('Inter-Bold.otf',40),CREAM+(255,),stroke=5)
    img=img.convert('RGBA'); img.alpha_composite(L.resize((W,H),Image.LANCZOS)); img=img.convert('RGB')
    return Image.blend(Image.new('RGB',img.size,BG),img,a)
def endcard(t):
    a=min(clamp(t/.8),clamp((END-t)/.8)); b=clamp((t-1.2)/.8)
    c=C(); c.d.rectangle([140*SS,520*SS,940*SS,1240*SS],fill=(150,24,28)); c.glow([(540,880,260,WHT,.12*a)])
    img=post(c.img.resize((W,H),Image.LANCZOS),t)
    L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(L)
    lettering(d,(540*SS,720*SS),'SEE BOTH.',F('InterDisplay-Bold.otf',150),CREAM+(255,),stroke=10)
    lettering(d,(540*SS,940*SS),'NOTHING WAS MISSING.',F('InterDisplay-Bold.otf',76),(240,150,60,int(255*b)),stroke=8)
    img=img.convert('RGBA'); img.alpha_composite(L.resize((W,H),Image.LANCZOS)); img=img.convert('RGB')
    return Image.blend(Image.new('RGB',img.size,BG),img,a)
RED_PANEL={3}
def frame(t):
    if t<TITLE: return title(t)
    if t>=TITLE+SEG*N: return endcard(t-TITLE-SEG*N)
    i=int((t-TITLE)//SEG); u=t-TITLE-i*SEG; c=C()
    if i in RED_PANEL: c.d.rectangle([160*SS,220*SS,920*SS,1300*SS],fill=(120,20,26))
    SYM[i][3](c,u,t)
    img=post(c.img.resize((W,H),Image.LANCZOS),t).convert('RGBA'); img.alpha_composite(caption_layer(i,u)); img=img.convert('RGB')
    f=min(clamp(u/.35),clamp((SEG-u)/.35))
    if f<1: img=Image.blend(Image.new('RGB',img.size,BG),img,f)
    return img
if __name__=='__main__':
    if sys.argv[1]=='prev':
        for t in map(float,sys.argv[2:]): frame(t).save(f'p_{t}.png')
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','20','-preset','fast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/FPS).tobytes())
        p.stdin.close(); p.wait()
