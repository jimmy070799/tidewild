"""Rigging + surface detail helpers on top of bl_kit. Every bone rests world-aligned, so game code can pose with plain XYZ angles."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from bl_kit import *
from bl_kit import _lin
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT=ROOT+'/assets/models/'; PRE=os.environ.get('PRE',ROOT+'/shots/')
os.makedirs(PRE,exist_ok=True)
V=Vector
def fx(o,f): return (o[0]*f,o[1],o[2])
def armature(bones):
    "bones={name:(parent,(x,y,z))}"
    a=bpy.data.armatures.new('rig'); o=bpy.data.objects.new('rig',a); bpy.context.scene.collection.objects.link(o); active(o); bpy.ops.object.mode_set(mode='EDIT')
    for n,(p,h) in bones.items():
        b=a.edit_bones.new(n); b.head=h; b.tail=V(h)+V((0,0,.25)); b.roll=0
        if p: b.parent=a.edit_bones[p]
    bpy.ops.object.mode_set(mode='OBJECT'); return o
def skin(o,arm,segs,power=5):
    "segs=[(bone,a,b,radius)] ; smooth distance weights, 4 influences"
    S=[(n,V(a),V(b),r) for n,a,b,r in segs]; G={n:(o.vertex_groups.get(n) or o.vertex_groups.new(name=n)) for n in {s[0] for s in S}}
    for v in o.data.vertices:
        w={}
        for n,a,b,r in S:
            d=b-a; t=max(0,min(1,(v.co-a).dot(d)/max(d.length_squared,1e-9))); q=(v.co-(a+d*t)).length/r
            w[n]=max(w.get(n,0),1/(.12+q)**power)
        top=sorted(w.items(),key=lambda x:-x[1])[:4]; s=sum(x[1] for x in top)
        for n,x in top:
            if x/s>.02: G[n].add([v.index],x/s,'REPLACE')
    bind(o,arm); return o
def rigid(o,arm,bone):
    g=o.vertex_groups.new(name=bone); g.add([v.index for v in o.data.vertices],1,'REPLACE'); bind(o,arm); return o
def bind(o,arm):
    o.parent=arm; m=o.modifiers.new('arm','ARMATURE'); m.object=arm
def setmat(o,m): o.data.materials.clear(); o.data.materials.append(m); [setattr(p,'material_index',0) for p in o.data.polygons]; return o
def nz(p,s=1.,k=0): return noise.fractal(V(p)*s+V((k*5.3,k*9.1,k*2.7)),1.,2.,4)*.5+.5
def vor(p,s=1.):
    d,_=noise.voronoi(V(p)*s); return d[1]-d[0]
def blades(name,src,n,length,width,flow,col,filt=None,lift=.35,seg=2,curl=.3,jitter=.35,m=None,seed=3):
    "Scatter tapered blades over a surface: fur, moss, feathers, scales. flow(co,n)->dir, col(co,n,t)->rgb"
    r=random.Random(seed); me=src.data; me.calc_loop_triangles(); T=[]; A=[]; s=0
    for t in me.loop_triangles:
        c=sum((me.vertices[i].co for i in t.vertices),V())/3; 
        if filt and not filt(c,t.normal): continue
        s+=t.area; T.append(t); A.append(s)
    import bisect; vs=[];fs=[];ns=[];cs=[]
    for _ in range(n):
        t=T[min(len(T)-1,bisect.bisect(A,r.random()*s))]; a,b=r.random(),r.random()
        if a+b>1: a,b=1-a,1-b
        p=[me.vertices[i] for i in t.vertices]; co=p[0].co+(p[1].co-p[0].co)*a+(p[2].co-p[0].co)*b; nn=(p[0].normal*(1-a-b)+p[1].normal*a+p[2].normal*b).normalized()
        f=V(flow(co,nn)); f=(f-nn*f.dot(nn)); f=f.normalized() if f.length>1e-4 else nn.orthogonal().normalized(); side=nn.cross(f); f=(f+side*r.uniform(-jitter,jitter)).normalized(); side=nn.cross(f)
        L=(length(co) if callable(length) else length)*r.uniform(.65,1.25); W=(width(co) if callable(width) else width)*r.uniform(.7,1.2); base=len(vs); k0=r.uniform(-.06,.06)
        for k in range(seg+1):
            u=k/seg; c=co-nn*.02+f*L*u+nn*(L*lift*u-L*curl*u*u); w=W*(1-u)**.6*(1 if k<seg else 0)
            cc=col(co,nn,u); cc=_lin(cc) if isinstance(cc,str) else cc; cc=[max(0,x*(1+k0*3)) for x in cc]
            if k<seg: vs+=[c-side*w,c+side*w]; ns+=[(nn*.8+f*.1-side*.35).normalized(),(nn*.8+f*.1+side*.35).normalized()]; cs+=[cc,cc]
            else: vs.append(c); ns.append(nn); cs.append(cc)
        for k in range(seg-1): i=base+2*k; fs.append((i,i+1,i+3,i+2))
        i=base+2*(seg-1); fs.append((i,i+1,i+2))
    o=mesh(name,vs,fs,m); c=o.data.color_attributes.new('Col','FLOAT_COLOR','POINT')
    for i,x in enumerate(cs): c.data[i].color=(*x[:3],1)
    for p in o.data.polygons: p.use_smooth=True
    o.data.normals_split_custom_set_from_vertices(ns); return o
def branch(p,d,L,r,depth,rnd,out,split=2,wob=.35,up=.15,shrink=.68,seg=7):
    "root/antler/bramble growth: list of tubes"
    p=V(p); d=V(d).normalized(); pts=[p]; n=4
    for i in range(n):
        d=(d+V((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)))*wob*.5+V((0,0,up))*.5).normalized(); pts.append(pts[-1]+d*L/n)
    e=.14*r if depth==0 else r*shrink
    out.append(tube('b',pts,[r+(e-r)*i/n for i in range(n+1)],None,seg))
    if depth>0:
        for k in range(split):
            i=rnd.choice([2,3,4]); q=V((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-.3,1))).normalized(); nd=(d+q*.95).normalized(); branch(pts[i],nd,L*shrink,(r+(e-r)*i/n)*.8,depth-1,rnd,out,split,wob,up,shrink,max(5,seg-1))
        branch(pts[-1],d,L*shrink,e,depth-1,rnd,out,max(1,split-1),wob,up,shrink,max(5,seg-1))
    return out
def stone(name,size,loc,rot=(0,0,0),seed=0,m=None,am=.12):
    o=box(name,size,(0,0,0),m,min(size)*.18); mod(o,'SUBSURF',levels=1); rough(o,am*min(size)*2,1.6/max(min(size),.2)*.5,seed)
    from mathutils import Euler
    M=Matrix.Translation(loc)@Euler(rot).to_matrix().to_4x4(); o.data.transform(M); o.data.update(); return smooth_(o,40)
def flatten(o,m=None):
    if m: setmat(o,m)
    return o
def finish(name,arm,shade=None,prev=(8,3,(0,0,2)),views=(35,150)):
    ms=[o for o in bpy.data.objects if o.type=='MESH']
    if shade: ao([o for o in ms if not o.name.startswith(('glow','glass','tuft'))],shade[0],shade[1],16)
    for i,a in enumerate(views): preview(f'{PRE}{name}_{i}.png',prev[0],prev[1],prev[2],a,640)
    export(OUT+name+'.glb',anim=False) if arm is None else export_rig(OUT+name+'.glb')
def export_rig(path):
    for o in list(bpy.data.objects):
        if o.type in('CAMERA','LIGHT'): bpy.data.objects.remove(o)
    bpy.ops.export_scene.gltf(filepath=path,export_format='GLB',export_yup=True,export_apply=False,export_animations=False,export_skins=True,export_vertex_color='ACTIVE',export_all_vertex_colors=False,export_extras=True,export_all_influences=False)
    print('EXPORTED',os.path.basename(path),tris(),'tris',os.path.getsize(path)//1024,'KB')
