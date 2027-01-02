import sys,subprocess,math,random,numpy as np
from sym3 import *
import sym3
NAR=["Two eggs. One white. One black.","From the white egg came a black dragon.","She carried a small light, and a black dragon over her head.","Then the black dragon moved beside her. And her whole sky opened.","In the darkest cave, a small coal began to wake.","One by one, the torches lit again.","His light shows the dark in others. It never stains her.","In his rage, he became a fireball, and rose so high he could burn no one. He never moved. The earth did.","The villagers did not come to care for her. They sent their light to her sky.","She had never been half. See both."]
TEAL=(22,52,54); BLK=(12,16,20); AMB=(246,176,62)
NS=len(NAR); SC=6.0; TT=2.5; TE=4.0; TOT=TT+SC*NS+TE
def tube(c,pts,r0,r1,fill,ink=5):
    n=len(pts)
    for p in (1,0):
        for i,(x,y) in enumerate(pts):
            r=lerp(r0,r1,i/(n-1)); circ(c.d,x,y,r+(ink if p else 0),INK+(255,) if p else fill+(255,))
def dense(pts,k=6):
    o=[]
    for a,b in zip(pts,pts[1:]):
        for j in range(k): o.append((lerp(a[0],b[0],j/k),lerp(a[1],b[1],j/k)))
    o.append(pts[-1]); return o
def dragon(c,x,y,s,col,eye,fl=1,t=0,wing=1.0,hi=None):
    f=fl
    ph=math.sin(t*3)*.18*wing
    # wing behind
    sx,sy=x-10*s*f,y-50*s
    tips=[(sx-60*s*f,sy-230*s*(1+ph)),(sx-170*s*f,sy-170*s*(1+ph)),(sx-250*s*f,sy-60*s),(sx-190*s*f,sy+10*s)]
    poly(c.d,[(sx,sy)]+tips+[(sx-70*s*f,sy+20*s)],col+(255,),INK+(255,),5)
    for tp in tips[:3]: line(c.d,[(sx,sy),tp],3,INK)
    tail=dense(bez((x-80*s*f,y+10*s),(x-180*s*f,y+60*s),(x-230*s*f,y-20*s),(x-330*s*f,y+20*s),10))
    tube(c,tail,24*s,4*s,col)
    for lx in (-40,50): poly(c.d,[(x+lx*s*f-14*s,y+40*s),(x+lx*s*f+14*s,y+40*s),(x+lx*s*f+18*s,y+100*s),(x+lx*s*f-22*s,y+100*s)],col+(255,),INK+(255,),5)
    ell(c.d,x,y,115*s,62*s,col+(255,),INK+(255,),5)
    if hi: ell(c.d,x-10*s*f,y-22*s,80*s,26*s,hi+(255,))
    neck=dense(bez((x+70*s*f,y-30*s),(x+130*s*f,y-50*s),(x+110*s*f,y-130*s),(x+150*s*f,y-170*s),10))
    tube(c,neck,34*s,24*s,col)
    hx,hy=neck[-1]
    poly(c.d,[(hx-20*s*f,hy-22*s),(hx+75*s*f,hy-8*s),(hx+80*s*f,hy+14*s),(hx-10*s*f,hy+30*s)],col+(255,),INK+(255,),5)
    for ho in (0,24): poly(c.d,[(hx-8*s*f-ho*s*f,hy-22*s),(hx-60*s*f-ho*s*f,hy-95*s),(hx+6*s*f-ho*s*f,hy-36*s)],col+(255,),INK+(255,),4)
    circ(c.d,hx+22*s*f,hy-4*s,8*s,eye+(255,),INK+(255,),3)
    return hx,hy
def backdrop(c,kind,t):
    d=c.d
    if kind=='red':
        d.rectangle([140*SS,200*SS,940*SS,1350*SS],fill=(150,26,30,255),outline=INK+(255,),width=8*SS)
        for k in range(8): line(d,[(140+k*100,200),(140+k*100,1350)],3,(120,20,24))
    elif kind=='night':
        for i in range(90):
            r=random.Random(i); circ(d,r.uniform(0,W),r.uniform(80,1100),r.uniform(1.5,4),WHT+(int(255*(.4+.6*math.sin(t*1.2+i)**2)),))
        circ(d,880,330,90,CREAM+(255,),INK+(255,),6); circ(d,915,310,80,BG+(255,))
    elif kind=='cave':
        for k in range(14):
            a=k*.5; poly(d,[(540+math.cos(a)*(520+k*8),300+k*70),(540+math.cos(a+.35)*640,420+k*70),(540+math.cos(a+.2)*560,520+k*70)],(18,30,32,255),INK+(255,),4)
    elif kind=='floor':
        d.rectangle([0,1180*SS,W*SS,1400*SS],fill=TEAL+(255,)); line(d,[(0,1180),(W,1180)],6,INK)
# ---------- scenes
def g1(c,u,t):
    backdrop(c,'red',t); d=c.d
    d.rectangle([0,1000*SS,W*SS,1400*SS],fill=TEAL+(255,),outline=INK+(255,),width=7*SS)
    cr=ease((u-2.4)/1.2)
    for x,w in ((330,1),(750,0)):
        cf=CREAM if w else BLK
        ell(d,x,930,130,170,cf+(255,),INK+(255,),7); 
        if w: ell(d,x-40,870,35,70,(255,250,230,255))
        else: ell(d,x-40,870,35,70,(50,62,66,255))
        if cr>0:
            zz=[(x-6,770),(x+18,830),(x-14,890),(x+16,950),(x-10,1010)]; line(d,zz[:max(2,int(5*cr))],5,INK if w else CREAM)
    if cr>0:
        for i in range(10):
            a=(t*.5+i/10)%1; circ(d,330+math.sin(i*2+t)*40*cr,800-a*300,(14+26*a)*cr,(40,46,50,int(230*(1-a))),INK+(int(200*(1-a)),),3)
        for i in range(12):
            a=i*math.pi/6; line(d,[(750+math.cos(a)*150,930+math.sin(a)*190),(750+math.cos(a)*(150+140*cr),930+math.sin(a)*(190+170*cr))],5,CREAM+(int(230*cr),))
def g2(c,u,t):
    backdrop(c,'night',t); backdrop(c,'floor',t)
    k=ease((u-.3)/1.5)
    ell(c.d,330,1110,130,60,CREAM+(255,),INK+(255,),6); poly(c.d,[(240,1110),(300,1010),(360,1040),(420,1110)],CREAM+(255,),INK+(255,),6)
    for i in range(10):
        a=(t*.6+i/10)%1; circ(c.d,330+math.sin(i*2)*60,1040-a*500*k,(16+34*a)*k,(30,36,40,int(230*(1-a))),INK+(200,),3)
    dragon(c,lerp(380,640,k),lerp(1060,830,k),1.5,(44,58,82),AMB,1,t,k,hi=(74,92,120))
def g3(c,u,t):
    backdrop(c,'night',t); backdrop(c,'floor',t)
    sag=8*math.sin(t*1.5); cloud(c,540,500+sag,1.7,245,True,t)
    hazel(c.d,540,1200,3.6,(10,12,16),CREAM,4)
    lantern_hand(c,645,1040,t,1.5,.3)
def g4(c,u,t):
    backdrop(c,'night',t); backdrop(c,'floor',t)
    k=ease((u-.4)/2.2); o=ease((u-1.4)/1.8)
    for i in range(260):
        r=random.Random(i+300); a=clamp((u-.6-r.uniform(0,1.6))/.4); circ(c.d,r.uniform(0,W),r.uniform(60,1150),r.uniform(2,5),CREAM+(int(255*a),))
    for j in range(5):
        pts=[(x,430+90*math.sin(x/170+j)+j*40) for x in range(-20,1100,40)]
        for (x,y) in pts: ell(c.d,x,y,80,26,[(70,200,170),(90,150,230),(150,110,230),(230,120,170),(70,200,170)][j]+(int(34*o),))
    dragon(c,lerp(540,170,k),lerp(520,1040,k),lerp(1.3,1.0,k),(44,58,82),AMB,-1,t,k,hi=(74,92,120))
    if o>0: dragon(c,930,1040,1.0*o+.01,CREAM,INK,1,t+1,o,hi=(255,250,235))
    hazel(c.d,540,1200,3.6,(10,12,16),CREAM,4); lantern_hand(c,645,1040,t,1.5,.3)
def g5(c,u,t):
    backdrop(c,'cave',t); s_coal(c,u,t)
def g6(c,u,t):
    s_corr(c,u,t)
def g7(c,u,t):
    backdrop(c,'night',t); backdrop(c,'floor',t); s_tl(c,u,t)
def g8(c,u,t):
    s_lan(c,u,t)
def gfb(c,u,t):
    off=-u*110
    for i in range(140):
        r=random.Random(i); x=(r.uniform(0,W)+off*r.uniform(.3,1))%W; circ(c.d,x,r.uniform(60,1100),r.uniform(1.5,4),CREAM+(200,))
    circ(c.d,880,330,90,CREAM+(255,),INK+(255,),6); circ(c.d,915,310,80,BG+(255,))
    pts=[(x,900-560*math.sin(math.pi*(x-100)/880)) for x in range(100,981,40)]
    for k in range(0,len(pts)-1,2): line(c.d,[pts[k],pts[k+1]],4,(90,100,96))
    rs=lerp(1.25,.8,ease(u/3.5)); fx,fy=540,lerp(900,500,ease(u/3.5)); c.glow([(fx,fy,360*rs,(255,120,40),.9)],9)
    for i in range(16):
        a=i*math.pi/8+t*1.6; r1=150*rs; r2=(230+50*math.sin(t*9+i*2))*rs
        poly(c.d,[(fx+math.cos(a-.14)*r1,fy+math.sin(a-.14)*r1),(fx+math.cos(a)*r2,fy+math.sin(a)*r2),(fx+math.cos(a+.14)*r1,fy+math.sin(a+.14)*r1)],RED+(255,),INK+(255,),4)
    for r,col in ((160,(240,110,40)),(120,AMB),(70,(255,240,200))): circ(c.d,fx,fy,r*rs,col+(255,),INK+(255,),6)
    c.d.rectangle([0,1180*SS,W*SS,1400*SS],fill=TEAL+(255,)); line(c.d,[(0,1180),(W,1180)],6,INK)
    for k in range(7):
        x=(k*220+off*3)%1300-100
        poly(c.d,[(x,1180),(x,1100),(x+50,1060),(x+100,1100),(x+100,1180)],(24,30,34,255),INK+(255,),5)
    for k in range(4):
        x=(k*330+70+off*3)%1300-100; poly(c.d,[(x-16,1180),(x-11,1100),(x+11,1100),(x+16,1180)],(20,24,28,255),INK+(255,),4); circ(c.d,x,1082,14,(20,24,28,255),INK+(255,),4)
def g9(c,u,t):
    backdrop(c,'night',t); backdrop(c,'floor',t)
    k=ease(u/1.5)
    dragon(c,220,1060,1.0*k+.01,(44,58,82),AMB,-1,t,1,hi=(74,92,120)); dragon(c,860,1060,1.0*k+.01,CREAM,INK,1,t+1,1,hi=(255,250,235))
    for i in range(30):
        r=random.Random(i); a=clamp((u-.5-r.uniform(0,2))/.5); x=r.uniform(120,960); y=1100-((u-r.uniform(0,2))*150*r.uniform(.6,1.2))
        if a>0 and y>150: poly(c.d,[(x-11,y-18),(x+11,y-18),(x+15,y+20),(x-15,y+20)],AMB+(255,),INK+(255,),4)
    hazel(c.d,540,1200,3.6,(10,12,16),CREAM,4)
    c.glow([(540,1000,200,AMB,.25*k)])
G=[g1,g2,g3,g4,g5,g6,g7,gfb,g8,g9]
SFX={0:('CRACK!',760,1300,2.6),5:('FWOOM!',840,360,1.4)}
def overlay(i,u,tcap=True):
    L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(L)
    x0,y0,x1,y1=70,1500,1010,1740
    d.rectangle([(x0+12)*SS,(y0+12)*SS,(x1+12)*SS,(y1+12)*SS],fill=INK+(255,))
    d.rectangle([x0*SS,y0*SS,x1*SS,y1*SS],fill=CREAM+(255,),outline=INK+(255,),width=7*SS)
    f=F('Inter-Bold.otf',44); y=y0+45
    for l in wrap(d,NAR[i].upper(),f,840):
        d.text((540*SS,y*SS),l,font=f,fill=INK+(255,),anchor='ma'); y+=56
    if i in SFX:
        txt,sx,sy,st=SFX[i]
        if u>st:
            p=clamp((u-st)/.25); sz=(110+30*(1-p))*1; lettering(d,(sx*SS,sy*SS),txt,F('InterDisplay-Black.otf',sz),(250,210,60,255),stroke=9)
    return L.resize((W,H),Image.LANCZOS)
def frame(t):
    if t<TT:
        a=min(clamp(t/.5),clamp((TT-t)/.4)); c=C(); backdrop(c,'red',t)
        img=post(c.img.resize((W,H),Image.LANCZOS),t).convert('RGBA'); L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(L)
        lettering(d,(540*SS,880*SS),'THE WHITE',F('InterDisplay-Black.otf',130),CREAM+(255,),stroke=10)
        lettering(d,(540*SS,1020*SS),'DRAGON',F('InterDisplay-Black.otf',150),CREAM+(255,),stroke=10)
        lettering(d,(540*SS,1190*SS),'& THE BLACK ONE',F('InterDisplay-Black.otf',84),RED+(255,),stroke=9)
        img.alpha_composite(L.resize((W,H),Image.LANCZOS)); return Image.blend(Image.new('RGB',(W,H),BG),img.convert('RGB'),a)
    if t>=TT+SC*NS:
        u=t-TT-SC*NS; a=min(clamp(u/.6),clamp((TE-u)/.6)); c=C(); backdrop(c,'red',t)
        img=post(c.img.resize((W,H),Image.LANCZOS),t).convert('RGBA'); L=Image.new('RGBA',(W*SS,H*SS),(0,0,0,0)); d=ImageDraw.Draw(L)
        lettering(d,(540*SS,760*SS),'SEE BOTH.',F('InterDisplay-Black.otf',170),CREAM+(255,),stroke=11)
        lettering(d,(540*SS,980*SS),'NOTHING WAS MISSING.',F('InterDisplay-Black.otf',74),(250,210,60,255),stroke=8)
        img.alpha_composite(L.resize((W,H),Image.LANCZOS)); return Image.blend(Image.new('RGB',(W,H),BG),img.convert('RGB'),a)
    i=int((t-TT)//SC); u=t-TT-i*SC; c=C(); G[i](c,u,t)
    z=1+.05*(u/SC); w=W*SS/z; h=H*SS/z; x=(W*SS-w)/2; y=(H*SS-h)/2+30*SS*(u/SC)
    im=c.img.crop((int(x),int(y),int(x+w),int(y+h))).resize((W,H),Image.LANCZOS)
    img=post(im,t).convert('RGBA'); img.alpha_composite(overlay(i,u))
    bd=Image.new('RGBA',(W,H),(0,0,0,0)); dd=ImageDraw.Draw(bd); dd.rectangle([14,14,W-15,H-15],outline=INK+(255,),width=14); img.alpha_composite(bd); img=img.convert('RGB')
    f=min(clamp(u/.3),clamp((SC-u)/.3))
    return Image.blend(Image.new('RGB',(W,H),BG),img,f) if f<1 else img
if __name__=='__main__':
    if sys.argv[1]=='prev':
        for t in map(float,sys.argv[2:]): frame(t).save(f'p_{t}.png')
    else:
        a,b,o=int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
        p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-crf','24','-preset','fast','-pix_fmt','yuv420p',o],stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i/30).tobytes())
        p.stdin.close(); p.wait()
