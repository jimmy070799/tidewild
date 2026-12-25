import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
from mathutils import Euler
reset(6); VC=mat('rocky',vcol=True,rough=.92); LF=mat('leaf',vcol=True,rough=.8,double=True); CR=mat('crystal',vcol=True,rough=.15); GO=mat('glowfire','#ffb060',.5,emit='#ff7a20',strength=3); GL=mat('glow','#9ff5e0',.4,emit='#4fe8c8',strength=3); CLT=mat('cloth',vcol=True,rough=.9,double=True)
OBJ=[]
spots_=lambda p:1 if vor(p,9)<.12 else 0
def done(name,parts):
    "parts=[(objs,mat,paintfn)] -> one object, multi material"
    A=[]
    for os_,m,f in parts:
        o=join('q',os_) if len(os_)>1 else os_[0]
        if f: paint(o,f)
        elif not o.data.color_attributes.get('Col'): paint(o,lambda p,n:(1,1,1))
        setmat(o,m); A.append(o)
    solid=[a for a in A if a.data.materials[0] not in(LF,GL,GO)]
    if solid: ao(solid,.55,1.5 if max(max(abs(c) for c in v.co) for v in solid[0].data.vertices)>2 else .4,10)
    o=join(name,A); OBJ.append(o); return o
def leafcloud(cs,n,L,W,c1,c2,c3,seed,droop=-.35):
    "blade foliage on hidden blobs; shading normals follow the blob so crowns look soft"
    src=[ball('s',r,c,(1,1,sc),sub=3) for c,r,sc in cs]; s=join('s',src); zs=[c[2]-r for c,r,_ in cs]; lo=min(zs); hi=max(c[2]+r for c,r,_ in cs)
    o=blades('lf',s,n,L,W,lambda p,nn:(nn.x+nz(p,2)-.5,nn.y+nz(p,2,3)-.5,droop),lambda p,nn,u:mix(mix(mix(c1,c2,(p.z-lo)/(hi-lo)*.8+nn.z*.35),c3,max(0,nz(p,.7,seed)*1.8-1.05)),'#ffffff',.08*u),None,.9,2,.5,.9,seed=seed)
    bpy.data.objects.remove(s); return o
def trunk(pts,rad,seg=9): o=tube('t',pts,rad,None,seg); mod(o,'SUBSURF',levels=1); return smooth_(rough(o,.06*rad[0]*3,2.2,rad[0]*9))
bark=lambda a,b,moss=.0:(lambda p,n:mix(mix(a,b,nz((p.x*3,p.y*3,p.z*.6),1.5)),'#6f8f3a',moss*max(0,nz(p,.9)*1.8-.7+n.z*.3)))

# ---------------- trees
def fronds(top,n,L,W,c1,c2,droop,seed,lift=.55,N=6,leaflets=True):
    "arched palm / fern fronds as flat strips with a folded spine"
    vs=[];fs=[];cs=[];r=random.Random(seed)
    for i in range(n):
        a=i*2.39996+r.uniform(-.2,.2); d=V((math.cos(a),math.sin(a),0)); s=V((-d.y,d.x,0)); l=L*r.uniform(.8,1.15); q0=V(top); lf=lift*r.uniform(.5,1.3); b=len(vs)
        for k in range(N+1):
            u=k/N; p=q0+d*l*(u-.18*u*u)+V((0,0,l*(lf*u-droop*u*u))); w=W*math.sin(math.pi*min(1,u*.86+.12))**.8; z=V((0,0,-w*.45)); jag=1 if k%2 or not leaflets else .72
            vs+=[p-s*w*jag+z,p,p+s*w*jag+z]; e=mix(c1,c2,u*.8+r.random()*.2); m=mix(e,'#f2f2a0',.18); cs+=[e,m,e]
        for k in range(N):
            j=b+3*k; fs+=[(j,j+1,j+4,j+3),(j+1,j+2,j+5,j+4)]
    o=mesh('fr',vs,fs); at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(cs): at.data[i].color=(*c[:3],1)
    return smooth_(o)
def palm(name,h,lean,sd):
    T=[trunk([(0,0,-.5),(lean*.12,0,h*.25),(lean*.45,0,h*.6),(lean,0,h)],[.3,.2,.16,.13],8)]; tp=(lean,0,h)
    nuts=[ball('n',.16,(lean+math.cos(i*2.1)*.2,math.sin(i*2.1)*.2,h-.16),(1,1,1.15),sub=2) for i in range(4)]
    done(name,[(T+nuts,VC,lambda p,n:mix(mix('#6a4e36','#c2a47c',.5+.5*math.sin(p.z*15)),'#5d7a34',0) if p.z<h-.35 else mix('#5a3a22','#9a6a3a',nz(p,5))),([fronds(tp,13,3.1,.42,'#2c6a30','#b4d85a',.95,sd,.75)],LF,None)])
palm('palm_a',6.4,1.3,2); palm('palm_b',4.6,-.7,5)
def broad(name,h,sd,c1,c2,c3,flower=None):
    r=random.Random(sd); T=[trunk([(0,0,-.4),(r.uniform(-.1,.1),0,h*.3),(.25,.1,h*.62),(.1,0,h*.9)],[.5,.33,.24,.1])]; C=[((0,0,h),1.7,.7)]
    for i in range(5): a=i*1.257+r.random()*.5; R=r.uniform(1.2,1.9); z=h*r.uniform(.72,.92); C.append(((math.cos(a)*R,math.sin(a)*R,z),r.uniform(1.0,1.4),.65)); T.append(tube('b',[(.1,0,z-1.4),(math.cos(a)*R*.5,math.sin(a)*R*.5,z-.6),(math.cos(a)*R,math.sin(a)*R,z)],[.15,.1,.03],None,6))
    P=[(T,VC,bark('#4a3626','#a5835c',.35)),([leafcloud(C,520,.72,.2,c1,c2,c3,sd,-.25)],LF,None)]
    if flower: P.append(([ball('f',.13,V(c)+V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(.1,1))).normalized()*R*V((1,1,.7)).length/1.55,(1,1,.7),sub=1) for c,R,_ in C for _k in range(5)],CR,lambda p,n:mix(flower,'#fff4d8',nz(p,4)*.6)))
    done(name,P)
broad('tree_broad',4.8,3,'#2f6a30','#74b444','#c8dc62'); broad('tree_bloom',4.2,8,'#3a7038','#7db24c','#d8d868','#ff7f8a')
def jungle(name,h,sd):
    r=random.Random(sd); T=[trunk([(0,0,-.5),(r.uniform(-.1,.1),0,h*.3),(r.uniform(-.4,.4),r.uniform(-.3,.3),h*.65),(r.uniform(-.3,.3),0,h)],[.85,.5,.36,.18])]
    for i in range(6): a=i*1.05+r.random()*.4; T.append(tube('r',[(math.cos(a)*.2,math.sin(a)*.2,1.9),(math.cos(a)*.85,math.sin(a)*.85,.6),(math.cos(a)*1.8,math.sin(a)*1.8,-.3)],[.13,.24,.1],None,6))
    C=[]
    for i in range(6): a=i*1.047+r.random(); R=r.uniform(1.9,2.9); z=h*r.uniform(.72,.95); C.append(((math.cos(a)*R,math.sin(a)*R,z),r.uniform(1.4,1.9),.5)); T.append(tube('b',[(0,0,z-1.8),(math.cos(a)*R*.5,math.sin(a)*R*.5,z-.7),(math.cos(a)*R,math.sin(a)*R,z)],[.17,.12,.04],None,6))
    C.append(((0,0,h+.2),2.1,.55)); vs=[];fs=[]
    for i in range(18):
        c,R,_=r.choice(C); a=r.random()*6.28; x,y,z=c[0]+math.cos(a)*R*.75,c[1]+math.sin(a)*R*.75,c[2]-.3; L=r.uniform(1.5,4); b=len(vs); vs+=[(x-.05,y,z),(x+.05,y,z),(x+.04,y+.04,z-L*.6),(x-.04,y+.04,z-L*.6),(x,y,z-L)]; fs+=[(b,b+1,b+2,b+3),(b+3,b+2,b+4)]
    done(name,[(T,VC,bark('#3a2c22','#8a6e50',.8)),([leafcloud(C,620,1.0,.3,'#12402a','#3a8a3e','#9cc84a',sd)],LF,None),([mesh('m',vs,fs)],LF,lambda p,n:mix('#3e6a30','#a8c860',nz(p,1.5)))])
jungle('tree_jungle1',10,3); jungle('tree_jungle2',13,9)
done('tree_fern',[([trunk([(0,0,-.4),(.1,0,1.2),(.25,0,2.7)],[.26,.19,.16],8)],VC,lambda p,n:mix('#2e2018','#7a5638',.5+.5*math.sin(p.z*22+p.x*9))),([fronds((.25,0,2.65),15,2.3,.34,'#1f5a34','#a2d656',.7,4,.8)],LF,None)])
T=[tube('t',[(0,0,1.5),(.2,.1,2.6),(.1,-.1,3.9)],[.24,.2,.1],None,8)]; r=random.Random(6)
for i in range(9): a=i*.698; T.append(tube('r',[(math.cos(a)*.1,math.sin(a)*.1,1.75),(math.cos(a)*.7,math.sin(a)*.7,1.25+r.random()*.3),(math.cos(a)*1.35,math.sin(a)*1.35,-.6)],[.1,.075,.05],None,6))
done('tree_mangrove',[(T,VC,bark('#3a3028','#7d6a56',.7)),([leafcloud([((.2,0,4.0),1.5,.55),((1.2,.5,3.6),1.0,.5),((-1,-.4,3.7),1.1,.5),((.1,-1.1,3.5),.9,.5)],380,.6,.2,'#23452e','#6a8f45','#b0b85a',7,-.6)],LF,None)])
# highland pine
T=[trunk([(0,0,-.3),(0,0,3),(.1,0,7)],[.32,.2,.04],7)]; vs=[];fs=[];cs=[]; r=random.Random(8)
for t in range(9):
    z=1.3+t*.65; R=2.0-t*.2
    for k in range(11):
        a=k*.571+t*.4+r.uniform(-.15,.15); L=R*r.uniform(.8,1.15); d=V((math.cos(a),math.sin(a),0)); sd=V((-d.y,d.x,0)); b=len(vs)
        for u,w,dz in((.05,.12,.25),(.55,.36,.02),(1,.0,-.38)): c=d*L*u+V((0,0,z+dz)); vs+=[c-sd*w,c+V((0,0,.1)),c+sd*w]; e=mix('#1c4a48','#4f8a78',u); cs+=[e,mix('#3f7a6c','#c2e0cc',.2+u*.5),e]
        for i in(0,3): fs+=[(b+i,b+i+1,b+i+4,b+i+3),(b+i+1,b+i+2,b+i+5,b+i+4)]
o=mesh('p',vs,fs); at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
for i,c in enumerate(cs): at.data[i].color=(*c,1)
smooth_(o); done('tree_pine',[(T,VC,bark('#3a2c26','#7d6452')),([o],LF,None)])
# ---------------- rocks
def rock(name,s,sd,c1,c2,top,tk):
    o=ball('r',1,(0,0,0),s,sub=4); rough(o,.42*min(s),.8/min(s),sd); 
    for v in o.data.vertices: 
        k=.22*min(s); v.co=v.co.lerp(V((round(v.co.x/k)*k,round(v.co.y/k)*k,round(v.co.z/k)*k)),.5); v.co.z=max(v.co.z,-.35*s[2])
    o.data.update(); mod(o,'DECIMATE',ratio=.35); smooth_(o,38); done(name,[([o],VC,lambda p,n:mix(mix(c1,c2,nz(p,1.4/min(s))),top,max(0,min(1,(n.z-.55)*3+nz(p,2)*.6-.3))*tk))])

rock('rock_a',(1,1.2,.75),1,'#6a6258','#b8ab96','#7f9a44',.7); rock('rock_b',(1.6,1,1.5),4,'#5d5850','#a89c88','#7d9444',.7); rock('rock_snow',(1.3,1.1,1.2),6,'#4a525c','#98a2ac','#f6fafc',1); rock('cliff',(5,3.4,6),8,'#5f584c','#b0a288','#7a9a40',.8)
# scute: a hexagonal plate of the giant's shell, breaking through the ground
def scute(name,R,sd):
    r=random.Random(sd); vs=[];fs=[]; ring=[(1.04,-.8),(1.0,.12),(.93,.3),(.8,.34),(.78,.26),(.55,.36),(.53,.29),(.28,.42),(.0,.46)]
    for q,z in ring:
        for k in range(24): a=k*math.pi/12; h=.88/math.cos((a%(math.pi/3))-math.pi/6); vs.append((math.cos(a)*R*q*h,math.sin(a)*R*q*h,z*R*.42))
    for i in range(len(ring)-1):
        for k in range(24): j=i*24; fs.append((j+k,j+(k+1)%24,j+24+(k+1)%24,j+24+k))
    o=mesh('s',vs,fs); rough(o,.018*R,1.6/R,sd); smooth_(o,28); done(name,[([o],VC,lambda p,n:mix(mix(mix('#3f6460','#9cc0a4',nz(p,1.1)),'#f0e4b4',.55 if n.z<.8 else 0),'#6f9440',max(0,nz(p,.7,3)*1.7-.85)*max(0,n.z)))])
scute('scute_a',3.2,2); scute('scute_b',5.2,5)
r=random.Random(3); X=[]
for i in range(5): branch((math.cos(i*1.3)*.25,math.sin(i*1.3)*.25,-.1),(math.cos(i*1.3)*.6,math.sin(i*1.3)*.6,1),.7,.09,2,r,X,2,.35,.3,.72,6)
done('coral',[(X,CR,lambda p,n:mix('#d8486a','#ffc09a',nz(p,2)+p.z*.25))])
# ---------------- plants
def bush(name,berry,c1,c2,c3,fruit):
    C=[((0,0,.5),.6,.8),((.45,.2,.4),.42,.8),((-.4,-.2,.42),.45,.8)]; r=random.Random(3); P=[([leafcloud(C,170,.3,.075,c1,c2,c3,2,-.1)],LF,None)]
    done(name,P)
    if berry: B=[ball('b',.055,(math.cos(i*2.4)*(.35+.2*r.random()),math.sin(i*2.4)*(.35+.2*r.random()),.35+.55*r.random()),sub=2) for i in range(16)]; done(name+'_fruit',[(B,CR,fruit)])
def plant(name,n,L,W,c1,c2,lift,extra=None):
    vs=[];fs=[];cs=[]; r=random.Random(n)
    for i in range(n):
        a=i*2.4; l=L*r.uniform(.7,1.2); d=V((math.cos(a),math.sin(a),0)); s=V((-d.y,d.x,0)); b=len(vs); N=4
        for k in range(N+1): u=k/N; c=d*l*u*(1-lift*.6)+V((0,0,l*(lift*u*1.2-u*u*(1-lift)*.5))); w=W*math.sin(math.pi*min(1,u*.85+.15)); vs+=[c-s*w,c+s*w]; q=mix(c1,c2,u); cs+=[q,q]
        for k in range(N): j=b+2*k; fs.append((j,j+1,j+3,j+2))
    o=mesh('p',vs,fs); at=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,c in enumerate(cs): at.data[i].color=(*c,1)
    done(name,[([smooth_(o)],LF,None)]+(extra or []))
def shroom(name,n,s,sd):
    r=random.Random(sd); X=[];Y=[]
    for i in range(n): a=i*2.4; R=s*.55*math.sqrt(i); x,y=math.cos(a)*R,math.sin(a)*R; h=s*r.uniform(.5,1.2); X.append(tube('s',[(x,y,-.05),(x+.03,y,h)],[s*.13,s*.09],None,8)); q=lathe('c',[(0,h-.02*s),(s*.42,h-.06*s),(s*.46,h),(s*.3,h+s*.2),(0.01,h+s*.27)],None,14); q.data.transform(Matrix.Translation((x+.03,y,0))); Y.append(smooth_(q))
    done(name,[(X,VC,lambda p,n:'#e6d8bd'),(Y,VC,lambda p,n:mix(mix('#8a3b22','#dd8a44',nz(p,4/s)),'#fff0d0',1 if vor(p,5/s)<.07 or n.z<-.5 else 0))])

bush('bush',True,'#256034','#6aa840','#c2d85a',lambda p,n:mix('#d81e4a','#ff8a5a',n.z)); bush('scrub',False,'#2f6a34','#7ab048','#d8dc6a',None)
plant('fern',11,1.0,.11,'#1f5a30','#8cc850',.6); plant('bigleaf',7,1.5,.3,'#1c5a3a','#7cc258',.75); plant('grassy',14,.7,.03,'#4a7a34','#c8d86a',.9); plant('dunegrass',16,.8,.022,'#7a8a44','#e0d890',.95)
plant('reed',12,1.8,.03,'#4d6a2c','#cdbf6a',.95,[([tube('h',[(math.cos(i*2.4)*.14,math.sin(i*2.4)*.14,1.4+.1*i),(math.cos(i*2.4)*.17,math.sin(i*2.4)*.17,1.7+.1*i)],[.04,.035],None,6) for i in range(4)],VC,lambda p,n:'#7a4a2a')])
plant('herb',9,.42,.06,'#1f6a5a','#7fe0b0',.7,[([ball('f',.055,(math.cos(i*1.6)*.13,math.sin(i*1.6)*.13,.42+.05*(i%3)),(1,1,1.3),sub=2) for i in range(5)],CR,lambda p,n:'#ffd24a')])
vs=[];fs=[]
for i in range(5):
    a=i*1.9; x,y,R=math.cos(a)*.75*(i>0),math.sin(a)*.75*(i>0),.42-.04*i; b=len(vs); vs.append((x,y,.0)); 
    for k in range(13): t=.25+k*(6.283-.5)/12+a; vs.append((x+math.cos(t)*R,y+math.sin(t)*R,.03))
    for k in range(12): fs.append((b,b+1+k,b+2+k))
done('lily',[([mesh('l',vs,fs)],LF,lambda p,n:mix('#2f7a44','#a8d85a',nz(p,2))),([lathe('f',[(.03,.02),(.1,.08),(.16,.2),(.02,.12)],None,8)],CR,lambda p,n:mix('#ff8fc0','#fff0f4',p.z*5))])
def cap(name,n,s,sd):
    r=random.Random(sd); X=[];Y=[]
    for i in range(n): a=i*2.4; R=s*.6*math.sqrt(i); x,y=math.cos(a)*R,math.sin(a)*R; h=s*r.uniform(.8,1.7); X.append(tube('s',[(x,y,-.05),(x+.03,y,h)],[s*.12,s*.08],None,8)); q=lathe('c',[(0,h-.02*s),(s*.4,h-.18*s),(s*.44,h-.08*s),(s*.32,h+s*.2),(0.01,h+s*.42)],None,14); q.data.transform(Matrix.Translation((x+.03,y,0))); Y.append(smooth_(q))
    done(name,[(X,VC,lambda p,n:'#e8dcf0'),(Y,CR,lambda p,n:mix(mix('#6a2fa8','#b87af0',nz(p,4/s)),'#f0e0ff',1 if vor(p,5/s)<.06 or n.z<-.5 else 0))])
cap('sleepcap',6,.26,2)
# ---------------- gather nodes
X=branch((0,0,.1),(1,.3,.08),.9,.07,2,random.Random(4),[],2,.3,.02,.7,6)+[tube('l',[(-.6,-.15,.1),(.6,.1,.12)],[.09,.07],None,8)]; done('drift',[(X,VC,bark('#8a765c','#dccbae'))])
done('pebble',[([stone('s',(.42,.36,.3),(0,0,.1),(0,0,.3),2),stone('s',(.26,.3,.22),(.36,.14,.07),(0,0,1),3),stone('s',(.22,.2,.18),(-.3,.2,.05),(0,0,2),5)],VC,lambda p,n:mix('#77726a','#d0c8b8',nz(p,4)))])
o=ball('r',1,(0,0,.3),(1.15,1.0,.95),sub=4); rough(o,.38,.9,21); mod(o,'DECIMATE',ratio=.3); smooth_(o,38); done('stonenode',[([o],VC,lambda p,n:mix(mix('#6e675c','#c2b7a2',nz(p,1.5)),'#8fa04c',max(0,n.z-.75)*2))])
o=ball('r',1,(0,0,.3),(1.1,1.05,1.0),sub=4); rough(o,.4,.95,33); mod(o,'DECIMATE',ratio=.3); smooth_(o,38); r=random.Random(9); X=[]
for i in range(11): d=V((r.uniform(-1,1),r.uniform(-1,1),r.uniform(.0,1))).normalized(); p=V((0,0,.3))+d*.82; X.append(ball('v',r.uniform(.14,.24),p,(1,1,.8),sub=1))
done('orenode',[([o],VC,lambda p,n:mix('#3d3a40','#7d7680',nz(p,1.8))),(X,CR,lambda p,n:mix('#d07a28','#ffdc86',nz(p,5)))])
# ---------------- shore dressing
X=[];P_=[]
for i in range(9): y=-4+i; w=1.9*math.sin(math.pi*(i+1.2)/11)**.6; X.append(tube('rb',[(0,y,0),(w*.7,y,.35),(w,y,1.3),(w*.95,y,2.3 if i%3 else 1.5)],[.13,.11,.1,.07],None,6)); X.append(tube('rb',[(0,y,0),(-w*.7,y,.35),(-w,y,1.3),(-w*.9,y,1.9 if i%2 else 1.0)],[.13,.11,.1,.07],None,6))
X.append(tube('kl',[(0,-5.2,1.5),(0,-4.4,.2),(0,0,-.05),(0,4.4,.15),(0,5,1.7)],[.15,.2,.2,.2,.15],None,8))
for j in range(4):
    for i in range(7):
        if (i*3+j*5)%7==2: continue
        y=-3.5+i; w=1.9*math.sin(math.pi*(i+1.7)/11)**.6; k=.25+.33*j; X.append(box('pl',(.07,1.04,.3),(w*(.62+.38*min(1,k)),y,.35+j*.36),None,.012)) if (i+j)%5 else None
MS=[tube('ms',[(0,.6,0),(.35,.8,3.2),(.9,1.1,5.6)],[.17,.14,.08],None,8),tube('yd',[(-1.3,.9,4.0),(2.3,1.2,4.5)],[.07,.05],None,6)]
vs=[];fs=[]
for i in range(9):
    for k in range(7): u=i/8; w=k/6; vs.append((-1.1+3.1*u,.95+.3*u+.35*math.sin(w*3)*(.4+u*.5),4.05+.45*u-w*(2.7-.9*abs(math.sin(u*7)))))
for i in range(8):
    for k in range(6): 
        if (i,k) in((2,4),(2,5),(5,5),(5,4),(6,5)): continue
        j=i*7+k; fs.append((j,j+1,j+8,j+7))
done('wreck',[([x for x in X if x]+MS,VC,bark('#4f4236','#a8937a',.35)),([smooth_(mesh('sl',vs,fs))],CLT,lambda p,n:mix('#d8c8a2','#fff4dc',nz(p,1.5)))])
q=lathe('b',[(0,0),(.09,.0),(.1,.05),(.1,.26),(.05,.34),(.04,.42),(.05,.43)],None,12); q.data.transform(Matrix.Rotation(1.25,4,'X')); done('bottle',[([smooth_(q)],CR,lambda p,n:mix('#2f8a6a','#a8f0c8',nz(p,6))),([ball('g',.05,(0,-.16,.12),(1,2.4,1),sub=2)],GL,None)])
X=[tube('r',[(s*.1,y,.05),(s*(1.0-.1*abs(y)),y+.1,.75),(s*(.7-.1*abs(y)),y+.2,1.6-.2*abs(y))],[.1,.08,.02],None,7) for s in(-1,1) for y in(-1.2,-.6,0,.6,1.2)]+[tube('sp',[(0,-1.8,.1),(0,1.8,.1)],[.14,.08],None,8)]; done('bones',[(X,VC,lambda p,n:mix('#a5967a','#f4ead0',nz(p,2)))])
done('shells',[([lathe('s',[(.02,0),(.12,.04),(.1,.12),(.01,.26)],None,8)]+[ball('s',.09,(.3,.1,.03),(1,1.2,.4),sub=2),ball('s',.07,(-.2,.25,.03),(1.2,1,.4),sub=2)],CR,lambda p,n:mix('#f0a890','#fff4e4',nz(p,6)))])
r=random.Random(4); X=[]
for i in range(60): a=r.random()*6.28; R=r.uniform(.8,1.25); d=V((-math.sin(a),math.cos(a),r.uniform(-.2,.2))); p=V((math.cos(a)*R,math.sin(a)*R,r.uniform(.05,.45))); X.append(tube('t',[p-d*.6,p,p+d*.6],[.03,.035,.02],None,5))
done('nest',[(X,VC,bark('#5a4630','#c0a070')),([ball('e',.2,(math.cos(i*2.1)*.35,math.sin(i*2.1)*.35,.22),(1,1,1.3),sub=2) for i in range(3)],CR,lambda p,n:mix('#e8dcc0','#7a9ab0',spots_(p)))])
# ---------------- pearl and horn
done('pearl',[([ball('p',.3,(0,0,.3),sub=3)],GL,None)])
pts=[];rad=[]
for i in range(30): u=i/29; a=-.4+u*4.4; R=1.15*(1-u)**.55+.12; pts.append((0,.2+math.cos(a)*R*.9,2.4+math.sin(a)*R)); rad.append(.95*(1-u)**1.3+.07)
H=tube('h',pts,rad,None,16); H2=lathe('rim',[(.8,0),(1.0,.1),(1.08,.25),(.92,.2),(.7,.05)],None,20); H2.data.transform(Matrix.Translation((0,pts[0][1],pts[0][2]))@Matrix.Rotation(1.9,4,'X')); ST=[tube('l',[(s*.95,y,-.2),(s*.5,y*.4,1.8)],[.14,.1],None,7) for s in(-1,1) for y in(-.9,1.1)]+[box('b',(2.6,3,.22),(0,.1,.05),None,.06)]
done('horn',[([smooth_(H),smooth_(H2)],CR,lambda p,n:mix(mix('#b86a4a','#fff0d8',.5+.5*math.sin(math.atan2(p.z-2.4,p.y-.2)*16)),'#7ae0d0',max(0,nz(p,.9)*1.5-.9))),(ST,VC,bark('#5a4630','#b0906a')),([ball('g',.17,(x,-1.15,.32),sub=2) for x in(-.7,0,.7)],GL,None)])
def box(name,size,loc=(0,0,0),m=None,bevel=0,parent=None):
    def f(bm):
        bmesh.ops.create_cube(bm,size=1); bmesh.ops.scale(bm,vec=size,verts=bm.verts); bmesh.ops.translate(bm,vec=loc,verts=bm.verts)
        if bevel and max(size)>.45: bmesh.ops.bevel(bm,geom=bm.edges[:],offset=bevel,segments=1,affect='EDGES')
    from bl_kit import _bm
    return _bm(name,f,m,parent)
# ---------------- building pieces: 3 m cells, 2.8 m storeys. floors have their top at z=0, walls stand on z=0
wdc=lambda p,n:mix(mix('#7a5636','#c79a64',nz((p.x*2.2,p.y*2.2,p.z*2.2),1.1)),'#4a3220',max(0,.06-vor(p,1.7))*7)
stc=lambda p,n:mix(mix('#77736a','#c4bcaa',nz(p,1.6)),'#7a9050',max(0,nz(p,.8,5)*1.7-1.05))
def planks(w,h,t,n,axis='z',o=(0,0,0),sd=1):
    r=random.Random(sd); X=[]
    for i in range(n):
        if axis=='z': X.append(box('p',(w/n-.012,t*r.uniform(.8,1.1),h-r.uniform(0,.03)),(o[0]-w/2+w/n*(i+.5),o[1],o[2]+h/2),None,.018))
        else: X.append(box('p',(w-r.uniform(0,.03),h/n-.012,t*r.uniform(.85,1.1)),(o[0],o[1]-h/2+h/n*(i+.5),o[2]),None,.018))
    return X
def logs(ps,r=.09): return [tube('l',[a,b],[r,r*.92],None,8) for a,b in ps]
def blocks(w,h,t,o=(0,0,0),sd=1,bw=.75,bh=.47):
    r=random.Random(sd); X=[]; n=max(1,round(h/bh))
    for j in range(n):
        x=-w/2; first=True
        while x<w/2-.05: L=min(bw*r.uniform(.7,1.25)*(.55 if first and j%2 else 1),w/2-x); L=L if w/2-x-L>.22 else w/2-x; X.append(box('b',(L-.025,t*r.uniform(.9,1.05),h/n-.025),(o[0]+x+L/2,o[1],o[2]+h/n*(j+.5)),None,.035)); x+=L; first=False
    return X
def B(name,parts): done(name,parts)
for t in('w','s'):
    st=t=='s'; WL=(lambda w,h,o,sd:blocks(w,h,.26,o,sd)) if st else (lambda w,h,o,sd:planks(w,h,.12,max(1,round(w/.33)),'z',o,sd)); C=stc if st else wdc; k='st_' if st else 'wd_'
    fr=[] if st else logs([((-1.47,0,0),(-1.47,0,2.8)),((1.47,0,0),(1.47,0,2.8)),((-1.5,-.09,.35),(1.5,-.09,.35)),((-1.5,-.09,2.45),(1.5,-.09,2.45))],.1)
    B(k+'wall',[(WL(3,2.8,(0,0,0),1)+fr,VC,C)])
    dr=WL(.85,2.8,(-1.075,0,0),2)+WL(.85,2.8,(1.075,0,0),3)+WL(1.3,.55,(0,0,2.25),4); B(k+'doorway',[(dr+(logs([((-.68,0,0),(-.68,0,2.3)),((.68,0,0),(.68,0,2.3)),((-.75,0,2.28),(.75,0,2.28))],.08)),VC,C)])
    wn=WL(3,.95,(0,0,0),5)+WL(3,.7,(0,0,2.1),6)+WL(.8,1.15,(-1.1,0,.95),7)+WL(.8,1.15,(1.1,0,.95),8); B(k+'window',[(wn+logs([((-.7,0,.95),(.7,0,.95)),((-.7,0,2.1),(.7,0,2.1)),((0,0,.95),(0,0,2.1)),((-.7,0,1.5),(.7,0,1.5))],.045),VC,C)])
    if st: fl=[box('b',(.97,.97,.2),(x,y,-.1),None,.03) for x in(-1,0,1) for y in(-1,0,1)]
    else: fl=planks(3,3,.12,9,'y',(0,0,-.06),9)+logs([((-1.2,-1.5,-.2),(-1.2,1.5,-.2)),((1.2,-1.5,-.2),(1.2,1.5,-.2))],.09)
    B(k+'floor',[(fl,VC,C)])
    if st: sk=[o for s in(0,1,2,3) for o in (lambda X:[x.data.transform(Matrix.Rotation(s*math.pi/2,4,'Z')) or x for x in X])(blocks(3,2.6,.24,(0,-1.38,-2.75),s+3,.95,.52))]+[box('b',(.97,.97,.2),(x,y,-.1),None,.03) for x in(-1,0,1) for y in(-1,0,1)]
    else: sk=planks(3,3,.14,9,'y',(0,0,-.07),11)+logs([((x,y,-2.8),(x,y,-.1)) for x in(-1.35,0,1.35) for y in(-1.35,1.35)]+[((-1.5,y,-.22),(1.5,y,-.22)) for y in(-1.38,1.38)]+[((x,-1.5,-.22),(x,1.5,-.22)) for x in(-1.38,1.38)]+[((-1.4,y,-1.5),(1.4,y,-.35)) for y in(-1.38,1.38)],.11)
    B(k+'base',[(sk,VC,C)])
    # wedge roof: low edge at blender y=-1.5, high edge y=1.5
    if st:
        X=[]
        for i in range(6): y=-1.42+i*.52; X+=[box('t',(.58,.62,.07),(-1.22+j*.61+(.06 if i%2 else 0)-.03,y+.16,.12+i*.283),None,.02) for j in range(5)]
        for q in X:
            c=sum((v.co for v in q.data.vertices),V())/len(q.data.vertices); q.data.transform(Matrix.Translation(c)@Matrix.Rotation(.42,4,'X')@Matrix.Translation(-c))
        sd_=[mesh('g',[(x-.1,-1.5,0),(x-.1,1.5,0),(x-.1,1.5,1.55),(x+.1,-1.5,0),(x+.1,1.5,0),(x+.1,1.5,1.55)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(0,3,5,2)]) for x in(-1.38,1.38)]; B(k+'roof',[(X,VC,lambda p,n:mix(mix('#7a3f30','#d0785a',nz(p,2.2)),'#7a9050',max(0,nz(p,.8,5)*1.7-1.05))),(sd_,VC,stc)])
    else:
        src=mesh('sr',[(-1.62,-1.75,-.02),(1.62,-1.75,-.02),(1.62,1.55,1.68),(-1.62,1.55,1.68)],[(0,1,2,3)]); mod(src,'SUBSURF',levels=3,subdivision_type='SIMPLE')
        th=blades('th',src,560,.85,.075,lambda p,n:(0,-1,-.5),lambda p,n,u:mix(mix('#8a6a34','#d8b45e',nz(p,2)),'#fbe6a0',u*.45),None,.06,2,.02,.12,seed=4); src2=src; mod(src2,'SOLIDIFY',thickness=.08); paint(src2,lambda p,n:mix('#6a4e2a','#b08a48',nz(p,3)))
        sd_=[mesh('g',[(x-.05,-1.5,0),(x-.05,1.5,0),(x-.05,1.5,1.55),(x+.05,-1.5,0),(x+.05,1.5,0),(x+.05,1.5,1.55)],[(0,2,1),(3,4,5),(0,1,4,3),(1,2,5,4),(0,3,5,2)]) for x in(-1.42,1.42)]; B(k+'roof',[([src2],VC,lambda p,n:mix('#6a4e2a','#b08a48',nz(p,3))),([th],LF,None),(sd_,VC,wdc)])
    X=[]
    for i in range(7): X.append(box('t',(2.8,.5,.13 if not st else .4),(0,-1.28+i*.43,(i+1)*.4-(.065 if not st else .2)),None,.025))
    if not st: X+=logs([((s*1.3,-1.6,0),(s*1.3,1.5,2.75)) for s in(-1,1)],.1)
    B(k+'stairs',[(X,VC,C)])
    X=(logs([((-1.4+i*.35,0,-.7),(-1.4+i*.35,.02,1.25+.12*(i%2))) for i in range(9)]+[((-1.55,.09,.45),(1.55,.09,.5)),((-1.55,.09,.95),(1.55,.09,.92))],.075) if not st else blocks(3,1.9,.32,(0,0,-.7),12)); B(k+'fence',[(X,VC,C)])
B('wd_door',[(planks(1.24,2.2,.08,4,'z',(.62,0,.02),4)+[box('r',(1.1,.05,.14),(.62,-.06,z),None,.01) for z in(.5,1.75)],VC,lambda p,n:mix(wdc(p,n),'#3a7a78',.55)),([ball('k',.05,(1.1,-.09,1.05),sub=2)],CR,lambda p,n:'#ffcf6a')])
S=[stone('s',(.32,.26,.28),(math.cos(a)*.62,math.sin(a)*.62,.08),(0,0,a),i) for i,a in enumerate(k*.63 for k in range(10))]; LG=[tube('l',[(math.cos(a)*.42,math.sin(a)*.42,.06),(-math.cos(a)*.1,-math.sin(a)*.1,.4)],[.07,.05],None,7) for a in(0,1.25,2.5,3.8,5)]
done('campfire',[(S,VC,lambda p,n:mix('#5a564e','#b0a898',nz(p,4))),(LG,VC,bark('#17110e','#5a4230')),([ball('e',.28,(0,0,.06),(1,1,.35),sub=2)],GO,None),(logs([((-.75,0,0),(-.6,0,1.05)),((.75,0,0),(.6,0,1.05)),((-.8,0,1.0),(.8,0,1.0))],.03),VC,wdc)])
X=[box('t',(2.2,.95,.12),(0,0,.95),None,.03)]+[box('l',(.14,.14,.95),(x,y,.45),None,.02) for x in(-.95,.95) for y in(-.35,.35)]+[box('b',(2.0,.08,.1),(0,.35,.4),None,.01),box('rk',(2.1,.08,.8),(0,.46,1.4),None,.02)]; Y=[tube('h',[(-.6,.38,1.7),(-.6,.36,1.2)],[.03,.03],None,6),box('hh',(.32,.14,.14),(-.6,.36,1.7),None,.03),tube('h',[(.1,.38,1.75),(.12,.36,1.3)],[.02,.05],None,6),stone('w',(.5,.32,.3),(.55,-.1,1.15),(0,0,.3),3),ball('b',.12,(-.2,-.2,1.1)),tube('r',[(-.9,-.1,1.05),(-.45,-.1,1.05)],[.09,.09],None,8)]
done('bench',[(X,VC,wdc),(Y,VC,lambda p,n:mix('#6a665e','#d0c4a8',nz(p,4)))])
q=lathe('k',[(1.0,-.1),(1.02,.4),(.95,1.1),(.7,1.7),(.42,2.1),(.4,2.9),(.46,3.0),(.32,3.0),(.3,2.2)],None,20); rough(q,.06,2,3); done('forge',[([smooth_(q)],VC,lambda p,n:mix(mix('#8a5a44','#d09a74',nz(p,2)),'#2a1a16',max(0,p.z-2.3)*1.2)),([tube('m',[(0,-.85,.55),(0,-1.08,.55)],[.42,.36],None,14)],VC,lambda p,n:'#4a352c'),([ball('g',.3,(0,-.93,.55),(1,.62,1),sub=3)],GO,None),([box('t',(.8,.5,.5),(1.35,-.2,.2),None,.04),box('t',(.9,.3,.16),(1.35,-.2,.55),None,.04)],VC,lambda p,n:mix('#4a4e52','#9aa0a2',nz(p,4)))])
X=[box('c',(1.3,.9,.7),(0,0,.38),None,.05),box('l',(1.36,.96,.18),(0,0,.82),None,.06)]; done('chest',[(X,VC,lambda p,n:mix(wdc(p,n),'#c89a4a',1 if abs(abs(p.x)-.42)<.06 else 0)),([box('k',(.2,.06,.24),(0,-.48,.68),None,.02)],CR,lambda p,n:'#ffcf6a')])
X=logs([((x,-1.05,.22),(x,1.05,.22)) for x in(-.62,.62)]+[((-.7,y,.22),(.7,y,.22)) for y in(-1.0,1.0)]+[((x,y,0),(x,y,.6 if y>0 else .4)) for x in(-.65,.65) for y in(-1.02,1.02)],.06); q=box('m',(1.2,2.0,.2),(0,0,.34),None,.08); mod(q,'SUBSURF',levels=1); w=box('b',(1.26,1.25,.16),(0,-.35,.42),None,.07); mod(w,'SUBSURF',levels=1); pl=box('p',(.8,.36,.16),(0,.72,.5),None,.07); mod(pl,'SUBSURF',levels=1)
done('bed',[(X,VC,wdc),([smooth_(q),smooth_(pl)],CLT,lambda p,n:mix('#e0d0a8','#fff6e0',nz(p,4))),([smooth_(w)],CLT,lambda p,n:mix(mix('#c8452f','#f08050',nz(p,4)),'#fff0d0',1 if abs((p.y*3)%1-.5)<.09 else 0))])
done('lantern',[(logs([((0,0,-.3),(0,0,2.3)),((0,.05,2.25),(0,-.5,2.4))],.05),VC,wdc),([ball('g',.17,(0,-.48,2.05),(1,1,1.2),sub=2)],GO,None),([tube('c',[(0,-.48,2.36),(0,-.48,2.2)],[.06,.19],None,8)],VC,lambda p,n:'#5a4028')])
X=[box('b',(2.2,.1,.5),(0,s*.4,.55),None,.03) for s in(-1,1)]+[box('b',(.1,.8,.5),(s*1.05,0,.55),None,.03) for s in(-1,1)]+[box('b',(2.1,.8,.08),(0,0,.36),None,.02)]+logs([((x,y,-.2),(x*.95,y*.9,.4)) for x in(-.95,.95) for y in(-.38,.38)],.06); done('trough',[(X,VC,wdc),([ball('f',.17,(-.8+.32*i,.12*(-1)**i,.62),sub=2) for i in range(6)],CR,lambda p,n:mix('#d81e4a','#ffb04a',nz(p,2)))])
# ---------------- previews
OBJ_=[o for o in OBJ]; sets_=[('nature',[o for o in OBJ_ if not o.name.startswith(('wd_','st_','camp','bench','forge','chest','bed','lantern','trough','horn','pearl','wreck'))]),('build',[o for o in OBJ_ if o.name.startswith(('wd_','st_','camp','bench','forge','chest','bed','lantern','trough','horn','pearl','wreck'))])]
for nm,g in sets_:
    for o in OBJ_: o.hide_render=o not in g
    x=0;y=0;rowh=0
    for o in sorted(g,key=lambda o:-max(max(abs(v.co.x),abs(v.co.y),v.co.z*.5) for v in o.data.vertices)):
        R=max(max(abs(v.co.x),abs(v.co.y)) for v in o.data.vertices)+.35
        if x+2*R>(46 if nm=='nature' else 30): x=0; y-=rowh*1.0; rowh=0
        o.location=(x+R,y-R,0); x+=2*R; rowh=max(rowh,2*R)
    H_=-(y-rowh); W_=46 if nm=='nature' else 30; preview(f'{PRE}{nm}.png',H_*.5+W_*.75,W_*.85,(W_/2,y/2-3,0),0,1300)
for o in OBJ_: o.location=(0,0,0); o.hide_render=False; print(o.name,sum(len(p.vertices)-2 for p in o.data.polygons),end='; ')
for nm,r in(('palm_a',.55),('palm_b',.55),('tree_broad',.3),('tree_bloom',.3),('tree_jungle1',.28),('tree_jungle2',.28),('tree_fern',.55),('tree_mangrove',.32),('tree_pine',.45)):
    a=bpy.data.objects[nm]; b=a.copy(); b.data=a.data.copy(); b.name=nm+'_lo'; bpy.context.collection.objects.link(b); m=b.modifiers.new('d','DECIMATE'); m.ratio=r; active(b); bpy.ops.object.modifier_apply(modifier='d'); b.data.validate()
print(); export(OUT+'world.glb',anim=False)
