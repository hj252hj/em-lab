"""静电场 v3 的透视模型。坐标 y 向上，z 指向初始视点，屏幕坐标沿用 Manim 模板。"""
from functools import lru_cache
from math import cos, sin, pi
import cairo
import moderngl as gl
import numpy as np

TOP, H, W = 140, 800, 1920
F = 1530.
O = np.zeros(3)
X, Y, Z = np.eye(3)
TAU = 2*pi

# 视线、透视焦距和相机俯仰共用于模型、地面和文字锚点。
CAM = """#version 330
uniform mat3 view;
uniform vec2 mid;
uniform float dist, focal;
uniform vec2 res;
"""

QUAD = """#version 330
void main() {
    vec2 p = vec2((gl_VertexID<<1)&2, gl_VertexID&2);
    gl_Position = vec4(p*2.-1.,0.,1.);
}"""

FLOOR = CAM + """
out vec4 color;
uniform float floorY;
uniform vec3 accent;
uniform vec3 shadow[3];
float sq(float x){return x*x;}
void main(){
    vec2 xy=gl_FragCoord.xy-mid;
    vec3 ray=vec3(xy.x,-xy.y,-focal)*view;
    vec3 eye=vec3(0.,0.,dist)*view;
    vec3 bg=vec3(.022,.051,.098);
    float s=exp(-dot(xy,xy)/220000.);
    bg+=vec3(.019,.036,.061)*s+accent*.053*s;
    if(ray.y<-.001){
        vec3 p=eye+ray*((floorY-eye.y)/ray.y);
        float r=length(p.xz);
        float vis=exp(-.073*r*r);
        vec2 a=p.xz*1.42;
        vec2 uv=abs(fract(a-.5)-.5)/max(fwidth(a),vec2(.00001));
        float grid=1.-smoothstep(.1,1.2,min(uv.x,uv.y));
        float rings=1.-smoothstep(.0,1.55,abs(fract(r-.5)-.5)/max(.0001,fwidth(r)));
        vec3 floorColor=(.15+grid*.23+rings*.19)*vec3(.30,.48,.70);
        for(int i=0;i<3;i++){
            vec2 v=p.xz-shadow[i].xy;
            float h=shadow[i].z;
            floorColor *= 1.-.9*h*exp(-5.*(sq(v.x)+sq(v.y*.92)));
            floorColor += h*accent*.085*exp(-2.*dot(v,v));
        }
        bg+=vis*floorColor;
    }
    color=vec4(bg,1.);
}"""

VERT = CAM + """
in vec3 vertex;
in vec3 p, q;
in vec2 radii;
in vec4 tint;
in float kind;
out vec3 local, norm, loc;
flat out vec4 pigment;
flat out float material;
void main(){
    pigment=tint;
    material=kind;
    local=vertex;
    vec3 world, n;
    if(kind==4.){
        world=p+q*vertex; n=vertex/q;
    }else if(kind==1.||kind==2.){
        world=p+radii.x*vertex; n=vertex;
    }else{
        vec3 w=normalize(q-p);
        vec3 u=normalize(cross(w,abs(w.y)<.92?vec3(0.,1.,0.):vec3(1.,0.,0.)));
        vec3 radial=u*vertex.x+cross(w,u)*vertex.z;
        world=mix(p,q,vertex.y)+radial*mix(radii.x,radii.y,vertex.y);
        n=radial+w*((radii.x-radii.y)/length(p-q));
    }
    loc=view*world;
    norm=view*normalize(n);
    float depth=dist-loc.z;
    vec2 ndc=2.*mid/res-1.;
    gl_Position=vec4(ndc*depth+vec2(1.,-1.)*loc.xy*2.*focal/res,
       (depth-1.)*1.031746-1.,depth);
}"""

FRAG = """#version 330
in vec3 norm, local, loc;
flat in vec4 pigment;
flat in float material;
uniform float dist, patchAmount;
out vec4 color;
float sq(float a){return a*a;}
float band(float x){
    return 1.-smoothstep(.16,1.18,abs(fract(x-.5)-.5)/max(.00001,fwidth(x)));
}
void main(){
    vec3 N=normalize(norm), V=normalize(vec3(0.,0.,dist)-loc);
    vec3 L=normalize(vec3(-.48,.75,.55));
    float d=dot(N,L), nv=dot(N,V);
    vec3 c=pigment.rgb;
    float a=pigment.a;
    float haze=smoothstep(-2.6,1.85,loc.z);
    float rim=pow(max(0.,1.-abs(nv)),2.3);
    float light=max(0.,dot(normalize(L+V),N));
    if(material==4.){
        vec3 b=normalize(local);
        float longitude=atan(b.z,b.x)/6.2831853;
        float lat=asin(clamp(b.y,-1.,1.))/3.14159265;
        float grid=max(band(longitude*22.)*(1.-smoothstep(.86,1.,abs(b.y))),band(lat*12.));
        float equator=exp(-sq(lat*190.));
        float meridian=exp(-sq(b.z*94.));
        float sheen=pow(light,24.)*.32+pow(light,160.)*.25;
        vec3 R=reflect(-V,N);
        float strip=exp(-sq((R.y-.57)*10.))*smoothstep(.05,.9,-R.x);
        float g=grid*.20+.34*max(equator,meridian);
        float areaMark=patchAmount*(1.-smoothstep(.166,.174,length(b-normalize(vec3(.56,.56,.78)))));
        float back=nv<0.?.40:1.;
        a*=min(1.,back*(.052+.06*max(0.,d)+.66*rim+g+sheen+.17*strip)+.78*areaMark);
        c=mix(c*.54,c,.48+.38*d)+vec3(.17,.24,.27)*(rim+g)+sheen+.21*strip;
        c=mix(c,vec3(1.,.75,.27),areaMark);
    }else if(material==1.){
        float diff=.26+.77*smoothstep(-.67,1.,d);
        c=c*diff+pow(light,18.)*.29+pow(light,125.)*.64;
        c+=vec3(.36,.43,.51)*rim+pigment.rgb*.10*max(0.,-N.y);
        vec2 u=abs(N.xy);
        float signDist=min(max(u.x-.10,u.y-.425),max(u.y-.10,u.x-.425));
        c=mix(c,vec3(1.,.99,.88),1.-smoothstep(-.017,.017,signDist));
    }else if(material==2.){
        c+=vec3(.42)*max(nv,0.);
    }else if(material==3.){
        c*=.78+.20*d+.13*max(0.,nv);
        a*=.29+.71*haze;
    }else{
        c=c*(.59+.47*max(0.,d))+.21*pow(light,12.)+.13*rim;
    }
    color=vec4(c,a);
}"""

# 决定景深的是几何深度。离焦处以小半径圆盘采样，焦平面上的力箭头保持清晰。
FOCUS = """#version 330
uniform sampler2D photo, depthMap;
uniform vec2 res;
uniform float dist, center, rightEdge;
out vec4 outputColor;
void main(){
    vec2 pos=gl_FragCoord.xy;
    vec2 uv=pos/res;
    float depth=texture(depthMap,uv).r;
    float z=2.031746/(2.031746-2.*depth);
    float amt=depth>.9999 ? 0. : min(3.6,2.45*max(0.,abs(z-dist)-.92));
    vec3 a=texture(photo,uv).rgb;
    if(amt>.25){
        vec2 dir=vec2(1.,0.);
        for(int i=0;i<9;i++){
            dir=mat2(-.737,.675,-.675,-.737)*dir;
            a+=texture(photo,uv+dir*amt*sqrt((float(i)+.5)/9.)/res).rgb;
        }
        a*=.1;
    }
    float mask=smoothstep(0.,74.,min(res.y-pos.y,pos.y));
    mask*=smoothstep(0.,86.,pos.x)*(1.-smoothstep(rightEdge-170.,rightEdge,pos.x));
    float bloom=exp(-pow(abs((pos.x-center)/530.),2.)-pow(abs((pos.y-373.)/480.),2.));
    vec3 sky=vec3(.0235,.051,.098)+bloom*vec3(.012,.027,.041);
    outputColor=vec4(mix(sky,a,mask),1.);
}"""


@lru_cache(None)
def rgb(color):
    return tuple(v/255 for v in bytes.fromhex(color))


def mesh(n, m):
    u,v = np.meshgrid(np.linspace(0,TAU,n+1), np.linspace(0,1,m+1))
    r,y = (np.cos((v-.5)*pi),np.sin((v-.5)*pi)) if m>1 else (np.ones_like(v),v)
    pts = np.stack((r*np.cos(u), y, r*np.sin(u)),axis=-1)
    ids = np.arange(u.size).reshape(u.shape)[:-1,:-1,None]+np.array([0,1,n+1, 1,n+2,n+1])
    if m>1:
        ids=ids[:,:,::-1]
    return pts.astype("f4"),ids.astype("i4")


class Studio:
    def __init__(self):
        g = self.g = gl.create_standalone_context()
        size = W,H
        self.ms = g.framebuffer(g.renderbuffer(size, samples=4),g.depth_renderbuffer(size,samples=4))
        photo,depth = g.texture(size,4),g.depth_texture(size)
        depth.compare_func = ""
        self.img = g.framebuffer(photo,depth)
        self.final = g.simple_framebuffer(size,4)
        self.p = g.program(vertex_shader=VERT,fragment_shader=FRAG)
        self.floor = g.program(vertex_shader=QUAD,fragment_shader=FLOOR)
        self.focus = g.program(vertex_shader=QUAD,fragment_shader=FOCUS)
        self.post = g.vertex_array(self.focus,[])
        self.plane = g.vertex_array(self.floor,[])
        self.focus["photo"]=0
        self.focus["depthMap"]=1
        self.focus["res"]=size
        self.buf = g.buffer(reserve=13*4*16000,dynamic=True)
        self.shapes = {}
        for name,n,m in (("rod",12,1),("light",16,10),("charge",64,40),("shell",160,96)):
            v,i = mesh(n,m)
            self.shapes[name] = g.vertex_array(self.p,[
                (g.buffer(v.tobytes()),"3f","vertex"),
                (self.buf,"3f 3f 2f 4f 1f /i","p","q","radii","tint","kind")
            ],g.buffer(i.tobytes()))
        self.pixels = bytearray(W*H*4)
        self.frame = cairo.ImageSurface.create_for_data(self.pixels,cairo.FORMAT_ARGB32,W,H)

    def camera(self,center,scale,yaw,pitch,accent,ground=-1.87):
        self.center=np.array(center)
        self.zoom=scale
        self.dist=F/scale
        self.ground=ground
        self.accent=accent
        cx,sx,cy,sy=cos(pitch),sin(pitch),cos(yaw),sin(yaw)
        self.view=np.array([[cy,0,-sy],[-sx*sy,cx,-sx*cy],[cx*sy,sx,cx*cy]])
        self.shadow=[]
        self.patch=0
        self.spheres=[]
        self.sparks=[]
        self.glass=[]
        self.rods=[]

    def project(self,p):
        x,y,z=self.view @ p
        return self.center + np.array([x,-y])*(F/(self.dist-z))

    def charge(self,p,r,col):
        if r<.001: return
        self.spheres.append((*p,0,0,0,r,r,*rgb(col),1,1))
        self.shadow.append((p[0],p[2],min(1.,r*6)))

    def ball(self,p,r,col,a=1):
        if r>.0003 and a>.001:
            self.sparks.append((*p,0,0,0,r,r,*rgb(col),a,2))

    def shell(self,p,r,col,a):
        if a>.001: self.glass.append((*p,*r,0,0,*rgb(col),a,4))

    def rod(self,p,q,r,col,a=1,tip=None,kind=0):
        if a>.002 and r>.0002:
            self.rods.append((*p,*q,r,r if tip is None else tip,*rgb(col),a,kind))

    def arrow(self,p,q,col,r,a=1,kind=0):
        v=q-p
        length=np.linalg.norm(v)
        if length<.001 or a<.002: return
        b=q-v*min(.48,r*6.9/length)
        self.rod(p,b,r,col,a,kind=kind)
        self.rod(b,b-.12*r*v/length,r*2.65,col,a,0,kind)
        self.rod(b,q,r*2.65,col,a,0,kind)

    def paths(self,xyz,color,r,a):
        if a<.001: return
        p,q=xyz[:,:-1].reshape(-1,3),xyz[:,1:].reshape(-1,3)
        batch=np.empty((len(p),13),"f4")
        batch[:,:3],batch[:,3:6]=p,q
        batch[:,6:]=(r,r,*rgb(color),a,3)
        self.rods.extend(batch)

    def show(self,c,right=1220):
        g=self.g
        self.ms.use()
        self.ms.clear(0,0,0,1)
        for prog in (self.floor,self.p):
            prog["view"].write(self.view.T.astype("f4").tobytes())
            prog["mid"]=tuple(self.center-[0,TOP])
            prog["dist"]=self.dist
            prog["focal"]=F
        self.p["res"]=W,H
        self.floor["accent"]=rgb(self.accent)
        self.floor["shadow"]=(self.shadow+[(0,0,0)]*3)[:3]
        self.floor["floorY"]=self.ground
        self.p["patchAmount"]=self.patch
        g.enable_only(0)
        self.plane.render(vertices=3)
        g.enable_only(gl.DEPTH_TEST|gl.BLEND|gl.CULL_FACE)
        g.front_face="cw"
        g.blend_func=gl.SRC_ALPHA,gl.ONE_MINUS_SRC_ALPHA
        def emit(name,items):
            if not items: return
            self.buf.write(np.asarray(items,"f4").tobytes())
            self.shapes[name].render(instances=len(items))
        g.cull_face="back"
        emit("charge",self.spheres)
        emit("rod",self.rods)
        emit("light",self.sparks)
        # 同心壳按从远到近的顺序依次合成背、前半面，球内物体遮住背面网格。
        if self.glass:
            self.ms.depth_mask=False
            g.cull_face="front"
            for shell in reversed(self.glass): emit("shell",[shell])
            g.cull_face="back"
            for shell in self.glass: emit("shell",[shell])
            self.ms.depth_mask=True
        g.copy_framebuffer(self.img,self.ms)
        self.final.use()
        g.enable_only(0)
        self.img.color_attachments[0].use(0)
        self.img.depth_attachment.use(1)
        self.focus["dist"]=self.dist
        self.focus["rightEdge"]=right
        self.focus["center"]=self.center[0]
        self.post.render(vertices=3)
        self.frame.flush()
        self.final.read_into(self.pixels,components=4)
        self.frame.mark_dirty()
        c.set_source_surface(self.frame,0,TOP)
        c.paint()

