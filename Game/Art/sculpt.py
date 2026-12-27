"""Small offline surface and rig authoring tools. No runtime dependencies.

Right handed, Y up, +Z towards the viewer. Meshes share one material.
Each vertex follows one joint, with inverse bind position at that joint's pivot.
"""
from math import sin, cos, sqrt, pi, radians, copysign
import struct

TAU=2*pi
ZERO=(0,0,0)
ONE=(1,1,1)


def add(a,b):return tuple(x+y for x,y in zip(a,b))
def sub(a,b):return tuple(x-y for x,y in zip(a,b))
def mul(a,k):return tuple(x*k for x in a)
def dot(a,b):return sum(x*y for x,y in zip(a,b))
def unit(v):return mul(v,1/max(1e-10,sqrt(dot(v,v))))
def cross(a,b):return a[1]*b[2]-b[1]*a[2],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]
def mix(a,b,t):return tuple(x+(y-x)*t for x,y in zip(a,b))
def clamp(v,hi=1):return max(0,min(v,hi))
def power(x,p):return copysign(abs(x)**p,x)


def rgb(c):
    if isinstance(c,str):return tuple(bytes.fromhex(c))
    return c


def tint(c,k):return tuple(clamp(round(x*k),255) for x in rgb(c))
def blend(a,b,k):return mix(rgb(a),rgb(b),k)


def cat(points,t):
    n=len(points)-1
    i=min(n-1,int(t*n))
    s=t*n-i
    a,b,c,d=(points[max(0,i-1)],points[i],points[i+1],points[min(n,i+2)])
    return tuple(y+.5*s*(z-x+s*(2*x-5*y+4*z-w+s*(-x+3*y-3*z+w))) for x,y,z,w in zip(a,b,c,d))


def rotate(v,angles):
    x,y,z=v
    a,b,c=map(radians,angles)
    x,y=x*cos(c)-y*sin(c),x*sin(c)+y*cos(c)
    y,z=y*cos(a)-z*sin(a),y*sin(a)+z*cos(a)
    return x*cos(b)+z*sin(b),y,z*cos(b)-x*sin(b)


def quat(angles):
    a,b,c=(radians(x)/2 for x in angles)
    return (sin(a)*cos(b)*cos(c)+cos(a)*sin(b)*sin(c),
            cos(a)*sin(b)*cos(c)-sin(a)*cos(b)*sin(c),
            cos(a)*cos(b)*sin(c)-sin(a)*sin(b)*cos(c),
            cos(a)*cos(b)*cos(c)+sin(a)*sin(b)*sin(c))


def aim(base,target):
    a,b=unit(base),unit(target)
    if dot(a,b)<-.9999:return (*unit(cross(a,(0,0,1))),0)
    return unit((*cross(a,b),1+dot(a,b)))


def put_string(f,text):
    raw=text.encode("ascii")
    f.write(bytes([len(raw)])+raw)


class Model:
    def __init__(self,name):
        self.name=name
        self.points=[]
        self.indices=[]
        self.bones={}
        self.parent=[]
        self.pivots={}
        self.base=ZERO
        self.clips={}
        self.joint("root",None,ZERO)

    def joint(self,name,parent=None,pivot=None):
        if name not in self.bones:
            self.bones[name]=len(self.parent)
            self.parent.append(self.bones[parent] if parent else -1)
            self.pivots[name]=add(self.base,pivot or ZERO)
        self.current=self.bones[name]
        return name

    def surface(self,n,m,point,colour,flip=False,loop=True,extra=0):
        # Parameter u runs around a closed section. t runs along the spine.
        first=len(self.points)
        count=n if loop else n+1
        rows=[[point(i/n,j/m) for i in range(count)] for j in range(m+1)]
        for j,row in enumerate(rows):
            for i,p in enumerate(row):
                a,b=((i-1)%n,(i+1)%n) if loop else (max(0,i-1),min(n,i+1))
                du=sub(row[b],row[a])
                if dot(du,du)<1e-10:
                    near=rows[j-1 if j else 1]
                    du=sub(near[b],near[a])
                dv=sub(rows[min(m,j+1)][i],rows[max(0,j-1)][i])
                normal=unit(cross(dv,du) if flip else cross(du,dv))
                col=rgb(colour(i/n,j/m,p) if callable(colour) else colour)
                self.points.append((add(self.base,p),normal,col,self.current,extra))
                if i<n and j<m:
                    x=first+j*count+i
                    y=first+j*count+(i+1)%count
                    self.indices.extend((x,x+count,y,y,x+count,y+count) if flip else
                                        (x,y,x+count,y,y+count,x+count))

    def oval(self,pos,r,c,angles=ZERO,n=14,m=9,power_y=1,power_x=1,extra=0):
        def p(u,t):
            a=t*pi-pi/2
            f=max(.002,cos(a)**power_y)
            v=(r[0]*f*power(sin(TAU*u),power_x),r[1]*power(sin(a),power_y),
               r[2]*f*power(cos(TAU*u),power_x))
            return add(pos,rotate(v,angles) if angles!=ZERO else v)
        self.surface(n,m,p,c,extra=extra)

    def loft(self,rows,c,n=20,steps=2,power_x=1):
        # y, z centre, horizontal radius, depth, optional x centre
        def p(u,t):
            y,z,w,d,*x=cat(rows,t)
            return ((x[0] if x else 0)+power(sin(TAU*u),power_x)*max(.001,w),y,
                    z+max(.001,d)*power(cos(TAU*u),power_x))
        self.surface(n,(len(rows)-1)*steps,p,c)

    def sweep(self,path,c,n=9,steps=3,up=(0,0,1),extra=0):
        # Parallel transport avoids twists through changing curvature.
        m=(len(path)-1)*steps
        spine=[cat(path,i/m) for i in range(m+1)]
        axes=[]
        for j,pt in enumerate(spine):
            tangent=unit(sub(spine[min(m,j+1)][:3],spine[max(0,j-1)][:3]))
            a=cross(tangent,up)
            if dot(a,a)<1e-6:a=cross(tangent,(0,1,0))
            a=unit(a)
            up=unit(cross(a,tangent))
            axes.append((a,up))
        def p(u,t):
            j=round(t*m)
            a,b=axes[j]
            q=spine[j]
            return add(q[:3],add(mul(a,max(.001,q[3])*sin(TAU*u)),
                                  mul(b,max(.001,q[-1])*cos(TAU*u))))
        self.surface(n,m,p,c,extra=extra)

    def clip(self,name,duration,pose,fps=15):
        count=round(duration*fps)
        frames=[pose(duration*i/count,i/count) for i in range(count+1)]
        tracks={}
        for bone,key in self.bones.items():
            values=[]
            for frame in frames:
                pos,angle,scale=frame.get(bone,(ZERO,ZERO,ONE))
                q=quat(angle) if len(angle)==3 else angle
                vals=(*pos,*q,*scale)
                data=struct.pack("<10h",*(round(x*4096) for x in vals))
                values.append(data)
            if len(set(values))>1:tracks[key]=values
            elif values[0]!=struct.pack("<10h",0,0,0,0,0,0,4096,4096,4096,4096):
                tracks[key]=values[:1]
        assert all(name in self.bones for frame in frames for name in frame)
        self.clips[name]=(duration,count,tracks)

    def save(self,f):
        print(self.name,len(self.points),"vertices",len(self.indices)//3,"triangles",len(self.bones),"joints")
        assert len(self.points)<65536 and len(self.bones)<=48
        put_string(f,self.name)
        f.write(struct.pack("<BIIB",len(self.bones),len(self.points),len(self.indices),len(self.clips)))
        for name,i in self.bones.items():
            put_string(f,name)
            f.write(struct.pack("<b3f",self.parent[i],*self.pivots[name]))
        for v,n,c,b,k in self.points:
            f.write(struct.pack("<3h3b5B",*(round(f*4096) for f in v),*(round(f*127) for f in n),
                                *(round(clamp(i,255)) for i in c),k,b))
        f.write(struct.pack("<%dH"%len(self.indices),*self.indices))
        for name,(seconds,count,tracks) in self.clips.items():
            put_string(f,name)
            f.write(struct.pack("<fBB",seconds,count,len(tracks)))
            for key,values in tracks.items():
                f.write(bytes((key,len(values)))+b"".join(values))
