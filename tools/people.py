import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rig import *
# The castaway (with three craftable gear sets) and the hand tools
AR=lambda s:[(s*.19,.01,1.43),(s*.31,.03,1.17),(s*.37,-.03,.93)]
LG=lambda s:[(s*.095,0,.93),(s*.115,-.015,.5),(s*.125,.025,.09)]
BONES={'root':(None,(0,0,0)),'hips':('root',(0,0,.95)),'spine':('hips',(0,0,1.08)),'chest':('spine',(0,0,1.25)),'neck':('chest',(0,.01,1.5)),'head':('neck',(0,0,1.58))}
SEG=[('hips',(0,0,.98),(0,0,.92),.17),('spine',(0,0,1.08),(0,0,1.18),.16),('chest',(0,0,1.28),(0,0,1.42),.18),('neck',(0,.01,1.5),(0,0,1.56),.07),('head',(0,-.01,1.62),(0,-.01,1.76),.12)]
for s,n in((1,'L'),(-1,'R')):
    a=AR(s);l=LG(s); BONES.update({'arm'+n:('chest',a[0]),'fore'+n:('arm'+n,a[1]),'hand'+n:('fore'+n,a[2]),'leg'+n:('hips',l[0]),'shin'+n:('leg'+n,l[1]),'foot'+n:('shin'+n,l[2])})
    SEG+=[('arm'+n,V(a[0])*.8+V(a[1])*.2,a[1],.06),('fore'+n,a[1],a[2],.05),('hand'+n,a[2],V(a[2])+V((0,-.01,-.12)),.05),('leg'+n,V(l[0])*.8+V(l[1])*.2,l[1],.085),('shin'+n,l[1],l[2],.06),('foot'+n,V(l[2])+V((0,0,-.02)),(l[2][0],-.12,.03),.05)]
def cloth(name,prof,seg=28,fold=.02,nf=7,open_=0,front=0,seed=0):
    "draped surface of revolution: prof=[(rx,ry,z,yoff)]"
    vs=[];fs=[];M=len(prof); r=random.Random(seed); ph=r.random()*6
    for i,(rx,ry,z,yo) in enumerate(prof):
        for k in range(seg+1):
            a=-math.pi/2+open_+(2*math.pi-2*open_)*k/seg; w=1+fold*(i/(M-1))*math.sin(a*nf+ph)*(1+.4*math.sin(a*3)); vs.append((math.cos(a)*rx*w,yo+math.sin(a)*ry*w,z+front*(i/(M-1))*math.sin(a)*.05+.012*(i==M-1)*math.sin(a*13)))
    for i in range(M-1):
        for k in range(seg): j=i*(seg+1)+k; fs.append((j,j+1,j+seg+2,j+seg+1))
    o=mesh(name,vs,fs); mod(o,'SOLIDIFY',thickness=.012); mod(o,'SUBSURF',levels=1); return smooth_(o)
def person(guide=False):
    k=1.12 if guide else 1.
    sk='#b07a52'; 
    B=[tube('t',[(0,0,.9),(0,0,1.02),(0,0,1.18),(0,0,1.32),(0,0,1.45),(0,.01,1.5)],[.145*k,.135*k,.135*k,.165*k,.13,.06],flat=.72),tube('n',[(0,.01,1.46),(0,0,1.6)],[.06,.052])]
    for s in(-1,1): B+=[tube('a',AR(s),[.068,.05,.036]),tube('l',LG(s),[.1*k,.066,.048]),ball('sh',.075,(s*.18,.01,1.42)),ball('hn',.045,(s*.375,-.035,.86),(.75,1,1.35)),tube('th',[(s*.36,-.05,.9),(s*.345,-.09,.85)],[.018,.013])]
    b=fuse('body',B,.017,3,.4)
    def cb(p,n):
        if p.z<.98 and abs(p.x)<.27: c=mix('#24555e','#4d8a8c',nz(p,9)) if p.z>.42 else sk if not guide else mix('#3a2f3a','#5b4a55',nz(p,9)); return mix(c,'#6b5a42',(.6 if p.z>.42 and p.z<.47 else 0))
        if abs(p.x)>.3 and p.z<.93: return mix(sk,'#c68d68',nz(p,8)*.3)
        if p.z>1.5: return sk
        if p.z<1.2 and abs(p.x)>.25: return mix(sk,'#f4e6c8',1 if p.z<1.0 and p.z>.955 else 0)
        return mix('#d9c8a4','#fbf0d8',nz(p,10)) if not guide else mix('#6b7a5a','#93a27a',nz(p,10))
    paint(b,cb)
    h=ball('hd',.115,(0,-.005,1.68),(.86,.98,1.16),sub=4)
    for v in h.data.vertices:
        p=v.co
        if p.z<1.64: p.x*=1-(1.64-p.z)*2.0; p.y-=(1.64-p.z)*.22
        nl=V((p.x/.022,(p.z-1.665)/.04)).length
        if p.y<-.08 and nl<1: p.y-=.026*(1-nl)*(1.2-(p.z-1.665)*10)
        for s in(-1,1):
            d=V(((p.x-s*.04)/.026,(p.z-1.695)/.016)).length
            if p.y<-.05 and d<1: p.y+=.011*(1-d*d)
        bz=abs(p.z-1.722)
        if p.y<-.06 and bz<.014: p.y-=.006*(1-bz/.014)
    h.data.update()
    def ch(p,n):
        c=mix(sk,'#d69a74',.25+nz(p,14)*.25); 
        if p.y<-.07 and V((p.x/.034,(p.z-1.613)/.007)).length<1: c=mix(c,'#6b2f2a',.8)
        if abs(p.x)>.03 and abs(p.x)<.07 and p.y<-.05 and 1.645<p.z<1.67: c=mix(c,'#c4583e',.3)
        if guide and vor(p,26)<.07: c=mix(c,'#6b4530',.35)
        return c
    paint(h,ch); smooth_(h)
    E=[]
    for s in(-1,1):
        w=ball('e',.0145,(s*.04,-.0975,1.695),(1,.6,.78),sub=2); paint(w,lambda p,n:'#efe8dc'); E.append(w); i=ball('i',.0085,(s*.0395,-.1045,1.695),(1,.5,1),sub=2); paint(i,lambda p,n:'#1a1512'); E.append(i)
        q=tube('eb',[(s*.018,-.113,1.722),(s*.042,-.112,1.73),(s*.066,-.096,1.722)],[.005,.006,.002],None,5); paint(q,lambda p,n:'#4a2415' if not guide else '#d9d4c8'); E.append(q); er=ball('er',.022,(s*.1,.012,1.685),(.4,.8,1.25),sub=2); paint(er,lambda p,n:sk); E.append(er)
    hc=(lambda p,n,u:mix('#4a1f12','#c8662e',u)) if not guide else (lambda p,n,u:mix('#8a8780','#f2efe6',u))
    scalp=ball('sc',.124,(0,.008,1.695),(.88,1,1.08),sub=3); paint(scalp,lambda p,n:'#4a1f12' if not guide else '#a5a298')
    for v in list(scalp.data.vertices):
        if v.co.y<-.055 and v.co.z<1.765 or v.co.z<1.62: v.co=V((0,.02,1.69))+(v.co-V((0,.02,1.69)))*.72
    hr=blades('hair',scalp,520,.13 if not guide else .1,.012,lambda p,n:(p.x*2.5,1,-.6),hc,lambda p,n:p.z>1.755 or(p.y>-.03 and p.z>1.62),.25,3,.25,.3,seed=5)
    hr2=join('tuft_hair',[hr]); setmat(hr2,TUF)
    G=[]
    bn=ball('bn',.062,(0,.075,1.835),(1,1,.95)); rough(bn,.012,18,2); paint(bn,lambda p,n:mix('#5a2616','#c8662e',nz(p,22))); G.append(bn); hb=tube('hb',[(math.cos(a)*.112,.004+math.sin(a)*.127,1.752) for a in(2*math.pi*i/24 for i in range(25))],[.014]*25,None,7); paint(hb,lambda p,n:'#2f8f8c'); G.append(hb)
    if not guide:
        coat=cloth('ct',[(.168,.128,1.45,.0),(.185,.14,1.3,0),(.156,.122,1.1,0),(.17,.138,1.0,0),(.19,.16,.9,.0),(.205,.175,.8,.01)],32,.06,6,.1,seed=2); paint(coat,lambda p,n:mix(mix('#e6d6b0','#fff6e0',nz(p,7)),'#e0633f',1 if p.z<.825 or abs(p.x-p.z*.22+.27)<.02 and p.y<0 else 0)); G.append(coat)
        sc=[cloth('sf',[(.085,.09,1.53,0),(.12,.115,1.5,-.005),(.115,.11,1.45,-.01),(.085,.085,1.44,0)],24,.08,5,seed=3)]; 
        sc.append(cloth('hd',[(.07,.05,1.5,.085),(.11,.07,1.49,.1),(.125,.085,1.42,.11),(.07,.05,1.34,.115)],20,.1,4,seed=4)); sf=join('sf',sc); paint(sf,lambda p,n:mix('#c8452f','#f0824a',nz(p,9))); G.append(sf)
        tl=[]
        for s in(-1,1): tl.append(tube('st',[(s*.05,.1,1.47),(s*.08,.17,1.38),(s*.09,.19,1.28),(s*.1,.2,1.2)],[.03,.04,.04,.02],None,8,flat=.2))
        tl=join('tl',tl); paint(tl,lambda p,n:mix('#c8452f','#ffc27a',max(0,.98-p.z)*3)); G.append(tl)
    else:
        rb=cloth('ct',[(.2,.15,1.46,.0),(.215,.17,1.3,0),(.2,.16,1.1,0),(.22,.19,.9,0),(.27,.25,.5,.01),(.3,.28,.16,.02)],36,.07,9,0,seed=2); paint(rb,lambda p,n:mix(mix('#4a5a3a','#75855a',nz(p,6)),'#d8b45e',1 if p.z<.22 or abs(p.z-.62)<.02 else 0)); G.append(rb)
        sh=cloth('sw',[(.07,.07,1.55,0),(.15,.13,1.49,0),(.25,.19,1.38,0),(.3,.23,1.22,.0),(.32,.25,1.1,0)],32,.06,7,.12,front=1,seed=5); paint(sh,lambda p,n:mix(mix('#7a2f3a','#a5525a',nz(p,7)),'#ead6a4',1 if abs((p.z*22)%2-1)<.14 else 0)); G.append(sh)
        bn=ball('bn',.06,(0,.09,1.8),(1,1,.9)); paint(bn,lambda p,n:mix('#a5a298','#f2efe6',nz(p,20))); G.append(bn)
        pin=tube('pin',[(-.12,.09,1.83),(.12,.09,1.79)],[.006,.006],None,6); paint(pin,lambda p,n:'#c8903a'); G.append(pin)
    bl=tube('belt',[(math.cos(a)*.172*k,math.sin(a)*.137*k,1.01) for a in(2*math.pi*i/24 for i in range(25))],[.026]*25,None,8); paint(bl,lambda p,n:mix('#33221a','#6b4a30',nz(p,12))); G.append(bl)
    for x,y,w in((.17,.03,.05),(-.165,.05,.06),(-.05,.15,.075)):
        q=box('pch',(w,.05,.075),(x*k,y,.96),None,.012); paint(q,lambda p,n:mix('#5a3a22','#8f6238',nz(p,14))); G.append(smooth_(q,50))
    for s in(-1,1):
        L=LG(s); bt=[tube('bt',[(L[2][0],.025,.2),(L[2][0],.02,.12),(L[2][0],.02,.08),(L[2][0],.0,.045)],[.05,.052,.055,.052]),tube('ft',[(L[2][0],.055,.045),(L[2][0],-.04,.045),(L[2][0]+s*.01,-.13,.032)],[.045,.052,.034],flat=.8)]
        q=fuse('boot',bt,.015,2,.5); paint(q,lambda p,n:mix(mix('#3a271b','#6b4a30',nz(p,10)),'#c9a86a',1 if abs((p.z*14)%1-.5)<.09 and p.z>.12 else 0)); G.append(q)
    g=join('gear',G+E); setmat(g,CL); smooth_(g,60); setmat(b,CL); setmat(h,CL); sp=join('scalp',[scalp]); setmat(sp,CL)
    arm=armature(BONES)
    ao([b,h,g],.55,.25,16); skin(b,arm,SEG,6)
    seg2=SEG+[('hips',(0,0,.95),(0,0,.7),.3)]; skin(g,arm,seg2,5)
    for v in g.data.vertices: # head details must be rigid
        if v.co.z>1.6:
            for q in g.vertex_groups:
                q.remove([v.index])
            g.vertex_groups['head'].add([v.index],1,'REPLACE')
    for o in(h,hr2,sp): rigid(o,arm,'head')
    return arm
TH={ # craftable sets: base colour, high colour, accent
 'hide':('#5a3d28','#a8794e','#efe0c0'),'shell':('#7a2a24','#e8794a','#ffe6c0'),'metal':('#3f5a66','#b4d4d2','#f0b850')}
def sets(arm):
    for t,(c1,c2,c3) in TH.items():
        pc=lambda p,n:mix(mix(c1,c2,nz(p,9)),c3,max(0,.09-vor(p,11))*8)
        ac=lambda p,n:mix(c3,'#fff0d0',nz(p,12)*.5)
        # ---- helm
        H=[];X=[]
        dome=ball('hm',.135,(0,.005,1.715),(.93,1.03,1.02),sub=3)
        bm=bmesh.new(); bm.from_mesh(dome.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.735 and v.co.y<-.03 or v.co.z<1.655],context='VERTS'); bm.to_mesh(dome.data); bm.free(); mod(dome,'SOLIDIFY',thickness=.014); H.append(dome)
        if t=='hide':
            for s in(-1,1): X+=[tube('e',[(s*.075,.0,1.82),(s*.11,.01,1.9),(s*.125,.02,1.95)],[.035,.03,.004],None,8,flat=.5)]
        if t=='none':
            for s in(-1,1): X+=branch((s*.08,-.03,1.82),(s*1,-.1,.9),.13,.018,2,random.Random(3),[],2,.4,.3,.7,6)
        if t=='shell':
            for i in range(9): a=(i-4)*.2; X.append(tube('c',[(math.sin(a)*.1,.02,1.8),(math.sin(a)*.2,.12,1.86+math.cos(a)*.09),(math.sin(a)*.25,.17,1.88+math.cos(a)*.13)],[.016,.012,.001],None,6))
        if t=='none':
            for i in range(3): H.append(tube('r',[(math.cos(a)*.13,.005+math.sin(a)*.14,1.745+i*.035) for a in(.0+math.pi*k/12 for k in range(13))],[.02]*13,None,6))
            X.append(tube('ch',[(0,.04,1.83),(0,.055,1.9),(0,.06,1.93)],[.035,.028,.038],None,10))
        if t=='metal':
            for k in range(5): a=(k-2)*.42; d=lathe('d',[(0,-.006),(.03,-.004),(.04,.003),(.02,.008),(0,.01)],None,14); c=V((math.sin(a)*.17,.03,1.74+math.cos(a)*.17)); d.data.transform(Matrix.Translation(c)@V((math.sin(a)*.2,-1,.2)).to_track_quat('Z','Y').to_matrix().to_4x4()); X.append(d)
            X.append(tube('bk',[(0,-.12,1.79),(0,-.18,1.775),(0,-.215,1.74)],[.035,.022,.002],None,8))
        X=X or [ball('q',.02,(0,-.13,1.8))]; a_=join('h',H); paint(a_,pc); b_=join('x',X); paint(b_,ac); h=join('gear_'+t+'_head',[a_,b_]); setmat(h,HD); smooth_(h,55); rigid(h,arm,'head')
        # ---- mantle: pauldrons, breastplate, bracers, greaves
        parts=[]
        def add(o,bone,fn=pc): paint(o,fn); setmat(o,HD); smooth_(o,55); g=o.vertex_groups.new(name=bone); g.add([v.index for v in o.data.vertices],1,'REPLACE'); parts.append(o)
        br=ball('bp',.21,(0,-.004,1.3),(1.0,.84,.86),sub=3)
        bm=bmesh.new(); bm.from_mesh(br.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z>1.425 or v.co.z<1.16],context='VERTS'); bm.to_mesh(br.data); bm.free(); mod(br,'SOLIDIFY',thickness=.016); add(br,'chest')
        for s,n in((1,'L'),(-1,'R')):
            for i in range(3):
                q=ball('pd',.1-.012*i,(s*(.215+.028*i),.01,1.44-.055*i),(1.0,1.05,.62),sub=2); bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[v for v in bm.verts if v.co.z<1.415-.055*i],context='VERTS'); bm.to_mesh(q.data); bm.free(); mod(q,'SOLIDIFY',thickness=.012); add(q,'arm'+n)
            A_=AR(s); add(tube('bc',[V(A_[1]).lerp(V(A_[2]),u) for u in(.25,.6,.95)],[.06,.052,.047],None,12),'fore'+n)
            L_=LG(s); add(tube('gv',[V(L_[1]).lerp(V(L_[2]),u) for u in(.02,.35,.85)],[.088,.078,.066],None,12),'shin'+n); kn=ball('kn',.06,(L_[1][0],-.055,.5),(1,.7,1.1),sub=2); add(kn,'leg'+n,ac)
            if t=='none': add(join('m',branch((s*.24,.02,1.47),(s*.8,.3,.9),.12,.016,1,random.Random(8),[],2,.4,.2,.7,6)),'arm'+n,ac)
            if t=='shell':
                for i in range(5): add(tube('c',[(s*(.2+.02*i),.03+i*.012,1.46),(s*(.27+.035*i),.07+i*.02,1.57-.03*i)],[.017,.001],None,6),'arm'+n,ac)
            if t=='none': add(tube('v',[(s*.23,.05,1.45),(s*.26,.08,1.55),(s*.265,.085,1.58)],[.03,.024,.034],None,10),'arm'+n,ac)
            if t=='metal':
                for i in range(5): add(tube('f',[(s*(.22+.01*i),.05,1.43-.03*i),(s*(.33+.01*i),.13,1.38-.05*i),(s*(.4),.24,1.25-.06*i)],[.008,.022,.001],None,6,flat=.25),'arm'+n,ac)
        if t=='hide':
            fc=cloth('fc',[(.1,.1,1.5,0),(.2,.16,1.47,0),(.27,.2,1.38,0),(.26,.2,1.33,0)],28,.08,8,.1,seed=6); add(fc,'chest',lambda p,n:mix('#c8ab84','#fff3dc',nz(p,26)))
        o=join('gear_'+t+'_body',parts); bind(o,arm)
def tools():
    "each tool grips at origin, pointing +Z (three: +Y), edge facing -Y"
    TT={'stone':('#5f6266','#b3b0a6'),'metal':('#4a7078','#d8f0ea')}
    wd=lambda p,n:mix('#4a2f1c','#a0744a',nz((p.x*6,p.y*6,p.z*1.2),2)); ln=lambda p,n:mix('#a8895a','#e8d4a0',.5+.5*math.sin(p.z*190+p.x*60))
    def fin(name,X): o=join(name,X); setmat(o,HD); smooth_(o,42)
    for t,(c1,c2) in TT.items():
        hd=lambda p,n:mix(mix(c1,c2,nz(p,9)),'#ffffff',max(0,.05-vor(p,14))*(9 if t=='stone' else 3)); r=random.Random(5)
        def shaft(L,r0=.02,lo=-.18): q=tube('h',[(0,.008,lo),(0,0,.1),(0,-.006,L*.6),(0,0,L)],[r0*1.15,r0,r0,r0*1.1],None,9); paint(q,wd); return q
        def lash(z,rr=.034,h=.045): q=tube('ls',[(0,0,z-h),(0,0,z),(0,0,z+h)],[rr*.8,rr,rr*.8],None,10); paint(q,ln); return q
        # hatchet
        vs=[(x*.022,y,.5+z) for x in(-1,1) for y,z in((.07,-.035),(.07,.035),(-.08,.045),(-.08,-.045))]+[(0,-.21,.5+z) for z in(.12,.04,-.05,-.115)]
        fs=[(0,1,2,3),(4,7,6,5),(0,4,5,1),(1,5,6,2),(3,7,4,0),(2,6,8,9),(3,2,9,10),(3,10,11),(7,11,10),(7,10,9,6),(3,11,7),(6,9,8),(2,8,6)]
        b=mesh('b',vs,fs); 
        if t=='stone': mod(b,'SUBSURF',levels=1); rough(b,.012,14,3)
        paint(b,hd); fin('tl_hatchet_'+t,[shaft(.58),b,lash(.45),lash(.55)])
        # pick
        b=tube('p',[(0,.3,.5),(0,.16,.6),(0,0,.635),(0,-.16,.6),(0,-.32,.48)],[.004,.034,.044,.034,.004],None,6 if t=='stone' else 8); paint(b,hd); fin('tl_pick_'+t,[shaft(.68),b,lash(.6)])
        # spear
        b=tube('s',[(0,0,1.18),(0,0,1.28),(0,0,1.56)],[.02,.062,.002],None,8 if t=='metal' else 6,flat=.28); paint(b,hd); fin('tl_spear_'+t,[shaft(1.22,.017,-.75),b,lash(1.17,.028)]+([tube('fz',[(0,.02,1.08),(0,.1,.98),(0,.12,.82)],[.02,.03,.002],None,7,flat=.4)] if t=='metal' else []))
        X=[]
        for s in(-1,1): q=tube('l',[(0,.0,s*.02),(0,-.05,s*.2),(0,-.03,s*.45),(0,.1,s*.66),(0,.08,s*.74)],[.024,.026,.02,.013,.006],None,8,flat=.75); paint(q,wd); X.append(q); q=lash(s*.42,.024,.03); X.append(q)
        if t=='metal':
            for s in(-1,1): q=tube('m',[(0,-.075,s*.12),(0,-.075,s*.3),(0,-.04,s*.5)],[.006,.016,.003],None,6); paint(q,hd); X.append(q)
        fin('tl_bow_'+t,X+[lash(0,.031,.06)])
    q=[tube('sh',[(0,0,-.42),(0,0,.36)],[.007,.006],None,5),tube('tp',[(0,0,.34),(0,0,.4),(0,0,.5)],[.005,.02,.001],None,5),box('fl',(.002,.05,.12),(0,.022,-.36)),box('fl',(.05,.002,.12),(.022,0,-.36))]
    for n,c in(('arrow','#c8c4b8'),('drowse','#a85ad8')): 
        k=[]
        for o in q: d=o.copy(); d.data=o.data.copy(); bpy.context.scene.collection.objects.link(d); k.append(d)
        o=join('tl_'+n,k); paint(o,lambda p,nn,c=c:mix('#7a5a3a',c,1 if p.z>.32 else 0) if p.z>-.28 else ('#f4ead0' if c!='#a85ad8' else '#c98af0')); setmat(o,HD)
    for o in q: bpy.data.objects.remove(o)
    h=tube('h',[(0,0,-.2),(0,0,.42)],[.018,.026],None,8); paint(h,wd); k=tube('w',[(0,0,.36),(0,0,.45),(0,0,.52)],[.03,.05,.03],None,9); paint(k,lambda p,n:mix('#3a2a20','#c9a06a',nz(p,30))); fin('tl_torch',[h,k])
    h=tube('h',[(0,0,-.16),(0,0,.42)],[.018,.017],None,8); paint(h,wd); k=box('m',(.11,.22,.12),(0,0,.44),None,.02); paint(k,wd); l=tube('b',[(0,-.07,.44),(0,-.085,.44)],[.075,.075],None,4); paint(l,lambda p,n:'#c8a25a'); fin('tl_hammer',[h,k])
def mats():
    global CL,HD,TUF
    CL=mat('cloth',vcol=True,rough=.9); HD=mat('hard',vcol=True,rough=.42,metal=.15); TUF=mat('tuft',vcol=True,rough=.7,double=True)
W_=os.environ.get('ONLY','')
if W_!='tools':
    reset(3); mats(); arm=person(False)
    for i,a in enumerate((25,155)): preview(f'{PRE}castaway_{i}.png',3.0,.5,(0,0,.95),a,640)
    sets(arm); ms_=[o for o in bpy.data.objects if o.name.startswith('gear_')]; ao(ms_,.4,.1,10)
    for i,t in enumerate(TH):
        for o in ms_: o.hide_render=t not in o.name
        preview(f'{PRE}set_{t}.png',2.6,.4,(0,0,1.0),28,640)
    for o in ms_: o.hide_render=False
    export_rig(OUT+'castaway.glb')
if W_!='body':
    reset(3); mats(); tools(); ws=[o for o in bpy.data.objects if o.type=='MESH']
    for i,o in enumerate(ws): o.location=((i%6)*.7-1.8,0,(i//6)*2.2-1.6)
    preview(f'{PRE}tools_0.png',7,.6,(0,0,.3),62,900)
    for o in ws: o.location=(0,0,0)
    export(OUT+'tools.glb',anim=False)
