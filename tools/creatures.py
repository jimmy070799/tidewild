"""Original creatures of Moult Island. usage: tools/bl.sh creatures <name>"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
WHICH=os.environ.get('ONLY','pudgel')
def ms():
    global SK,HD,TUF,GL,LF
    SK=mat('skin',vcol=True,rough=.85); HD=mat('hard',vcol=True,rough=.45); TUF=mat('tuft',vcol=True,rough=.85,double=True); LF=mat('leaf',vcol=True,rough=.8,double=True); GL=mat('glow','#9ff5e0',.4,emit='#4fe8c8',strength=3)
def eyes(x,y,z,r,iris='#e8a53a',sc=(1,1,1),fwd=(.35,-.8,.2)):
    E=[]; f=V(fwd)
    for s in(-1,1):
        d=V((f.x*s,f.y,f.z)).normalized(); c=V((s*x,y,z)); e=ball('e',r,c,sc,sub=3)
        def pc(p,n,c=c,d=d): a=(p-c).normalized().dot(d); return '#0d0a0a' if a>.86 else iris if a>.55 else '#241a16'
        paint(e,pc); h=ball('e',r*.22,c+d*r*.86+V((0,0,r*.38)),sub=1); paint(h,lambda p,n:'#ffffff'); E+=[e,h]
    o=join('eyes',E); setmat(o,HD); return smooth_(o)
def spots(p,s,t=.12,k=0): return 1 if noise.voronoi(V(p)*s+V((k,k*2,0)))[0][0]<t else 0
def coral_crown(pts,L,arm,bone,seed=4,r=.05):
    "boss only: tide coral with pearls"
    rnd=random.Random(seed); X=[]
    for p,d in pts: branch(p,d,L,r,2,rnd,X,2,.45,.25,.7,6)
    c=join('boss_coral',X); paint(c,lambda p,n:mix('#c43d5a','#ffb59a',nz(p,2.5)+max(0,n.z)*.3)); setmat(c,HD); smooth_(c); rigid(c,arm,bone)
    g=join('boss_glow',[ball('g',r*1.5,V(p)+V(d)*L*.75,sub=2) for p,d in pts]); setmat(g,GL); smooth_(g); rigid(g,arm,bone)
def saddle(name,loc,size,arm,girth,col='#8a4a2c',trim='#e8c46a'):
    x,y,z=loc; w,l,h=size
    q=ball('sd',1,(0,0,0),(w,l,h),sub=3)
    for v in q.data.vertices:
        u=v.co.y/l; v.co.z=max(v.co.z,-h*.4)+abs(u)**2.5*h*1.3
    X=[q,tube('hn',[(0,-l*.75,h*1.4),(0,-l*.9,h*2.6)],[w*.14,w*.1]),box('bg',(w*.42,l*.8,h*2.1),(w*1.05,l*.55,-h*1.4),None,.05),box('bg',(w*.42,l*.8,h*2.1),(-w*1.05,l*.55,-h*1.4),None,.05),tube('rl',[(-w*.8,l*.95,h*1.4),(w*.8,l*.95,h*1.4)],[h*.5,h*.5],None,10)]
    o=join('sd',X); o.data.transform(Matrix.Translation(loc)); gx,gz,gc=girth; g=tube('g',[(math.cos(a)*gx,y,gc+math.sin(a)*gz) for a in(2*math.pi*k/28 for k in range(29))],[.045]*29,None,6)
    o=join('saddle',[o,g]); paint(o,lambda p,n:mix(mix('#4a2a1c',col,nz(p,5)),trim,1 if vor(p,5)<.045 else 0)); setmat(o,SK); smooth_(o,50); rigid(o,arm,'body')
def legs4(B,S,F,K,rf,rb):
    "F,K(side)->4 points front/back; adds bones and weights"
    for s,n in((1,'L'),(-1,'R')):
        for q,l,r in(('f',F(s),rf),('b',K(s),rb)):
            B[q+'leg'+n]=('body',l[0]); B[q+'shin'+n]=(q+'leg'+n,l[1]); B[q+'foot'+n]=(q+'shin'+n,l[2])
            S+=[(q+'leg'+n,V(l[0])*.55+V(l[1])*.45,l[1],r),(q+'shin'+n,l[1],l[2],r*.75),(q+'foot'+n,l[2],l[3],r*.7)]
def topz(o):
    from mathutils.bvhtree import BVHTree
    t=BVHTree.FromPolygons([v.co for v in o.data.vertices],[list(f.vertices) for f in o.data.polygons])
    return lambda x,y:(lambda h:(h[0].z,h[1]) if h[0] is not None else (0,V((0,0,1))))(t.ray_cast(V((x,y,9)),V((0,0,-1))))
def pudgel():
    reset(1); ms()
    b=fuse('body',[ball('b',.34,(0,.08,.38),(1,1.05,.98)),ball('t',.2,(0,.36,.3),(.9,1,.7)),ball('h',.235,(0,-.3,.6),(1.05,.95,.9)),tube('s',[(0,-.45,.56),(0,-.6,.5),(0,-.66,.47)],[.13,.09,.07],flat=.75)]+[tube('l',[(s*.18,y,.25),(s*.23,y-.02,.1),(s*.23,y-.07,.03)],[.1,.075,.07]) for s in(-1,1) for y in(-.12,.25)],.02,3,.5)
    def c(p,n):
        k=mix('#e2704a','#f7a86a',nz(p,4)); k=mix(k,'#fff0d2',max(0,min(1,(.42-p.z)*4+(-p.y-.35)*1.5-n.z*.6))); return mix(k,'#8f2f3a',spots(p,7,.2)*(1 if n.z>.25 and p.y>-.2 else 0)*.8)
    paint(b,c); setmat(b,SK)
    E=[]
    for s in(-1,1):
        for i in range(4):
            a=.35+i*.42; d=V((s*math.sin(a),.25,math.cos(a))); p=V((s*.1,-.18,.68))+d*.06; E.append(tube('e',[p,p+d*.16+V((0,.04,0)),p+d*.32+V((0,.12,0)),p+d*.42+V((0,.2,-.03))],[.03,.075,.06,.005],None,8,flat=.22))
    er=join('frill',E); paint(er,lambda p,n:mix('#3f8f5a','#d6ea7a',(p-V((0,-.15,.68))).length*2.2)); setmat(er,SK); smooth_(er)
    ns=join('nose',[ball('n',.02,(s*.032,-.655,.5),sub=2) for s in(-1,1)]); paint(ns,lambda p,n:'#5a2a2a'); setmat(ns,HD)
    B={'root':(None,(0,0,0)),'body':('root',(0,.08,.36)),'head':('body',(0,-.16,.5)),'tail':('body',(0,.32,.3))}; S=[('body',(0,.15,.38),(0,-.05,.4),.3),('head',(0,-.3,.6),(0,-.6,.5),.2),('tail',(0,.42,.3),(0,.55,.3),.12)]
    legs4(B,S,lambda s:[(s*.18,-.12,.27),(s*.22,-.13,.15),(s*.23,-.14,.06),(s*.23,-.2,.03)],lambda s:[(s*.18,.25,.27),(s*.22,.24,.15),(s*.23,.23,.06),(s*.23,.17,.03)],.09,.09)
    arm=armature(B); ao([b],.45,.3); skin(b,arm,S); rigid(er,arm,'head'); rigid(ns,arm,'head'); rigid(eyes(.17,-.42,.66,.045,'#3a2a20'),arm,'head'); finish('pudgel',arm,None,(2.4,.7,(0,0,.45)))
def snapclaw():
    reset(2); ms()
    b=fuse('body',[ball('b',.32,(0,-.05,.36),(1.25,.95,.6)),ball('h',.18,(0,-.32,.38),(1.2,.8,.7))]+[tube('s',[(s*.1,-.4,.45),(s*.14,-.47,.66)],[.035,.025]) for s in(-1,1)],.02,2,.5)
    paint(b,lambda p,n:mix(mix('#b23a2c','#f28a4a',nz(p,5)),'#ffe2b8',max(0,.3-p.z)*3)); setmat(b,SK); L=[]; B={'root':(None,(0,0,0)),'body':('root',(0,0,.36)),'head':('body',(0,-.2,.38))}
    arm_bits=[]
    for s,n in((1,'L'),(-1,'R')):
        for i,y in enumerate((-.12,.08,.27)):
            p=[(s*.3,y,.34),(s*.58,y*1.25,.52),(s*.78,y*1.7,.2),(s*.86,y*1.9,.0)]; q=tube('l',p,[.06,.055,.035,.008],None,8); arm_bits.append((q,f'leg{i}{n}')); B[f'leg{i}{n}']=('body',p[0])
    big=[tube('c1',[(.3,-.25,.38),(.55,-.45,.45),(.55,-.62,.46)],[.07,.075,.1],None,9),ball('c2',.22,(.52,-.8,.48),(.75,1.15,.85),sub=3)]
    fg=tube('c3',[(.44,-.95,.5),(.36,-1.15,.52),(.42,-1.34,.48)],[.1,.075,.01],None,8); th=tube('c4',[(.64,-.93,.5),(.72,-1.12,.55),(.6,-1.33,.52)],[.075,.06,.008],None,8)
    sm=[tube('c1',[(-.3,-.25,.36),(-.46,-.42,.4),(-.42,-.58,.4)],[.05,.045,.055],None,8),tube('c5',[(-.44,-.6,.4),(-.46,-.72,.42),(-.4,-.82,.4)],[.05,.04,.006],None,7),tube('c5',[(-.38,-.6,.4),(-.34,-.7,.4),(-.38,-.8,.38)],[.04,.03,.005],None,7)]
    cp=lambda p,n:mix(mix('#a02f28','#f0703c',nz(p,5)),'#ffe9c4',max(0,(-p.y-1.02)*3.2))
    B['clawL']=('body',(.3,-.25,.38)); B['pinch']=('clawL',(.64,-.93,.5)); B['clawR']=('body',(-.3,-.25,.36))
    # borrowed shell: barnacled spiral with driftwood stub
    pts=[];rad=[]
    for i in range(40): u=i/39; a=u*2*math.pi*2.4+.6; R=.24*(1-u)**.8+.01; pts.append((.0+.34*u,.22+math.cos(a)*R,.68+math.sin(a)*R)); rad.append(.27*(1-u)**.8+.015)
    sh=[tube('sh',pts,rad,None,12)]; r=random.Random(4)
    for i in range(16): a=r.random()*6.28; d=V((r.uniform(-.8,.4),math.cos(a),abs(math.sin(a)))).normalized(); p=V((.02,.22,.68))+d*.42; sh.append(tube('bn',[p,p+d*.09],[.055,.03],None,7))
    sh=join('shell',sh); paint(sh,lambda p,n:mix(mix('#4f7f86','#cfe6d0',nz(p,3.5)),'#f6efdc',max(0,math.sin((p.x*3+p.z*2+p.y)*14))*.45))
    arm=armature(B); ao([b,sh],.5,.3); skin(b,arm,[('body',(0,.1,.36),(0,-.1,.36),.35),('head',(0,-.36,.4),(0,-.45,.6),.14)]); 
    parts=[]
    for o,bn in arm_bits+[(join('bg',big),'clawL'),(fg,'clawL'),(th,'pinch'),(join('sm',sm),'clawR')]: paint(o,cp); smooth_(o); g=o.vertex_groups.new(name=bn); g.add([v.index for v in o.data.vertices],1,'REPLACE'); parts.append(o)
    o=join('claws',parts); setmat(o,HD); bind(o,arm); setmat(sh,HD); smooth_(sh); rigid(sh,arm,'body'); rigid(eyes(.14,-.48,.69,.05,'#1a1412',fwd=(.2,-1,.1)),arm,'head'); finish('snapclaw',arm,None,(3.2,1.1,(0,-.2,.45)))
def fernback():
    reset(3); ms()
    F=lambda s:[(s*.75,-1.0,1.2),(s*.92,-1.08,.75),(s*.92,-1.05,.3),(s*.92,-1.2,.1)]; K=lambda s:[(s*.75,.95,1.2),(s*.95,1.05,.75),(s*.95,1.1,.3),(s*.95,.98,.1)]
    b=fuse('body',[tube('b',[(0,1.75,1.15),(0,1.2,1.45),(0,.1,1.6),(0,-1.0,1.5),(0,-1.5,1.4)],[.35,.95,1.12,.95,.55],None,16,flat=1.1),tube('n',[(0,-1.3,1.45),(0,-1.9,1.55),(0,-2.35,1.45)],[.55,.4,.4]),tube('h',[(0,-2.2,1.5),(0,-2.75,1.35),(0,-3.1,1.0),(0,-3.2,.72)],[.42,.36,.24,.17],flat=.9),tube('t',[(0,1.6,1.15),(0,2.2,.95),(0,2.7,.75)],[.35,.2,.07])]+[tube('l',L(s),[.46,.37,.32,.34]) for s in(-1,1) for L in(F,K)],.07,4,.55)
    def c(p,n):
        k=mix('#5b4a3a','#a58a66',nz(p,1.6)); k=mix(k,'#d8c49a',max(0,-n.z)*.6); k=mix(k,'#3a2e26',(1-min(1,vor(p,3.2)*7))*.45); return mix(k,'#6f8a3f',max(0,min(1,(n.z-.35)*2))*max(0,nz(p,1.2,2)*1.6-.45))
    paint(b,c); setmat(b,SK)
    # garden shell of overlapping mossy plates
    P=[]; r=random.Random(3); tz=topz(b)
    for j in range(6):
        for i in range(-2,3):
            y=1.5-j*.55; x=i*.44; z,nn=tz(x,y); z-=.02
            if z<1.9: continue
            q=ball('pl',.42,(0,0,0),(1.05,1.15,.34),sub=2); rough(q,.05,3,i*7+j); q.data.transform(Matrix.Translation((x,y,z))@nn.to_track_quat('Z','Y').to_matrix().to_4x4()); P.append(q)
    sh=join('shell',P); paint(sh,lambda p,n:mix(mix('#4b5a35','#8da657',nz(p,2)),'#c9b98c',max(0,.42-n.z)*1.5)); setmat(sh,SK); smooth_(sh)
    fr=[];vs=[];fs=[];cs=[]
    for i in range(34):
        a=r.random()*6.28; R=math.sqrt(r.random())*.95; x=math.cos(a)*R; y=math.sin(a)*R*1.45+.1; z=tz(x,y)[0]+.05
        if z<2: continue
        if abs(x)<.5 and -.85<y<.25: continue
        for k in range(5):
            t=k*1.256+a; d=V((math.cos(t),math.sin(t),0)); s=V((-d.y,d.x,0)); L=r.uniform(.45,.85); bse=len(vs)
            for u in range(5): 
                u/=4; q=V((x,y,z))+d*L*u*.8+V((0,0,L*(u*1.0-u*u*.75))); w=.1*math.sin(math.pi*min(1,u*.85+.13)); vs+=[q-s*w,q+s*w]; col=mix('#1f4a2a','#9fce5a',u); cs+=[col,col]
            for u in range(4): j=bse+2*u; fs.append((j,j+1,j+3,j+2))
    ft=mesh('leaf_ferns',vs,fs,LF); at=ft.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,q in enumerate(cs): at.data[i].color=(*q,1)
    smooth_(ft); fl=[]
    for i in range(14): a=r.random()*6.28; x=math.cos(a)*.85; y=math.sin(a)*1.35; z=max(2.2,tz(x,y)[0]+.12); fl.append(ball('f',.075,(x,y,z+.1),(1,1,.7),sub=2))
    fl=join('flowers',fl); paint(fl,lambda p,n:mix('#ff8fb0','#fff2c0',n.z)); setmat(fl,HD)
    lp=tube('lip',[(math.cos(a)*.15,-3.2+math.sin(a)*.1,.68) for a in(2*math.pi*k/12 for k in range(13))],[.04]*13,None,6); paint(lp,lambda p,n:'#7a4a44'); setmat(lp,SK)
    ears=[tube('e',[(s*.36,-2.25,1.72),(s*.62,-2.2,1.8),(s*.86,-2.1,1.62)],[.06,.14,.02],None,8,flat=.3) for s in(-1,1)]; ea=join('ears',ears); paint(ea,lambda p,n:mix('#6a5440','#e0b89a',max(0,-n.y))); setmat(ea,SK); smooth_(ea)
    B={'root':(None,(0,0,0)),'body':('root',(0,.1,1.45)),'neck':('body',(0,-1.4,1.45)),'head':('neck',(0,-2.15,1.5)),'tail':('body',(0,1.6,1.15))}; S=[('body',(0,1.2,1.5),(0,-1.0,1.5),1.0),('neck',(0,-1.6,1.5),(0,-2.1,1.5),.4),('head',(0,-2.4,1.45),(0,-3.2,.75),.35),('tail',(0,1.9,1.0),(0,2.7,.75),.2)]; legs4(B,S,F,K,.36,.36)
    arm=armature(B); ao([b,sh],.55,.8); skin(b,arm,S); [rigid(o,arm,'body') for o in(sh,ft,fl)]; rigid(lp,arm,'head'); rigid(ea,arm,'head'); rigid(eyes(.31,-2.62,1.56,.09,'#5a3a22',fwd=(1,-.5,.15)),arm,'head'); saddle('s',(0,-.3,2.93),(.5,.55,.14),arm,(1.2,1.33,1.62)); finish('fernback',arm,None,(9.5,2.6,(0,-.2,1.4)))
def skirl():
    reset(4); ms()
    K=lambda s:[(s*.2,.18,1.2),(s*.27,-.14,.78),(s*.25,.3,.42),(s*.25,.06,.06)]
    b=fuse('body',[tube('b',[(0,.75,1.3),(0,.35,1.32),(0,-.2,1.32),(0,-.55,1.45)],[.17,.32,.33,.22],None,14,flat=1.1),tube('n',[(0,-.45,1.45),(0,-.75,1.75),(0,-.88,2.05)],[.23,.15,.13]),tube('h',[(0,-.82,2.08),(0,-1.1,2.12),(0,-1.4,2.02),(0,-1.62,1.93)],[.15,.17,.1,.05],flat=.85),tube('j',[(0,-1.0,1.98),(0,-1.3,1.91),(0,-1.52,1.86)],[.09,.075,.03],flat=.6)]+[tube('l',K(s),[.25,.15,.075,.07]) for s in(-1,1)]+[tube('f',[(s*.25,.1,.05),(s*(.25+dx),-.2,.035)],[.06,.03]) for s in(-1,1) for dx in(-.09,.02,.12)]+[tube('a',[(s*.17,-.42,1.3),(s*.24,-.55,1.05),(s*.2,-.75,1.0)],[.07,.045,.03]) for s in(-1,1)]+[tube('t',[(0,.6,1.3),(0,1.2,1.28),(0,1.9,1.4),(0,2.6,1.6)],[.2,.12,.07,.03])],.03,4,.5)
    def c(p,n):
        st=max(0,math.sin(p.y*9+math.sin(p.z*7)*.9))**3; k=mix('#0f6b70','#2fb0a0',nz(p,3)); k=mix(k,'#0a2d3a',st*(1 if n.z>-.2 else .3)*.85); k=mix(k,'#ffd9a0',max(0,min(1,-n.z*1.3-.1))*(1 if p.z>.9 else 0)); return mix(k,'#f0803a',max(0,min(1,(p.z-1.95)*3)) if p.y<-.75 and n.z>.1 else 0)
    paint(b,c); setmat(b,SK); tc=lambda p,n,u:mix(mix('#0c4a55','#1f9a90',u*1.5),'#ffb04a',max(0,u-.55)*2.2)
    cr=blades('tuft_crest',b,240,.5,.06,lambda p,n:(p.x*1.6,.8,.75),tc,lambda p,n:p.y<-.62 and p.y>-1.2 and n.z>.1 and p.z>1.85 and abs(p.x)<.1,.8,3,.2,.18,m=TUF)
    tl=blades('tuft_tail',b,260,.6,.075,lambda p,n:(n.x*.75,1,.1+n.z*.3),tc,lambda p,n:p.y>1.75,.35,3,.1,.25,m=TUF,seed=8)
    fl=blades('tuft_back',b,420,.2,.05,lambda p,n:(0,1,-.2),lambda p,n,u:mix('#0f5f66','#53cdb4',u),lambda p,n:n.z>.25 and -.5<p.y<1.2 and p.z>1.25,.25,2,.15,.25,m=TUF,seed=5)
    ts=[tube('k',[(s*(.045+.012*i),-1.55+.075*i,1.95),(s*(.05+.012*i),-1.555+.075*i,1.885)],[.013,.001],None,5) for s in(-1,1) for i in range(6)]+[tube('cl',[(s*(.25+dx*1.05),-.2,.05),(s*(.25+dx*1.2),-.33,.015)],[.03,.002],None,6) for s in(-1,1) for dx in(-.09,.02,.12)]; ts=join('teeth',ts); paint(ts,lambda p,n:'#f3e6c6'); setmat(ts,HD)
    B={'root':(None,(0,0,0)),'body':('root',(0,.15,1.3)),'neck':('body',(0,-.45,1.45)),'head':('neck',(0,-.86,2.05)),'jaw':('head',(0,-.95,2.0)),'tail':('body',(0,.65,1.3)),'tail2':('tail',(0,1.5,1.32))}; S=[('body',(0,.5,1.32),(0,-.35,1.35),.33),('neck',(0,-.6,1.6),(0,-.82,1.9),.15),('head',(0,-.9,2.12),(0,-1.6,1.96),.12),('jaw',(0,-1.1,1.94),(0,-1.5,1.85),.05),('tail',(0,.9,1.3),(0,1.4,1.3),.15),('tail2',(0,1.7,1.36),(0,2.6,1.6),.08)]
    for s,n in((1,'L'),(-1,'R')):
        l=K(s); B['bleg'+n]=('body',l[0]); B['bshin'+n]=('bleg'+n,l[1]); B['bfoot'+n]=('bshin'+n,l[2]); B['arm'+n]=('body',(s*.17,-.42,1.3)); S+=[('bleg'+n,V(l[0])*.6+V(l[1])*.4,l[1],.17),('bshin'+n,l[1],l[2],.1),('bfoot'+n,l[2],l[3],.08),('bfoot'+n,l[3],(s*.25,-.25,.03),.08),('arm'+n,(s*.21,-.5,1.12),(s*.2,-.75,1.0),.05)]
    arm=armature(B); ao([b],.5,.5); [skin(o,arm,S) for o in(b,cr,tl,fl)]; G={n:ts.vertex_groups.new(name=n) for n in('head','bfootL','bfootR')}; bind(ts,arm)
    for v in ts.data.vertices: G['head' if v.co.z>1 else 'bfootL' if v.co.x>0 else 'bfootR'].add([v.index],1,'REPLACE')
    rigid(eyes(.135,-1.12,2.17,.042,'#ffc93a',fwd=(1,-.55,.2)),arm,'head'); saddle('s',(0,.12,1.66),(.24,.36,.08),arm,(.38,.4,1.3)); coral_crown([((0,-1.0,2.24),(0,.2,1)),((.09,-.92,2.2),(.6,.3,1)),((-.09,-.92,2.2),(-.6,.3,1)),((.2,-.3,1.55),(.8,.1,1)),((-.2,-.3,1.55),(-.8,.1,1))],.34,arm,'head',r=.035); finish('skirl',arm,None,(6.2,1.6,(0,.2,1.3)))
def cragbuck():
    reset(5); ms()
    F=lambda s:[(s*.42,-.75,1.25),(s*.48,-.72,.75),(s*.46,-.85,.35),(s*.46,-.92,.06)]; K=lambda s:[(s*.38,.85,1.25),(s*.46,.7,.8),(s*.44,1.0,.4),(s*.44,.9,.06)]
    b=fuse('body',[tube('b',[(0,1.25,1.3),(0,.8,1.4),(0,0,1.45),(0,-.7,1.6),(0,-1.1,1.6)],[.3,.52,.6,.7,.45],None,16,flat=1.1),tube('n',[(0,-1.0,1.65),(0,-1.4,1.75),(0,-1.6,1.7)],[.48,.36,.32]),tube('h',[(0,-1.5,1.75),(0,-1.95,1.6),(0,-2.25,1.35),(0,-2.35,1.22)],[.34,.3,.21,.15],flat=.95),tube('t',[(0,1.2,1.4),(0,1.5,1.35),(0,1.65,1.15)],[.14,.1,.04])]+[tube('l',L(s),[.33,.2,.14,.17]) for s in(-1,1) for L in(F,K)],.045,4,.5)
    paint(b,lambda p,n:mix(mix(mix('#54433c','#9c8470',nz(p,2.5)),'#e8dcc6',max(0,-n.z)*.5),'#2b2322',max(0,min(1,(.6-p.z)*2.4)))); setmat(b,SK)
    fr=blades('tuft_coat',b,1500,.42,.045,lambda p,n:(n.x*.5,.35,-1.3),lambda p,n,u:mix(mix('#3a2c27','#8b7464',u),'#f2e6d2',max(0,u-.6)*1.6*(1 if p.z>1.2 else .3)),lambda p,n:p.z>.85 and -1.35<p.y<1.2 and n.z<.75,.3,3,.25,.3,m=TUF)
    H=[]; r=random.Random(2)
    # anvil horn plate + curled side horns
    q=ball('an',.4,(0,0,0),(1.15,.55,.8),sub=3); rough(q,.05,3,2); q.data.transform(Matrix.Translation((0,-1.92,1.98))@Matrix.Rotation(-.55,4,'X')); H.append(q)
    for s in(-1,1):
        P=[(s*(.3+.42*math.sin(t*.9)),-1.62+.55*math.cos(t+2.2)+.32,2.0+.42*math.sin(t+.3)) for t in(i*.42 for i in range(9))]; H.append(tube('hr',P,[.17-.018*i for i in range(9)],None,10))
    for i in range(9): x=(i%3-1)*.42; y=-.95+(i//3)*.5; z=2.18-.28*abs(x)-.1*(i//3); H.append(stone('pl',(.5,.52,.22),(x,y,z),(.05*(i//3),x*.75,r.uniform(-.2,.2)),i))
    h=join('stone',H); paint(h,lambda p,n:mix(mix('#4f565c','#a9adab',nz(p,2.2)),'#d9a24a',max(0,.07-vor(p,2.6))*9)); setmat(h,HD); smooth_(h,55)
    hv=join('hoof',[ball('hf',.18,(L(s)[3][0],L(s)[3][1]-.03,.07),(1,1.15,.6),sub=2) for s in(-1,1) for L in(F,K)]); paint(hv,lambda p,n:'#1d1918'); setmat(hv,HD); smooth_(hv)
    B={'root':(None,(0,0,0)),'body':('root',(0,.1,1.4)),'neck':('body',(0,-1.0,1.65)),'head':('neck',(0,-1.5,1.75)),'tail':('body',(0,1.2,1.4))}; S=[('body',(0,.8,1.4),(0,-.7,1.55),.6),('neck',(0,-1.15,1.68),(0,-1.45,1.74),.36),('head',(0,-1.7,1.7),(0,-2.3,1.3),.3),('tail',(0,1.35,1.35),(0,1.65,1.15),.12)]; legs4(B,S,F,K,.22,.22)
    arm=armature(B); ao([b,h],.5,.5); skin(b,arm,S); skin(fr,arm,S); G={n:h.vertex_groups.new(name=n) for n in('head','body')}; bind(h,arm)
    for v in h.data.vertices: G['head' if v.co.y<-1.28 else 'body'].add([v.index],1,'REPLACE')
    G={n:hv.vertex_groups.new(name=n) for n in('ffootL','ffootR','bfootL','bfootR')}; bind(hv,arm)
    for v in hv.data.vertices: G[('f' if v.co.y<0 else 'b')+'foot'+('L' if v.co.x>0 else 'R')].add([v.index],1,'REPLACE')
    rigid(eyes(.27,-1.98,1.7,.05,'#e8b04a',fwd=(1,-.4,.1)),arm,'head'); saddle('s',(0,.38,2.1),(.36,.45,.1),arm,(.72,.74,1.4)); coral_crown([((.3,-1.7,2.25),(.5,.2,1)),((-.3,-1.7,2.25),(-.5,.2,1)),((0,-1.75,2.3),(0,.1,1)),((.45,-.5,2.0),(.8,.2,1)),((-.45,-.5,2.0),(-.8,.2,1))],.5,arm,'head',r=.055); finish('cragbuck',arm,None,(7.4,2,(0,-.3,1.3)))
def kitefin():
    reset(6); ms()
    K=lambda s:[(s*.2,.45,.95),(s*.26,.25,.6),(s*.25,.5,.3),(s*.25,.35,.05)]
    b=fuse('body',[tube('b',[(0,1.0,1.02),(0,.5,1.05),(0,-.2,1.15),(0,-.75,1.25)],[.13,.28,.36,.24],None,14,flat=.9),tube('n',[(0,-.65,1.25),(0,-1.05,1.45),(0,-1.3,1.6)],[.24,.16,.15]),tube('h',[(0,-1.2,1.62),(0,-1.6,1.62),(0,-2.05,1.5),(0,-2.35,1.42)],[.16,.17,.09,.03],flat=.7)]+[tube('l',K(s),[.17,.1,.06,.06]) for s in(-1,1)]+[tube('f',[(s*.25,.38,.05),(s*(.25+dx),.1,.03)],[.05,.025]) for s in(-1,1) for dx in(-.08,.08)]+[tube('t',[(0,.9,1.02),(0,1.7,1.05),(0,2.7,1.1)],[.14,.07,.03])],.03,4,.5)
    cc=lambda p,n:mix(mix(mix('#2a2f73','#5a6fd0',nz(p,2.5)),'#f2ead6',max(0,min(1,-n.z*1.6))),'#ff8f6a',max(0,min(1,(-p.y-1.75)*2.4))); paint(b,cc); setmat(b,SK)
    # wings: thick-edged membranes, two joints
    def wing(s):
        # leading edge points and trailing edge points
        le=[(.25,-.55,1.3),(1.3,-1.0,1.42),(2.4,-.85,1.45),(3.5,-.2,1.42),(4.5,.75,1.36)]; te=[(.2,.75,1.05),(1.2,.75,1.2),(2.2,.95,1.3),(3.3,.95,1.35),(4.55,.82,1.36)]
        vs=[];fs=[];N=5; M=len(le); sub=4; R=[]
        for i in range((M-1)*sub+1):
            k=min(i//sub,M-2); u=(i-k*sub)/sub; a=V(le[k]).lerp(V(le[k+1]),u); c=V(te[k]).lerp(V(te[k+1]),u); c.y-=.16*math.sin(math.pi*u)
            for j in range(N+1): t=j/N; p=a.lerp(c,t); p.z-=.1*math.sin(math.pi*t); vs.append((p.x*s,p.y,p.z))
        for i in range((M-1)*sub):
            for j in range(N): q=i*(N+1)+j; f=(q,q+1,q+N+2,q+N+1); fs.append(f if s<0 else f[::-1])
        w=mesh('w',vs,fs); mod(w,'SOLIDIFY',thickness=.025); X=[w,tube('b1',[(p[0]*s,p[1],p[2]) for p in le],[.13,.1,.085,.06,.015],None,8)]
        for k in(1,2,3): X.append(tube('rb',[(le[k][0]*s,le[k][1],le[k][2]),((le[k][0]+te[k][0])/2*s,(le[k][1]+te[k][1])/2,(le[k][2]+te[k][2])/2-.09),(te[k][0]*s,te[k][1],te[k][2])],[.05,.035,.012],None,6))
        return X
    W=join('wings',wing(1)+wing(-1))
    def wc(p,n): k=mix('#2a2f73','#6a86e0',nz(p,1.4)); k=mix(k,'#12183f',max(0,math.sin(abs(p.x)*3.3+p.y*1.5))**4*.7); k=mix(k,'#ff9d6a',max(0,min(1,(abs(p.x)-3.7)*1.3))); return mix(k,'#f4e6cf',.72 if n.z<-.35 else 0)
    paint(W,wc); setmat(W,SK); smooth_(W,60)
    # tail kite + head crest
    q=mesh('tk',[(0,2.1,1.09),(.22,2.45,1.1),(.5,2.95,1.13),(.85,3.75,1.2),(.3,3.25,1.12),(0,3.05,1.09),(-.3,3.25,1.12),(-.85,3.75,1.2),(-.5,2.95,1.13),(-.22,2.45,1.1),(0,2.6,1.17)],[(i,(i+1)%10,10) for i in range(10)]); mod(q,'SOLIDIFY',thickness=.03); cr=tube('cr',[(0,-1.5,1.74),(0,-1.2,2.0),(0,-.75,2.2)],[.08,.13,.01],None,8,flat=.25); q=join('fins',[q,cr]); paint(q,lambda p,n:mix('#ff8f6a','#ffe0a0',nz(p,2))); setmat(q,SK); smooth_(q,50)
    g=join('glow_spots',[ball('g',.045,(s*(.8+.62*i),-.45+.1*i,1.41+.012*i),(1,1,.5),sub=2) for s in(-1,1) for i in range(5)]); setmat(g,GL)
    B={'root':(None,(0,0,0)),'body':('root',(0,.1,1.1)),'neck':('body',(0,-.7,1.27)),'head':('neck',(0,-1.25,1.6)),'tail':('body',(0,.95,1.02)),'tail2':('tail',(0,1.8,1.06))}; S=[('body',(0,.6,1.05),(0,-.5,1.18),.33),('neck',(0,-.85,1.35),(0,-1.2,1.55),.17),('head',(0,-1.35,1.62),(0,-2.3,1.42),.13),('tail',(0,1.2,1.03),(0,1.7,1.05),.1),('tail2',(0,2,1.07),(0,3.5,1.1),.1)]
    WS=[]
    for s,n in((1,'L'),(-1,'R')):
        l=K(s); B['bleg'+n]=('body',l[0]); B['bshin'+n]=('bleg'+n,l[1]); B['bfoot'+n]=('bshin'+n,l[2]); S+=[('bleg'+n,V(l[0])*.6+V(l[1])*.4,l[1],.12),('bshin'+n,l[1],l[2],.08),('bfoot'+n,l[2],l[3],.07)]
        B['wing'+n]=('body',(s*.28,-.35,1.25)); B['wingb'+n]=('wing'+n,(s*1.9,-.7,1.42)); WS+=[('wing'+n,(s*.7,0,1.3),(s*1.6,-.1,1.35),.5),('wingb'+n,(s*2.2,0,1.38),(s*4.5,.7,1.36),.5)]
    arm=armature(B); ao([b],.45,.5); skin(b,arm,S); skin(W,arm,WS+[('body',(0,.4,1.1),(0,-.4,1.2),.2)],6); skin(g,arm,WS,8); G={n:q.vertex_groups.new(name=n) for n in('head','tail2')}; bind(q,arm)
    for v in q.data.vertices: G['head' if v.co.y<0 else 'tail2'].add([v.index],1,'REPLACE')
    rigid(eyes(.135,-1.6,1.7,.045,'#ffd23a',fwd=(1,-.5,.15)),arm,'head'); saddle('s',(0,-.05,1.52),(.24,.34,.07),arm,(.41,.36,1.13)); finish('kitefin',arm,None,(9.5,3.6,(0,.4,1.1)))
def dredgemaw():
    reset(7); ms()
    F=lambda s:[(s*.95,-1.1,1.7),(s*1.25,-1.0,1.0),(s*1.2,-1.25,.4),(s*1.2,-1.5,.1)]; K=lambda s:[(s*.8,1.3,1.6),(s*1.1,1.1,.95),(s*1.05,1.55,.42),(s*1.05,1.35,.1)]
    b=fuse('body',[tube('b',[(0,2.1,1.7),(0,1.3,1.85),(0,.1,1.95),(0,-1.0,2.1),(0,-1.7,2.15)],[.6,.98,1.12,1.18,.8],None,18,flat=1.0),tube('h',[(0,-1.5,2.25),(0,-2.3,2.35),(0,-3.1,2.12),(0,-3.6,1.95)],[.85,.72,.48,.28],None,14,flat=.72),tube('t',[(0,1.9,1.7),(0,3.0,1.5),(0,4.1,1.2),(0,5.0,1.0)],[.65,.42,.24,.08])]+[tube('l',L(s),[.6,.42,.3,.34]) for s in(-1,1) for L in(F,K)]+[ball('br',.16,(s*.42,-2.35,2.82),(1,1.5,.8)) for s in(-1,1)],.075,4,.55)
    bc=lambda p,n:mix(mix(mix('#2a3326','#6d7a48',nz(p,1.3)),'#141a16',(1-min(1,vor(p,2.6)*6))*.55),'#d8b27a',max(0,min(1,-n.z*1.4-.2))); paint(b,bc); setmat(b,SK)
    jw=fuse('jaw',[tube('j',[(0,-1.75,1.55),(0,-2.5,1.35),(0,-3.4,1.3),(0,-4.0,1.5)],[.6,.68,.72,.42],None,14,flat=.5),ball('ch',.42,(0,-3.7,1.32),(1.35,.9,.6))],.06,3,.5); paint(jw,lambda p,n:mix(bc(p,n),'#e2622c',max(0,min(1,n.z*1.6-.5)))); setmat(jw,SK)
    r=random.Random(5); T=[];U=[]
    for s in(-1,1):
        for i in range(7): y=-2.35-.26*i; x=s*(.62-.012*i*i*.4); T.append(tube('k',[(x,y,1.5),(x*1.02,y-.03,1.82+.12*(i%2)+(.3 if i==5 else 0))],[.075,.004],None,7))
        for i in range(6): y=-2.3-.23*i; x=s*(.5-.045*i); U.append(tube('k',[(x,y,2.02),(x,y-.02,1.72-.08*(i%2))],[.055,.004],None,6))
        for L in(F,K):
            for dx in(-.18,0,.18): U.append(tube('c',[(L(s)[3][0]+dx,L(s)[3][1]-.22,.14),(L(s)[3][0]+dx*1.3,L(s)[3][1]-.5,.02)],[.075,.004],None,6))
    tc=lambda p,n:mix('#8a7a52','#f5ecd0',nz(p,3)+.2); T=join('jteeth',T); paint(T,tc); setmat(T,HD); U=join('teeth',U); paint(U,tc); setmat(U,HD)
    P=[]
    for i in range(11): y=-1.5+i*.5; h=.85*math.sin(math.pi*(i+1.2)/12.5)+.15; z0=(2.95 if y<.6 else 2.95-(y-.6)*.52); P.append(tube('sp',[(0,y,z0-.2),(0,y+.12,z0+h*.5),(0,y+.4,z0+h)],[.17,.12,.01],None,8,flat=.4))
    for s in(-1,1):
        for i in range(5): y=-1.1+i*.65; P.append(tube('sp',[(s*.72,y,2.55),(s*.98,y+.2,2.85-.04*i)],[.13,.01],None,7))
    P=join('spines',P); paint(P,lambda p,n:mix('#4a3a2c','#d8c08a',max(0,p.z-2.75))); setmat(P,HD); smooth_(P)
    mo=blades('tuft_weed',b,760,.55,.05,lambda p,n:(n.x*.6,.25,-1),lambda p,n,u:mix('#24401f','#9ab548',u),lambda p,n:p.z>1.9 and n.z>.1 and p.y>-1.6 and nz(p,.8)>.42,.25,3,.3,.4,m=TUF)
    g=join('glow_throat',[ball('g',.11-.008*i,(s*(.5-.02*i),-2.2-.3*i,1.12+.02*i),(1,1,.6),sub=2) for s in(-1,1) for i in range(5)]); setmat(g,GL)
    B={'root':(None,(0,0,0)),'body':('root',(0,.2,1.8)),'neck':('body',(0,-1.4,2.2)),'head':('neck',(0,-1.75,2.25)),'jaw':('head',(0,-1.8,1.7)),'tail':('body',(0,1.9,1.7)),'tail2':('tail',(0,3.2,1.45))}; S=[('body',(0,1.4,1.8),(0,-1.0,2.0),1.05),('head',(0,-2.0,2.35),(0,-3.6,1.95),.6),('tail',(0,2.3,1.6),(0,3.0,1.5),.45),('tail2',(0,3.5,1.35),(0,5,1.0),.25)]; legs4(B,S,F,K,.42,.42)
    arm=armature(B); ao([b,jw,P],.5,.8); skin(b,arm,S); skin(mo,arm,S); rigid(jw,arm,'jaw'); rigid(T,arm,'jaw'); rigid(g,arm,'jaw'); G={n:U.vertex_groups.new(name=n) for n in('head','ffootL','ffootR','bfootL','bfootR')}; bind(U,arm)
    for v in U.data.vertices: G['head' if v.co.z>1 else ('f' if v.co.y<0 else 'b')+'foot'+('L' if v.co.x>0 else 'R')].add([v.index],1,'REPLACE')
    skin(P,arm,[x for x in S if x[0] in('body','tail','tail2')]); rigid(eyes(.5,-2.55,2.8,.12,'#ff9a2a',fwd=(.8,-.7,.2)),arm,'head'); saddle('s',(0,-.2,3.12),(.5,.6,.15),arm,(1.2,1.14,1.98),'#5a4a6a'); coral_crown([((.4,-2.2,2.95),(.6,.3,1)),((-.4,-2.2,2.95),(-.6,.3,1)),((0,-2.5,2.85),(0,.1,1)),((.7,-1.1,2.8),(.8,.2,1)),((-.7,-1.1,2.8),(-.8,.2,1))],.75,arm,'head',r=.085); finish('dredgemaw',arm,None,(14,3.6,(0,0,1.8)))
def leviathan():
    "the island's own head: seen once, at the end. 1 unit = 1 m at scale 12"
    reset(8); ms()
    b=fuse('body',[tube('n',[(0,3.6,-1.8),(0,2.2,-.6),(0,.9,.35),(0,-.2,.7)],[1.25,1.1,.95,.9],None,18),tube('h',[(0,.3,.75),(0,-.8,.9),(0,-1.9,.7),(0,-2.7,.35),(0,-3.0,.1)],[.95,1.05,.85,.5,.22],None,18,flat=.8),tube('j',[(0,-.4,.2),(0,-1.5,-.02),(0,-2.5,-.05)],[.7,.6,.28],None,14,flat=.55)]+[ball('br',.36,(s*.68,-1.35,1.25),(1,1.3,.7)) for s in(-1,1)],.075,5,.6)
    def c(p,n):
        k=mix('#24505a','#6fa79a',nz(p,1.1)); k=mix(k,'#153038',(1-min(1,vor(p,1.7)*5))*.6); k=mix(k,'#efe2bd',max(0,min(1,-n.z*1.3))); return mix(k,'#7f9a4a',max(0,min(1,(n.z-.4)*2))*max(0,nz(p,.9,4)*1.8-.7))
    paint(b,c); setmat(b,SK); r=random.Random(3); X=[]
    for s in(-1,1): branch((s*.5,-.4,1.6),(s*.7,.5,.9),1.5,.17,3,r,X,2,.4,.2,.7,7)
    X=join('coral',X); paint(X,lambda p,n:mix('#c8506a','#ffd0a8',nz(p,1.2)+p.z*.12-.2)); setmat(X,HD); smooth_(X)
    mo=blades('tuft_weed',b,900,.55,.05,lambda p,n:(n.x*.4,.3,-1),lambda p,n,u:mix('#2f5a2f','#b6cc62',u),lambda p,n:nz(p,.7)>.52 and n.z>-.2,.2,3,.3,.4,m=TUF)
    bn=[]; 
    for i in range(46):
        v=r.choice(b.data.vertices); d=v.normal; p=v.co; w=r.uniform(.05,.12); bn.append(tube('bn',[p,p+d*w*1.2],[w,w*.55],None,8))
    bn=join('barn',bn); paint(bn,lambda p,n:mix('#a59c86','#f4ecd8',nz(p,6))); setmat(bn,HD)
    E=eyes(.86,-1.55,1.02,.2,'#ffd98a',fwd=(1,-.45,.1)); lid=join('lid',[ball('l',.235,(s*.84,-1.52,1.04),sub=3) for s in(-1,1)]); paint(lid,lambda p,n:mix('#24505a','#6fa79a',nz(p,2))); setmat(lid,SK); smooth_(lid)
    ao([b],.45,.9); finish('leviathan',None,None,(11,2.5,(0,0,.3)))
globals()[WHICH](); print('TRIS',tris())
