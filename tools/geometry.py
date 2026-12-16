"""Parametric solid modeller and WhiteCapital mesh writer. Python 3.10+, stdlib."""
import json, struct, zlib, sys
from array import array
from contextlib import contextmanager
from itertools import product
from math import cos, sin, tau, radians, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AXES = {'x':(1,0,0),'y':(0,1,0),'z':(0,0,1)}
ZERO = (0,0,0)

def add(a,b): return (a[0]+b[0], a[1]+b[1], a[2]+b[2])
def sub(a,b): return (a[0]-b[0], a[1]-b[1], a[2]-b[2])
def mul(a,k): return (a[0]*k, a[1]*k, a[2]*k)
def dot(a,b): return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]
def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])
def unit(a): return mul(a,1/sqrt(dot(a,a)))
def frame(axis):
    y=unit(AXES[axis] if isinstance(axis,str) else axis)
    x=unit(cross(y,(0,0,1) if abs(y[2])<.94 else (1,0,0)))
    return x,y,cross(x,y)
def rotate(v,rot):
    if rot == ZERO:return v
    x,y,z=v
    for r in rot:
        a=radians(r)
        x,y,z=y*cos(a)-z*sin(a),y*sin(a)+z*cos(a),x
    return x,y,z

class Group:
    def __init__(self, motion):
        self.motion=motion
        self.pos=array('f')
        self.norm=array('f')
        self.colors=array('f')
        self.ix=array('i')
        self.keys={}

    def vertex(self,p,n,t):
        key=(p,n,t)
        if key not in self.keys:
            self.keys[key]=len(self.keys)
            self.pos.extend(p)
            self.norm.extend(n)
            self.colors.extend([t/255]*3+[1.0])
        return self.keys[key]

    def face(self,pts,ns,t):
        if isinstance(ns[0],(int,float)): ns=[ns]*len(pts)
        ids=[self.vertex(p,n,t) for p,n in zip(pts,ns)]
        for i in range(1,len(pts)-1):
            n=cross(sub(pts[i],pts[0]),sub(pts[i+1],pts[0]))
            if dot(n,n)<1e-19:continue
            indexes=[ids[0],ids[i],ids[i+1]]
            if dot(n,ns[i])>0:indexes.reverse() # Godot clockwise front
            self.ix.extend(indexes)

    def write(self,f):
        meta=dict(self.motion,vertices=len(self.keys),indices=len(self.ix))
        h=json.dumps(meta,separators=(',',':')).encode()
        f.write(struct.pack('<I',len(h))+h)
        for data in (self.pos,self.norm,self.colors,self.ix):
            if sys.byteorder!='little':data.byteswap()
            src=data.tobytes()
            block=zlib.compress(src,5)
            f.write(struct.pack('<II',len(block),len(src))+block)

class Model:
    def __init__(self):
        self.g=Group({'mode':'fixed'})
        self.groups=[self.g]
        self.solids=0

    @contextmanager
    def motion(self,**kwargs):
        assert self.g is self.groups[0]
        self.g=Group(kwargs)
        self.groups.append(self.g)
        try:yield
        finally:self.g=self.groups[0]

    def spin(self,pivot,axis='y',speed=40):
        return self.motion(mode='spin',pivot=pivot,axis=frame(axis)[1],speed=speed)
    def hinge(self,pivot,axis='z',angle=8,period=4.0):
        return self.motion(mode='hinge',pivot=pivot,axis=frame(axis)[1],angle=angle,period=period)
    def slide(self,offset,period=2.0):
        return self.motion(mode='slide',offset=offset,period=period)

    def box(self,pos,size,tone=225,bevel=.025,rot=ZERO):
        self._box(pos,size,tone,bevel,tuple(rotate(v,rot) for v in AXES.values()))

    def _box(self,pos,size,tone,b,axes):
        self.solids+=1
        h=mul(tuple(map(abs,size)),.5)
        b=min(b,min(h)*.4)
        if b<.008:b=0
        def corner(sign,side):
            v=pos
            for k in range(3):
                v=add(v,mul(axes[k],sign[k]*(h[k]-(0 if k==side else b))))
            return v
        for i in range(3):
            j,k=(i+1)%3,(i+2)%3
            for d in (-1,1):
                pts=[]
                for a,c in [(-1,-1),(1,-1),(1,1),(-1,1)]:
                    s=[0]*3
                    s[i],s[j],s[k]=d,a,c
                    pts.append(corner(s,i))
                self.g.face(pts,mul(axes[i],d),tone)
            if not b:continue
            for a,c in product([-1,1],repeat=2):
                s=[1]*3
                s[j],s[k]=a,c
                pts=[corner(s,j),corner(s,k)]
                s[i]=-1
                pts.extend([corner(s,k),corner(s,j)])
                self.g.face(pts,unit(add(mul(axes[j],a),mul(axes[k],c))),min(255,tone*1.08+4))
        if b:
            for s in product([-1,1],repeat=3):
                n=tuple(sum(s[j]*axes[j][i] for j in range(3)) for i in range(3))
                self.g.face([corner(s,i) for i in range(3)],unit(n),tone)

    def beam(self,a,b,width,tone=65,depth=None):
        v=sub(b,a)
        if dot(v,v)<1e-14:return
        self._box(mul(add(a,b),.5),(width,sqrt(dot(v,v)),depth or width),tone,0,frame(v))

    def cyl(self,pos,radius,height,tone=225,axis='y',n=24,top=None):
        self.solids+=1
        x,y,z=frame(axis)
        if top is None:top=radius
        bottom_center=sub(pos,mul(y,height/2))
        top_center=add(pos,mul(y,height/2))
        ns=[add(mul(x,cos(tau*i/n)),mul(z,sin(tau*i/n))) for i in range(n)]
        lo=[add(bottom_center,mul(v,radius)) for v in ns]
        hi=[add(top_center,mul(v,top)) for v in ns]
        ns=[unit(add(mul(v,height),mul(y,radius-top))) for v in ns]
        if radius:self.g.face(lo,mul(y,-1),tone)
        if top:self.g.face(hi,y,tone)
        for i in range(n):
            self.g.face([lo[i-1],hi[i-1],hi[i],lo[i]],[ns[i-1],ns[i-1],ns[i],ns[i]],tone)

    def rod(self,a,b,r,tone=90,n=10):
        v=sub(b,a)
        if dot(v,v)>1e-14:self.cyl(mul(add(a,b),.5),r,sqrt(dot(v,v)),tone,v,n)

    def pipe(self,points,r,tone=210,n=12):
        for a,b in zip(points,points[1:]):self.rod(a,b,r,tone,n)
        for p in points[1:-1]:self.ball(p,r,tone,n)

    def _surface(self,fn,tone,n,m,closed):
        self.solids+=1
        rows=[[fn(tau*i/n,j/m) for i in range(n)] for j in range(m+(not closed))]
        for j in range(0 if closed else 1,len(rows)):
            for i in range(n):
                f=[rows[j-1][i-1],rows[j-1][i],rows[j][i],rows[j][i-1]]
                self.g.face([p for p,v in f],[v for p,v in f],tone)

    def ring(self,pos,radius,r,tone=185,axis='y',n=32):
        x,y,z=frame(axis)
        def sample(a,b):
            ray=add(mul(x,cos(a)),mul(z,sin(a)))
            normal=add(mul(ray,cos(tau*b)),mul(y,sin(tau*b)))
            return add(add(pos,mul(ray,radius)),mul(normal,r)),normal
        self._surface(sample,tone,n,8,True)

    def ball(self,pos,radius,tone=230,n=12):
        size=(radius,)*3 if isinstance(radius,(int,float)) else radius
        def sample(a,b):
            lat=(b-.5)*tau/2
            v=(cos(a)*cos(lat),sin(lat),sin(a)*cos(lat))
            return add(pos,tuple(t*s for t,s in zip(v,size))),unit(tuple(t/s for t,s in zip(v,size)))
        self._surface(sample,tone,n,max(4,n//2),False)

    def write(self,name):
        with (ROOT/'art'/(name+'.bin')).open('wb') as f:
            f.write(b'WCM1'+struct.pack('<I',len(self.groups)))
            for g in self.groups:g.write(f)
        print(f'{name:12}  {self.solids:4} parts {sum(len(g.ix)//3 for g in self.groups):6} triangles {len(self.groups)-1:2} actuators',flush=True)

def plinth(m):
    m.box((0,.070,0),(3.90,.13,3.90),38,.04)
    m.box((0,.175,0),(3.8,.13,3.8),178,.05)
    for i in (-1,1):
        for j in (-1,1):
            m.cyl((1.764*i,.246,1.764*j),.071,.024,57,n=8)
            m.cyl((1.764*i,.266,1.764*j),.038,.02,233,n=6)
        for j in range(-5,6):
            m.box((j*.12,.242,1.804*i),(.068,.009,.13),50,0,(0,28,0))
            m.box((1.804*i,.242,j*.12),(.13,.009,.068),50,0,(0,28,0))

if __name__=='__main__':
    import works,advanced,land,quarry,atelier,fluid,precision,json
    models='mine smelter press mill generator pump washer depot refinery chemical kiln wire assembler circuit lab motor turbine shipyard recycler battery'.split()
    new_lines={
        quarry: 'jawcrusher vibrascreen conebreaker ballmill classifier magnet flotation thickener filterpress pelletizer sinterbelt cokeoven arcsteel ladle caster forgehamm extruder railbend galvanizer cutbench shotblast'.split(),
        atelier: 'lathe planer drillpress broach hobber grinder boringmill slotter threader springcoil turret shear wheelform stampline welder robohand balancer cmm cranebay bogie locomotive'.split(),
        fluid: 'clarifier aerator membraneplant crystallizer centrifuge dryer mixer pulverizer glassmelt floatbath fiberdraw kneader calendar vulcanizer injection blowmold loom braider papermill printer packer'.split(),
        precision: 'dynbench transformer porcelain capacitor spotweld puller wiresaw lapping stepper bonder pickplace reflow pcbtest lensgrind vacuumcoater spectro interferometer heliostat tracker planetarium airship'.split(),
    }
    by_id={key:module for module,line in new_lines.items() for key in line}
    assert len(by_id)==84
    models+=list(by_id)
    stats={}
    for name in sys.argv[1:] or models+land.NAMES:
        m=Model()
        if name in models:plinth(m)
        if name in land.NAMES:land.create(m,name)
        elif name in by_id:getattr(by_id[name],name)(m)
        elif hasattr(works,name):getattr(works,name)(m)
        else:getattr(advanced,name)(m)
        m.write(name)

        stats[name]=[m.solids,sum(len(g.ix)//3 for g in m.groups),len(m.groups)-1]
    if len(sys.argv)==1:
        (ROOT/'art'/'specs.json').write_text(json.dumps(stats,indent=1)+'\n')
