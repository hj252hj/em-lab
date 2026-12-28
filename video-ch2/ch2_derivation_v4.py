"""静电场 v4。Manim CE 0.19，ModernGL，matplotlib 3.11，Edge TTS。
运行 python ch2_derivation_v4.py。与第一章、第二章源文件保持目录结构。
长度、力、场强、通量、电位各用独立的相对单位。真空，正试探电荷足够小。
"""
import asyncio
from functools import lru_cache
import json
from math import pi, cos, sin, sqrt
from pathlib import Path
import subprocess
import tempfile
import urllib.request

import cairo
from matplotlib.mathtext import MathTextParser
from matplotlib.path import Path as MPath
import numpy as np
from PIL import ImageFont

import gauss_sample as g
from gauss_sample import base,space,O,X,Y,Z,TAU,mix,fade,span,ink,face,line,dot,arrow,halo,dash,path
from ch1_derivation import bgr

NAME="ch2-derivation-v4"
ROOT=base.ROOT
FPS,SR=30,base.SR
CACHE=Path(tempfile.gettempdir())/"em-lab-ch1-render"/"ch2v4"
FONT="SourceHanSansSC-Medium.otf"
# 主题、问题、动作时长、结果解释、公式推导。实测每句语音决定后续动作时刻。
LESSONS=[
 ("库仑力","两个正电荷离得更远，推力会怎么变？",3.8,
  ["盯住小电荷上的箭头。","距离从一变成二。","推力却从四份降到一份。","实验还表明，任一电荷量加倍，力就加倍。"],
  ["两个电荷量相乘。","再除以距离的平方。","乘上真空中的比例常数，就是库仑力的大小。"]),
 ("电场强度","换一颗电量加倍的试探电荷，场会变吗？",3.4,
  ["位置不变，试探电荷量加倍。","力也跟着加倍。","每单位电量受到的力，却没有变。"],
  ["用力除以试探电荷量，就得到电场强度。","约掉试探电荷量，只剩场源和距离。"]),
 ("电场叠加","两颗电荷一起作用，合场强指向哪儿？",4.8,
  ["在同一个点，一支箭头向右，另一支向上。","把第二支平移到第一支的末端。","从起点指向终点，就是合场强。"],
  ["场强按矢量相加。","两支箭头互相垂直，三份和四份合成五份。"]),
 ("一束电场线","距离加倍，同样大的一格里还剩几根线？",5.5,
  ["每根线代表同样多的电通量。","原来一格穿过四根。","现在面积铺开成四格，每格只有一根。","所以场强只剩四分之一。"],
  ["场强乘以正对电场的面积。","四分之一乘四，整束通量不变。"]),
 ("面元投影","只把这块小面倾斜，通量会变吗？",3.6,
  ["面元没变小。","沿电场方向看，它的投影变小了。","法线和电场成六十度，投影就减半。"],
  ["场强乘以投影面积，就是这一小块的通量。","让面积矢量沿着法线，就能写成点乘。"]),
 ("球面通量","整个球面的通量，怎么从一小块算出来？",3.9,
  ["正点电荷就在球心。","球面上处处一样远，场强大小相同。","电场又垂直穿过每一小块。"],
  ["把各块相加，就是场强乘球面积。","代入点电荷的场强，约掉半径的平方。","只剩电荷量除以真空介电常数。"]),
 ("任意闭合面","把球面捏出凹凸，总通量会变吗？",5,
  ["看这束线和曲面的交点。","面元虽然变斜，正对场线的投影才算数。","同一束线，穿出的通量没变。","即使折回去，多出的一进一出也会抵消。"],
  ["面内的场线最终都要穿出。","所以换成任意闭合面，总通量仍然相同。"]),
 ("面外电荷","电荷放在面外，它给这个面贡献多少通量？",4.9,
  ["我们只算这颗面外电荷。","规定向外为正。","同一束线穿入记负，穿出记正。"],
  ["一进一出，大小相等，符号相反。","相加以后，净通量为零。"]),
 ("高斯定律","面内电荷量加倍，总通量会怎样？",3.9,
  ["原来穿出一份。","电荷量加倍，就穿出两份。","多个电荷的贡献也能叠加。","正负电荷带着符号相加，得到面内净电荷。"],
  ["沿闭合面，把每一小块的通量加起来。","结果只由面内净电荷决定。","这就是高斯定律。"]),
 ("电场力做功","正电荷顺着电场走，电位怎么变？",4.1,
  ["力和位移同向，电场力做正功。","电势能就减少了。","每单位电荷的电势能，叫作电位。"],
  ["把电场力做的功除以电荷量。","得到的就是起点比终点高出的电位。"]),
 ("点电荷的电位","距离加倍，电位也会只剩四分之一吗？",6.4,
  ["距离取一、二、四。","电位依次是两份、一份、半份。","把无穷远处的电位定为零。","看曲线下方，从当前位置一直到远处的面积。"],
  ["把沿途每一小段的场强乘以路程，再相加。","对距离平方的倒数积分。","得到距离的倒数，所以距离加倍，电位减半。"]),
 ("等位面与电场","沿着同一个球壳走，电场力做功吗？",5.4,
  ["半径没变，电位也没变。","沿球面走，位移与电场垂直，电场力不做功。","跨过球壳，电位才会改变。"],
  ["沿电场走，每单位距离的电位降幅，就是场强。","梯度指向电位上升最快的方向。","电场指向下降最快的方向，所以有个负号。"]),
]


async def voices(folder):
    pool=asyncio.Semaphore(3)
    async def say(s):
        out=folder/(s+".mp3")
        if out.exists() and out.stat().st_size>1200: return
        async with pool:
            for retry in range(4):
                try:
                    await base.edge_tts.Communicate(s,base.VOICE,rate="-7%").save(str(out))
                    if out.stat().st_size>1200: return
                except Exception:
                    if retry==3: raise
                await asyncio.sleep(1+retry*2)
    await asyncio.gather(*(say(s) for _,question,_,a,b in LESSONS for s in [question]+a+b))


def track(folder):
    folder.mkdir(exist_ok=True,parents=True)
    if not (folder/FONT).exists():
        urllib.request.urlretrieve("https://raw.githubusercontent.com/adobe-fonts/source-han-sans/release/OTF/SimplifiedChinese/"+FONT,folder/FONT)
    asyncio.run(voices(folder))
    audio=[]; story=[]; cues=[]; script=["第二章　静电场　｜　公式的由来　v4"]
    samples=0
    def now(): return samples/SR
    def put(x):
        nonlocal samples
        audio.append(x)
        samples+=len(x)
    def wait(t): put(np.zeros(round(t*SR),np.float32))
    def speak(text):
        x=base.speech(folder,text)
        x*=min(.096/np.sqrt(np.mean(x*x)),.82/max(abs(x)))
        start=now()
        script.append(base.stamp(start)+"　"+text)
        put(x)
        cues.append((start,now()+.10,text))
    for i,(topic,question,move,why,math) in enumerate(LESSONS):
        script.extend(["",f"{i+1:02}　{topic}",""])
        start=now()
        wait(.46)
        speak(question)
        ask=now()
        wait(2.50)
        begin=now()
        wait(move)
        end=now()
        wait(2.06)
        explain=[]; steps=[]
        for group,marks in [(why,explain),(math,steps)]:
            for text in group:
                marks.append(now())
                speak(text)
                wait(.38)
        hold=now()-.38
        wait(2.45)
        wait(((-samples)%(SR//FPS))/SR)
        story.append(dict(i=i,start=start,ask=ask,begin=begin,end=end,why=explain,steps=steps,hold=hold,stop=now()))
    base.sf.write(folder/"voice.wav",np.concatenate(audio),SR)
    (folder/"timing.json").write_text(json.dumps([story,cues],ensure_ascii=False),encoding="utf8")
    (folder/(NAME+".srt")).write_text("\n".join(f"{i}\n{base.stamp(a)} --> {base.stamp(b)}\n{s}\n" for i,(a,b,s) in enumerate(cues,1)),encoding="utf8")
    (folder/(NAME+"-narration.txt")).write_text("\n".join(script)+"\n",encoding="utf-8-sig")
    return story,cues


NIGHT="0B101B"; CLOUD="F1F5F9"; MILK="E8EEF5"; ASH="94A3B8"; STAR="FFF3C4"
Q="F26D5B"; E="F4C15D"; JADE="4ECDC4"; EDGE="80ECE4"; R="A78BFA"
PHI="60A5FA"; STEEL="3B82A6"; SKY="6FB3D2"; WORK="FFD5A1"
CODES={"q":Q,"Q":Q,"E":E,"S":JADE,"r":R,"Φ":PHI,"ε":ASH,"ϵ":ASH,"U":STAR,"W":WORK,"F":STAR,"θ":CLOUD}
base.art.font=lru_cache(None)(lambda kind,sz:ImageFont.truetype(str(CACHE/FONT),sz))


def txt(c,s,p,size=28,col=MILK,a=1,align=.5):
    base.art.label(c,s,*p,size,col,a,"cn",align)


def capsule(c,p,w,h,col,alpha):
    x,y=p; dx=(w-h)/2
    c.new_sub_path()
    c.arc(x+dx,y,h/2,-pi/2,pi/2)
    c.arc(x-dx,y,h/2,pi/2,pi*1.5)
    c.close_path(); ink(c,col,alpha);c.fill()


def subtitle(c,s,a):
    width=base.art.glyph(s,38,"cn").get_width()+66
    capsule(c,(960,987),width,75,"080C14",.72*a)
    txt(c,s,(960,985),38,CLOUD,a)


def formula_color(letter):
    return CODES.get(letter,MILK)


# STIX 的每个符号都有独立轮廓和基线，可沿模型中的物理对象移动。
parser=MathTextParser("path")


@lru_cache(None)
def typeset(src,size):
    from matplotlib.ft2font import LoadFlags
    ctx=cairo.Context(cairo.ImageSurface(cairo.FORMAT_A8,1,1))
    w,h,depth,items,rects=parser.parse("$"+src+"$",dpi=72*size/10)
    parts=[]
    for j,(ft,pts,code,gid,x,y) in enumerate(items):
        letter=chr(code)
        key=letter
        if letter in ("⃗","̂") and j+1<len(items):key=chr(items[j+1][2])
        if letter=="d" and j+1<len(items):
            k=j+1
            if items[k][2]==8407:k+=1
            if k<len(items): key=chr(items[k][2])
        if letter.isdigit() and j and chr(items[j-1][2]) in ("ε","ϵ"): key="ε"
        ft.set_size(pts,72*size/10)
        ft.load_glyph(gid,flags=LoadFlags.NO_HINTING)
        vs,cs=ft.get_path()
        for v,kind in MPath(vs,cs).iter_segments():
            if kind==1:ctx.move_to(v[0],-v[1])
            elif kind==2:ctx.line_to(v[0],-v[1])
            elif kind==3:
                a,b=ctx.get_current_point()
                i,jj,k,l=v
                ctx.curve_to((a+2*i)/3,(b-2*jj)/3,(k+2*i)/3,(-l-2*jj)/3,k,-l)
            elif kind==4:ctx.curve_to(*[v[i]*(-1 if i%2 else 1) for i in range(6)])
            elif kind==79:ctx.close_path()
        parts.append((key,letter,float(x-w/2),float(h/2-depth-y),ctx.copy_path(),ctx.path_extents()))
        ctx.new_path()
    for x,y,u,v in rects:
        ctx.rectangle(0,0,u,v)
        parts.append(("_","_",float(x-w/2),float(h/2-depth-y-v),ctx.copy_path(),ctx.path_extents()))
        ctx.new_path()
    return float(w),parts


def eq(c,src,p,size=50,a=1,progress=1,anchors=None,color=None,mark=False):
    if a<.001 or progress<=0:return
    w,items=typeset(src,size)
    if 0<progress<1:
        flash=span(progress,.74,1,.13)
        if flash:
            halo(c,p,max(96,w*.66),E,.08*flash)
            halo(c,p,max(68,w*.41),STAR,.06*flash)
    counts={}
    for key,letter,u,v,curve,box in items:
        col=color or formula_color(key)
        x,y=p[0]+u,p[1]+v
        a1,b1,a2,b2=box
        center=np.array([x+(a1+a2)/2,y+(b1+b2)/2])
        idx=counts.get(key,0)
        counts[key]=idx+1
        length=1.;alpha=a
        if progress<1:
            where=(anchors or {}).get((key,idx),(anchors or {}).get(key))
            start=.54*(.5+u/w)
            k=fade(progress,start,start+.44)
            if where is not None:
                shape=np.asarray(where,dtype=float)
                origin=shape.mean(axis=0) if shape.ndim==2 else shape
                d=(origin-center)*(1-k)
                d[1]+=sin(pi*k)*35
                x+=d[0];y+=d[1]
                length=.42+.58*k
                if shape.ndim==2 and 0<k<.74:
                    copy=center+d+(shape-origin)*(1-fade(k,.04,.74))
                    t=span(k,0,.74,.21)*a
                    if len(copy)==2:arrow(c,*copy,col,t,3.8,16)
                    else:
                        face(c,copy,col,.24*t)
                        path(c,copy,col,t,2,True)
                alpha*=fade(k,.18,.60)
            else:
                length=.75+.25*k
                y+=10*(1-k)
                alpha*=k
        if alpha<.001:continue
        c.save()
        c.translate(x,y)
        c.scale(length,length)
        c.append_path(curve)
        ink(c,col,alpha);c.fill()
        c.restore()
        if mark and letter in ("r","2","4","π"):
            t=fade(mark,.02,.64) if letter in ("r","2") else fade(mark,.42,1)
            if t:line(c,(x+a1-4,y+b2+4),(x+a1-4+(a2-a1+8)*t,y+b2+4-(b2-b1+8)*t),Q,alpha,3)


def level(c,p,name,value,col,a=1):
    if a<=0:return
    x,y=p
    txt(c,name,(x,y-39),27,ASH,a)
    eq(c,value,(x-18,y+21),62,a,color=col)
    txt(c,"份",(x+40,y+26),27,col,a)


def marker(c,p,col,a=1,r=10):
    dot(c,p,r+3,NIGHT,.93*a)
    dot(c,p,r,col,a,2.2);dot(c,p,r*.47,col,a)


def section(c,i):
    topic=LESSONS[i][0]
    group="库仑定律与电场强度" if i<3 else "电通量与高斯定律" if i<9 else "电位"
    txt(c,"静电场",(113,84),26,ASH,.95,0)
    line(c,(212,72),(212,96),SKY,.6,1.5)
    txt(c,group,(240,84),26,MILK,.9,0)
    txt(c,topic,(1806,84),28,STAR,.97,1)
    for j in range(12):
        x=679+j*47
        line(c,(x,84),(x+34,84),E if j==i else SKY,1 if j==i else .55 if j<i else .19,3.2 if j==i else 2)


def warp(d,f):
    x,y,z=d
    return 1+f*(.20*(x*x-y*y)+.14*x+.18*sin(4*y+1.6*z)*x-.24*np.exp(-10*((x-.80)**2+(y-.35)**2+z*z)))


def rgb(c):
    return "vec3("+",".join(f"{k/255:.7f}" for k in bytes.fromhex(c))+")"


FLOOR=space.CAM+"""
out vec4 color;
uniform float floorY;
uniform vec3 accent,shadow[3];
void main(){
    vec2 uv=(gl_FragCoord.xy-vec2(960.,434.))/vec2(1050.,740.);
    float r=length(uv);
    vec3 bg=mix(vec3(.07059,.10196,.16863),vec3(.04314,.06275,.10588),smoothstep(0.,.82,r));
    bg=mix(bg,vec3(.02353,.03529,.06275),smoothstep(.72,1.28,r));
    vec2 xy=gl_FragCoord.xy-mid;
    for(int i=0;i<3;i++){
        vec3 v=view*vec3(shadow[i].x,floorY,shadow[i].y);
        vec2 d=(xy-vec2(v.x,-v.y)*focal/dist)/vec2(143.,19.);
        bg+=shadow[i].z*(.013*accent-.028)*exp(-dot(d,d));
    }
    color=vec4(bg,1.);
}"""
FRAG="""#version 330
in vec3 norm,local,loc;
flat in vec4 pigment;
flat in float material;
uniform float dist,patchAmount,camLock;
out vec4 color;
float band(float x){
    float u=abs(fract(x-.5)-.5)/max(.00001,fwidth(x));
    return 1.-smoothstep(.04,.75,u);
}
void main(){
    vec3 N=normalize(norm), V=normalize(vec3(0.,0.,dist)-(1.-camLock)*loc);
    vec3 L=normalize(vec3(-.59,.76,.57));
    float d=dot(N,L), nv=dot(N,V);
    float spec=max(0.,dot(normalize(L+V),N));
    float rim=pow(max(0.,1.-abs(nv)),2.6);
    vec3 c=pigment.rgb;
    float a=pigment.a;
    if(material==1.){
        float light=smoothstep(-.79,.68,d);
        c=mix(DARK,c,light);
        c=mix(c,LIT,.38*pow(spec,6.)+.6*pow(spec,40.));
        c+=LIT*(.08*rim);
        vec2 u=abs(N.xy);
        float plus=min(max(u.x-.067,u.y-.35),max(u.y-.067,u.x-.35));
        c=mix(c,CREAM,1.-smoothstep(-.018,.022,plus));
    }else if(material==4.){
        vec3 b=normalize(local);
        float lon=atan(b.z,b.x)/6.2831853;
        float lat=asin(clamp(b.y,-1.,1.))/3.14159265;
        float grid=max(band(lon*22.)*(1.-smoothstep(.84,1.,abs(b.y))),band(lat*12.));
        float shine=.29*pow(spec,22.)+.38*pow(spec,142.);
        float back=nv<0.?.37:1.;
        float sweep=acos(clamp(dot(b,normalize(vec3(.8403,.38268,.3838))),-1.,1.))/3.14159265;
        float wave=patchAmount>0. ? 1.-smoothstep(patchAmount-.10,patchAmount,sweep):0.;
        c=mix(c,EDGE,clamp(.16+.22*d+.71*rim+grid*.34,0.,1.));
        c=mix(c,JADE,wave*.76);
        c+=shine*.54;
        a*=back*min(1.,.115+.28*grid+rim*.63+shine+wave*.075);
    }else if(material!=2.){
        c*=.90+.10*max(0.,d);
        if(material==3.)a*=.82+.18*smoothstep(-2.,.65,loc.z);
    }
    color=vec4(c,a);
}"""
for word,col in dict(DARK="9E342B",LIT="FFB4A2",CREAM=STAR,EDGE=SKY,JADE=JADE).items():
    FRAG=FRAG.replace(word,rgb(col))


class Optics(g.Lens):
    def __init__(self):
        old=space.FLOOR,space.FRAG,space.VERT,space.FOCUS
        space.TOP,space.H=0,1080
        space.FLOOR,space.FRAG=FLOOR,FRAG
        space.VERT=space.VERT.replace("in vec3 vertex;", """uniform float patchAmount;
float radius(vec3 b){
    float x=b.x,y=b.y,z=b.z;
    vec3 p=b-vec3(.80,.35,0.);
    return 1.+max(0.,-patchAmount)*(.20*(x*x-y*y)+.14*x+.18*sin(4.*y+1.6*z)*x-.24*exp(-10.*dot(p,p)));
}
in vec3 vertex;""").replace("world=p+q*vertex; n=vertex/q;","""
    float r=radius(vertex);
    world=p+q*vertex*r; n=vertex/q;
    if(patchAmount<0.){
        vec3 f=vec3(.001,0,0);
        vec3 grad=vec3(radius(vertex+f.xyz),radius(vertex+f.yxz),radius(vertex+f.yzx));
        grad=(grad-r)*1000.;
        n=(vertex-(grad-vertex*dot(grad,vertex))/r)/q;
    }""")
        space.FOCUS=space.FOCUS.replace("mix(sky,a,mask)","a+sky*(.000001*mask)")
        try: super().__init__()
        finally:space.FLOOR,space.FRAG,space.VERT,space.FOCUS=old
        self.last=None

    def camera4(self,zoom,yaw=0,pitch=0,lock=1,center=(960,454)):
        self.shot(center,zoom,yaw,pitch,lock,SKY,-285/zoom)
        self.p["camLock"]=lock

    def paint(self,c,a=1):
        signature=(tuple(self.center),self.zoom,self.view.tobytes(),self.lock,self.patch,
                   self.spheres,self.rods,self.glass,self.sparks)
        if signature!=self.last:
            self.show(c,2100)
            self.last=signature
        else:
            c.set_source_surface(self.frame,0,0);c.paint()
        for x,y,z,_,_,_,r,*_ in self.spheres:
            p=self.project(np.array([x,y,z]))
            for factor,gain in [(1.85,.095),(2.8,.043)]:halo(c,p,r*self.zoom*factor,Q,gain)


@lru_cache(1)
def studio():return Optics()


def field(s,source,r,n=44,phase=.4,clear=True):
    for j in range(n):
        h=2*(j+.5)/n-1
        phi=j*pi*(3-sqrt(5))+phase
        d=np.array([sqrt(1-h*h)*cos(phi),h,sqrt(1-h*h)*sin(phi)])
        if clear and d[0]>.18 and abs(d[1])<.19:continue
        fade_back=.27+.045*(s.view@d)[2]
        s.arrow(source+.12*d,source+r*d,E,.57/s.zoom,fade_back,3)
        s.rod(source+d*(r-15/s.zoom),source+d*r,4.2/s.zoom,E,fade_back+.08,0,3)


def keyline(s,p,v,alpha=.95):
    d=v-p
    if np.linalg.norm(d)<1e-4:return
    head=min(.29,19/s.zoom/np.linalg.norm(d))
    s.rod(p,v-d*head,1.3/s.zoom,E,alpha)
    s.rod(v-d*head,v,6.5/s.zoom,E,alpha,0)


def glass(c,pts,a=1):
    if a<=0:return
    face(c,pts,JADE,.24*a)
    path(c,pts,EDGE,a,2,True)


def ruler(c,x,y,right,a,value):
    line(c,(x,y),(right,y),R,.78*a,1.9)
    for _x in [x,right]:line(c,(_x,y-9),(_x,y+9),R,a,2.2)
    if value:eq(c,value,((x+right)/2,y+37),39,a,color=R)


def guide(c,p,q,col,a=.74):
    c.set_dash([6,8]);line(c,p,q,col,a,1.7);c.set_dash([])


class Shot:
    def __init__(self,info,t):
        self.__dict__.update(info)
        self.t=t
        self.u=max(0,min(1,(t-self.begin)/(self.end-self.begin)))
        self.move=fade(self.u,0,1)
        self.orbit=fade(t,self.start,self.ask+.56)
        self.lock=fade(t,self.ask-.67,self.ask+.82)
        self.final=fade(t,self.steps[-1]-.40,self.steps[-1]+1.13)
        self.form=fade(t,self.steps[0]-.64,self.steps[0]+.16)

    def stage(self,i):
        return fade(self.t,self.steps[i]-.28,self.steps[i]+.23)

    def write(self,i):
        until=self.steps[i+1]-.38 if i<len(self.steps)-1 else self.hold-.15
        return fade(self.t,self.steps[i],min(self.steps[i]+2.32,until))

    def math(self,c,expressions,anchors,p=(960,821),size=52):
        for i,expr in enumerate(expressions):
            a=1-self.stage(i+1) if i<len(expressions)-1 else 1
            if a>.001:eq(c,expr,p,size,a,self.write(i),anchors)


def sources(c,p,q,test=r"q",a=1):
    eq(c,"Q",p+[0,-82],44,a)
    eq(c,test,q+[0,-61],42,a)


def force(s,c,b):
    # 对比前相机对正两电荷的连线，屏幕长度比严格等于力的比值。
    changing=b.i==1
    t=b.move
    s.camera4(212,-.55*(1-b.orbit),.24*(1-b.orbit),b.lock,(960,446))
    p=-1.24*X
    r=1.55*(1+(0 if changing else t))
    q=p+r*X
    test=1+t if changing else 1
    F=(.77*test if changing else 1.65/(1+t)**2)
    end=q+F*X
    field(s,p,1.41,56)
    for u in (-1,1):
        for v in (-1,1):
            d=np.array([1.,.27*u,.29*v])
            keyline(s,p,p+3.22*d,.52)
    s.charge(p,.27,Q);s.charge(q,.124*test**(1/3),Q)
    s.arrow(q,end,STAR,.033)
    s.paint(c)
    A,B,H=map(s.project,(p,q,end))
    full=t==1; stable=t in (0,1)
    op=(1-b.form)
    sources(c,A,B,"2q" if changing and full else "q" if stable or not changing else "q^{\\prime}")
    if not changing:
        txt(c,"源电荷",A+[0,-133],27,CLOUD,1-t)
        txt(c,"试探电荷",B+[0,-112],27,CLOUD,1-t)
    eq(c,r"\vec F",H+[12,-44],42)
    ruler(c,A[0],681,B[0],op,"r=2" if full and not changing else "r=1" if stable else "")
    if stable:
        value=2 if changing and full else 1 if changing or full else 4
        level(c,(1252,228),"推力",str(value),STAR,op*b.lock)
    if b.u>0:
        ori=A+np.array([1.55*212,0])
        h=ori+(163 if changing else 349.8)*np.array([1.,0])
        if changing:
            for i in range(2):
                x=B[0]+(i+1)*163
                line(c,(x,B[1]+17),(x,B[1]+30),STAR,.6*t*op,2)
        else:
            v=np.array([0,164])
            guide(c,ori+v,h+v,ASH,.80*op)
            txt(c,"原来的力",ori+v+[-81,0],26,ASH,op)
            for f in range(5):
                px=mix(ori,h,f/4)+v
                line(c,px+[0,-6],px+[0,6],ASH,.74*op,2)
            line(c,ori+v,ori+v+np.array([212*F,0]),STAR,op,4)
    if changing:
        a=fade(b.t,b.why[2],b.why[2]+.58)*(1-b.form)
        eq(c,r"\frac{2F}{2q}=\frac{F}{q}",(960,808),52,a)
        expr=[r"\vec E=\frac{\vec F}{q}",r"E=\frac{kQq}{r^2q}=\frac{kQ}{r^2}"]
        b.math(c,expr,{"E":[B,H],"F":[B,H],"q":B,"Q":A,"r":(A+B)/2})
    else:
        expr=[r"F\propto Qq",r"F\propto\frac{Qq}{r^2}",r"F=k\,\frac{Qq}{r^2}\qquad k=\frac{1}{4\pi\varepsilon_0}"]
        b.math(c,expr,{"F":[B,H],"q":B,"Q":A,"r":[np.array([A[0],642]),np.array([B[0],642])]})
        txt(c,"真空中两个正点电荷",(960,724),27,ASH,b.stage(2))


def vectors(s,c,b):
    # 两个正源到观察点等距，电量之比为 3:4。
    f=b.final
    move=fade(b.t,b.steps[0]-.66,b.steps[0]+1.0)
    s.camera4(158-21*move,-.47*(1-b.orbit),.42*(1-b.orbit),b.lock,(950-394*move,426+53*move))
    p=np.array([-.10,-.01,0])
    a=p-2.16*X;d=p-2.16*Y
    for y,r in ((a,.201),(d,.22)):
        s.charge(y,r,Q)
    s.paint(c)
    A,D,P,H,V,C=map(s.project,(a,d,p,p+1.26*X,p+1.68*Y,p+1.26*X+1.68*Y))
    for L in [A,D]:
        guide(c,L+.12*(P-L),P,ASH,.65)
    eq(c,"3Q",A+[-79,0],41)
    eq(c,"4Q",D+[-91,0],41)
    shift=fade(b.u,.07,.52)
    length=fade(b.u,.58,.94)
    marker(c,P,MILK,1,7)
    eq(c,"P",P+[-28,28],35)
    arrow(c,P,H,E,.97,6,23)
    arrow(c,P,V,E,1-.65*shift,6,23)
    if shift>0:
        guide(c,V,C,E,.6*shift)
        arrow(c,mix(P,H,shift),mix(V,C,shift),E,1,6,23)
        path(c,[H+[-25,0],H+[-25,-25],H+[0,-25]],MILK,shift,2)
    if length>0:
        arrow(c,P,mix(P,C,length),STAR,1,6.5,24)
        marker(c,C,STAR,length,6)
    eq(c,"E_1=3",(P+H)/2+[0,46],39,b.lock)
    eq(c,"E_2=4",mix((P+V)/2+[-76,0],(H+C)/2+[81,0],shift),39,b.lock)
    eq(c,r"\vec E",(P+C)/2+[-42,-28],43,length)
    seeds={("E",0):[P,C],("E",1):[P,H],("E",2):[H,C]}
    eq(c,r"\vec E=\vec E_1+\vec E_2",(1336,450-58*f),52+round(16*f),1,b.write(0),seeds)
    eq(c,r"E=\sqrt{3^2+4^2}=5",(1336,552),68,1,b.write(1),{"E":[P,C],"3":[P,H],"4":[H,C]})
    txt(c,"垂直时用勾股定理",(1336,663),28,ASH,f)


def cell(c,at,alpha,grid=0,light=0):
    if alpha<.001:return
    t=np.linspace(-1,1,19)
    edge=[at(z,1) for z in t]+[at(1,-z) for z in t]+[at(-z,-1) for z in t]+[at(-1,z) for z in t]
    glass(c,edge,alpha)
    if grid:
        v=np.linspace(-1,-1+2*grid,20)
        path(c,[at(z,0) for z in v],EDGE,alpha,2)
        path(c,[at(0,-z) for z in v],EDGE,alpha,2)
    for i,(u,v) in enumerate(g.CELLS):
        if light:
            a=span(light,.17*i,.17*i+.45,.13)
            face(c,g.corners(lambda x,y:at((u+x)/2,(v+y)/2)),EDGE,.26*a)
        marker(c,at(u/2,v/2),E,alpha,12)


def beam(s,c,b):
    t=fade(b.u,0,.53)
    flat=fade(b.u,.56,.86)
    grid=fade(b.u,.81,.99)
    s.camera4(182,.28+.6*b.orbit,.30-.28*b.orbit,b.lock,(966,450))
    x=g.SOURCE
    P=s.project(x)
    r=g.R*(1+t)
    def uv(alt,u,v):return s.project(x+alt*g.ray(-u*g.HALF,v*g.HALF))
    def near(u,v):return mix(uv(g.R,u,v),np.array([573+108*u,436-108*v]),flat)
    def far(u,v):return mix(uv(r,u,v),np.array([1347+216*u,436-216*v]),flat)
    a=1-fade(flat,0,.65)
    if a>0:
        s.charge(x,.285,Q)
        for u,v in g.CELLS:
            d=g.ray(-u*g.HALF/2,v*g.HALF/2)
            keyline(s,x,x+(r+.67)*d,.95*a)
    s.paint(c)
    if a>0:
        eq(c,"Q",P+[0,91],44,a)
        for u,v in g.CELLS:
            end=uv(r,u,v)
            guide(c,mix(P,end,.14),end,SKY,.52*a)
            h=s.project(x+(r+.67)*g.ray(-u*g.HALF/2,v*g.HALF/2))
            for width,o in [(16,.044),(8,.095)]:line(c,mix(P,h,.10),h,"E09F3E",o*a,width)
        ruler(c,P[0],795,uv(r,0,0)[0],a*b.lock,"r" if t==0 else "2r" if t==1 else "")
        txt(c,"每根线代表相同的通量",(960,160),28,ASH,a)
    if t>0:cell(c,near,fade(t,0,.2)*(.44+.56*flat))
    cell(c,far,1,grid,fade(b.t,b.why[2],b.why[2]+2.15))
    if flat:
        k=fade(flat,.64,.97)
        txt(c,"球面等面积展开",(960,166),28,ASH,k)
        for i,(X0,dist,n,lines) in enumerate([(573,"r",1,4),(1347,"2r",4,1)]):
            eq(c,dist,(X0,167),46,k)
            txt(c,f"{n} 格",(X0-73,713),30,JADE,k if not i else grid)
            txt(c,f"每格 {lines} 根",(X0+58,713),30,E,k if not i else grid)
        arrow(c,(797,426),(1033,426),R,k,3,18)
        txt(c,"距离加倍",(916,374),29,STAR,k)
        eq(c,r"\frac{E_2}{E_1}=\frac{1}{4}",(916,522),51,fade(b.t,b.why[3],b.why[3]+1.1))
        b.math(c,[r"\Phi=E\,S",r"\frac{\Phi_2}{\Phi_1}=\frac{1}{4}\times 4=1"],
               {"Φ":g.corners(far),"E":[near(-.5,.5),near(.5,.5)],"S":g.corners(near),
                ("Φ",1):g.corners(near),"4":g.corners(far)},(960,845))


def projection(s,c,b):
    turn=b.move
    s.camera4(217,-.32-.44*b.orbit,.27-.13*b.orbit,b.lock,(934,438))
    theta=turn*pi/3
    P=-1.30*X;T=1.68*X
    n=cos(theta)*X+sin(theta)*Y
    k=-sin(theta)*X+cos(theta)*Y
    def plate(u,v):return P+.90*(u*Z+v*k)
    def shadow(u,v):return T+.90*(u*Z+cos(theta)*v*Y)
    A=g.corners(lambda u,v:s.project(plate(u,v)))
    B=g.corners(lambda u,v:s.project(shadow(u,v)))
    flat=g.corners(lambda u,v:s.project(T+.90*(u*Z+v*Y)))
    for v in [-.75,-.25,.25,.75]:
        x=T+.9*(v*Y-.33*Z)
        s.arrow(x-5.65*X,x+.86*X,E,.55/s.zoom,.32)
    s.arrow(P-1.85*X,P-.13*X,E,.015)
    s.arrow(P,P+1.94*X,E,.027)
    s.arrow(P,P+1.22*n,JADE,.026,fade(turn,0,.33))
    s.paint(c)
    for j in range(4):
        guide(c,flat[j],flat[(j+1)%4],ASH,.71*turn)
        guide(c,A[j],B[j],SKY,.79)
    glass(c,A);glass(c,B)
    for z in (-.5,0,.5):
        for x in [plate,shadow]:
            line(c,s.project(x(z,-1)),s.project(x(z,1)),EDGE,.31,1)
    for z in (-.5,0,.5):
        line(c,s.project(plate(-1,z)),s.project(plate(1,z)),EDGE,.31,1)
    p=s.project(P);h=s.project(P+1.94*X);y=s.project(P+1.22*n)
    marker(c,p,STAR,1,7)
    txt(c,"实际面元",(519,174),29,JADE)
    txt(c,"沿电场方向的投影",(1385,174),29,EDGE)
    txt(c,"局部近似匀强电场",(447,707),26,ASH,1-b.form)
    a=fade(turn,.12,.64)
    eq(c,r"\vec E",h+[-14,43],41)
    eq(c,r"\hat n",y+[29,-19],40,a,color=JADE)
    txt(c,"法线",y+[89,-21],26,JADE,a)
    g.arc(c,s,P,.58,theta,STAR,a)
    z=s.project(P+.82*(cos(theta/2)*X+sin(theta/2)*Y))
    eq(c,r"\theta",z,37,a)
    eq(c,r"60^\circ",z+[38,-41],38,fade(turn,.965,1))
    eq(c,r"S_\perp=\frac{S}{2}",(1414,707),48,fade(turn,.95,1))
    eq(c,r"d\Phi\ \times\ \frac{1}{2}",(960,827),49,
       fade(b.t,b.why[2]+1.2,b.why[2]+2.24)*(1-b.form))
    b.math(c,[r"d\Phi=E\,dS\cos\theta",r"d\Phi=\vec E\cdot d\vec S"],
           {"Φ":B,"E":[p,h],"S":A,"θ":z,"⃗":[p,y]})


def draw(c,t,data,duration):
    info,cues=data
    now=t+info["start"]
    b=Shot(info,now)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    SCENES[b.i](studio(),c,b)
    section(c,b.i)
    for start,stop,text in cues:
        if start<=now<=stop:subtitle(c,text,span(now,start,stop,.08))
    mixout=1-fade(min(t,duration-t),0,.27)
    if mixout>0:ink(c,NIGHT,mixout);c.paint()


def render_pieces(indices):
    story,cues=json.loads((CACHE/"timing.json").read_text(encoding="utf8"))
    base.draw=draw
    for i in indices:
        info=story[i]
        dest=f"take{i:02}"
        seconds=round(FPS*(info["stop"]-info["start"]))/FPS-1e-8
        lines=[v for v in cues if info["start"]<v[0]<info["stop"]]
        print("绘制",i+1,LESSONS[i][0],seconds,flush=True)
        with base.tempconfig({"media_dir":str(CACHE/dest),"pixel_width":1920,"pixel_height":1080,
                              "frame_rate":FPS,"disable_caching":True,"renderer":"cairo",
                              "output_file":dest,"progress_bar":"none","verbosity":"ERROR"}):
            scene=base.Electrostatics((info,lines),seconds)
            scene.render()
            Path(scene.renderer.file_writer.movie_file_path).replace(CACHE/(dest+".mp4"))
        print("已完成",dest,flush=True)


def finish():
    files=CACHE/"video-list.txt"
    files.write_text("".join(f"file 'take{i:02}.mp4'\n" for i in range(len(LESSONS))),encoding="utf8")
    ff=base.imageio_ffmpeg.get_ffmpeg_exe()
    subprocess.run([ff,"-y","-loglevel","error","-f","concat","-safe","0","-i",str(files),
                    "-i",str(CACHE/"voice.wav"),"-c:v","copy","-c:a","aac","-b:a","160k","-ar","48000",
                    "-movflags","+faststart",str(ROOT/(NAME+".mp4"))],check=True)
    for suffix in (".srt","-narration.txt"):
        (ROOT/(NAME+suffix)).write_bytes((CACHE/(NAME+suffix)).read_bytes())


SEED=g.radial(1.5,7.5)
ONES=np.ones(3)


def sphere(s,c,b):
    s.camera4(201,-.14+.52*b.orbit,.19,b.lock,(960,432))
    r=1.24
    s.patch=b.move*1.13
    s.charge(O,.21,Q)
    s.shell(O,r*ONES,STEEL,1)
    field(s,O,1.48,38,.61,False)
    s.arrow(SEED*r,SEED*(r+.86),E,.027)
    s.paint(c)
    A=s.center
    B=s.project(r*SEED)
    H=s.project((r+.86)*SEED)
    panel=g.corners(lambda u,v:s.project(r*g.radial(1.5+.5*u,7.5+.5*v)))
    # 按球心角从选中的小块依次铺开，每格短暂亮边后保留透明轮廓。
    if b.u>0:
        for normal,quad,dist in g.facets():
            if normal@s.view[2]<.07 or dist<.001:continue
            k=fade(b.u,.014+dist*.97,.19+dist*.97)
            if not k:continue
            pts=np.array([s.project(r*v) for v in quad])
            pulse=sin(pi*k)
            face(c,pts,JADE,.24*pulse+.045*k)
            path(c,pts,EDGE,.84*pulse+.13*k,1.0+.9*pulse,True)
    glass(c,panel)
    guide(c,mix(A,B,.26),B,R,.98)
    eq(c,"Q",A+[-61,51],44)
    eq(c,"r",mix(A,B,.63)+[0,28],42)
    eq(c,"E",H+[28,-20],42)
    eq(c,r"d\Phi",B+[82,48],42,1-b.move)
    if b.u>0:
        eq(c,r"S=4\pi r^2",(1387,437),47,b.move*(1-b.form))
    txt(c,"场强大小相等",(520,383),29,E,fade(b.t,b.why[1],b.why[1]+.63))
    eq(c,r"\theta=0^\circ",(520,475),44,fade(b.t,b.why[2],b.why[2]+.65))
    anchors={"Φ":panel,"E":[B,H],"S":panel,"Q":A,"r":[A,B],"4":panel,"π":panel}
    eq(c,r"\Phi=E\,S=E\,4\pi r^2",(960,813),52,1-b.stage(1),b.write(0),anchors)
    cut=fade(b.t,b.steps[1]+1.92,b.steps[2]-.40)
    eq(c,r"\Phi=\frac{Q}{4\pi\varepsilon_0 r^2}\times4\pi r^2",(960,816),52,
       1-b.stage(2),fade(b.t,b.steps[1],b.steps[1]+1.86),anchors,mark=cut)
    eq(c,r"\Phi=\frac{Q}{\varepsilon_0}",(960,816),68,1,b.write(2),anchors)


def shell_change(s,c,b):
    double=b.i==8
    f=fade(b.t,b.steps[0]-.42,b.steps[0]+1.26) if double else 0
    s.camera4(201-22*f,-.47+.68*b.orbit,.20,b.lock,(920-348*f,445+25*f))
    deform=0 if double else b.move
    s.patch=-deform
    r=1.27 if double else 1.19
    radii=ONES*r+deform*np.array([.25,.03,-.20])
    s.shell(O,radii,STEEL,1)
    s.charge(O,.218*((1+b.move)**(1/3) if double else 1),Q)
    axis=np.array([.87,.36,.34]);axis/=np.linalg.norm(axis)
    hit=[]
    count=14 if double else 31
    for j in range(count):
        h=(j+.5)*2/count-1
        for k in range(2 if double else 1):
            ang=j*pi*(3-sqrt(5))+.6+k*pi*.45
            v=np.array([sqrt(1-h*h)*cos(ang),h,sqrt(1-h*h)*sin(ang)])
            if not double and v@axis>.84:continue
            eta=v/radii
            meet=v*warp(eta/np.linalg.norm(eta),deform)/np.linalg.norm(eta)
            length=np.linalg.norm(meet)+.235
            if k:
                u=fade(b.u,.09+.17*(j%4)/4,.88+.1*(j%3)/3)
                if u<.02:continue
                length=length*u
            front=v@s.view[2]
            if double and front>-.06:
                keyline(s,O,v*length,.95)
                if length>=np.linalg.norm(meet):
                    hit.append(s.project(meet))
            else:
                s.arrow(O,v*length,E,.55/s.zoom,.32 if front>0 else .22,3)
                if length>=np.linalg.norm(meet) and front>.14:
                    s.ball(meet,.014,E,.65)
    if not double:
        def beam_dir(i,j):
            u=axis+np.array([.0,.155*j,-.174*i])
            return u/np.linalg.norm(u)
        def intersection(i,j):
            v=beam_dir(i,j)
            eta=v/radii
            return v*warp(eta/np.linalg.norm(eta),deform)/np.linalg.norm(eta)
        for i,j in g.CELLS:
            d=beam_dir(i*.50,j*.50)
            keyline(s,O,d*2.34)
            hit.append(s.project(intersection(i*.50,j*.50)))
        rays=g.corners(lambda i,j:s.project(intersection(i,j)))
    s.paint(c)
    A=s.center
    if not double:
        glass(c,rays)
        for p in hit:marker(c,p,E,1,6.6)
        dim=fade(b.t,b.why[0],b.why[0]+.4)
        corner=rays.mean(axis=0)
        p=np.array([1430,255])
        guide(c,corner+[49,-28],p+[-71,10],EDGE,dim)
        txt(c,"同一束线",p,27,EDGE,dim)
        eq(c,"Q",A+[-60,45],44)
        level(c,(484,426),"总通量","1",PHI,1-b.form)
        fold=span(b.t,b.why[3]-.5,b.steps[0]-.1,.38)
        if fold:
            # 穿过凹陷处的局部截面。沿同一条射线有出、入、出三个交点。
            z=fade(b.t,b.why[3]-.08,b.steps[0]-.95)
            curve=[(950+189*u,816-113*u*(u*u-1)) for u in np.linspace(-1.25,1.25,90)]
            path(c,curve,SKY,fold,2.1)
            txt(c,"凹面截线",(538,816),27,SKY,fold)
            arrow(c,(632,816),(632+653*z,816),E,fold,2.6,15)
            for k,(x0,label) in enumerate([(761,"出"),(950,"入"),(1139,"出")]):
                w=fold*fade(z,.2+.29*k,.26+.29*k)
                marker(c,(x0,816),E,w,7)
                txt(c,label,(x0,880),26,MILK,w)
            eq(c,"1-1+1=1",(1446,814),43,fold*fade(z,.78,1),color=PHI)
        b.math(c,[r"E_1\,dS_{\perp 1}=E_2\,dS_{\perp 2}",
                  r"\Phi=\oiint_S\vec E\cdot d\vec S=\frac{Q}{\varepsilon_0}"],
                  {"Φ":rays,"S":rays,"E":[A,corner],"Q":A},(960,831))
    else:
        for point in hit:marker(c,point,E,.96,7)
        eq(c,"Q" if b.u==0 else "2Q",A+[-87,57],43,1 if b.u in (0,1) else 0)
        if b.u in (0,1):level(c,(1421,431),"总通量","1" if not b.u else "2",PHI,1-f)
        p=s.project(SEED*r)
        h=s.project(SEED*(r+.60))
        anchors={"E":[p,h],"S":g.corners(lambda u,v:s.project(r*g.radial(1.5+.5*u,7.5+.5*v))),
                 "Q":A,"Φ":p,"∯":p}
        eq(c,r"\Phi=\oiint_S\vec E\cdot d\vec S",(1358,426),68,1,b.write(0),anchors)
        eq(c,r"=\frac{Q_{\rm in}}{\varepsilon_0}",(1358,555),68,1,b.write(1),anchors)
        txt(c,"高斯定律",(1358,282),32,STAR,b.write(2))
        txt(c,"只计面内净电荷",(1358,679),28,ASH,b.write(2))


def intersections(origin,d,r):
    v=origin@d
    h=sqrt(v*v-origin@origin+r*r)
    return origin+(-v-h)*d,origin+(-v+h)*d


def outside(s,c,b):
    s.camera4(213,-.33*(1-b.orbit),.20*(1-b.orbit),b.lock,(1112,449))
    r=1.22
    a=-2.58*X
    s.charge(a,.215,Q)
    s.shell(O,r*ONES,STEEL,1)
    field(s,a,.78,19,.62)
    io=fade(b.u,.01,.91)
    start=s.project(a)
    p1=p2=None
    for slope in [-.38,0,.38]:
        d=X+slope*Y
        d=d/np.linalg.norm(d)
        p,u=intersections(a,d,r)
        reach=.31+4.15*io
        keyline(s,a,a+d*reach,.95 if slope==0 else .68)
        if slope==0:p1,p2=s.project(p),s.project(u)
        for v in [p,u]:
            if reach>np.linalg.norm(v-a):
                s.ball(v,.036,STAR)
        if .04<io<1:s.ball(a+d*(reach-.1),.025,E)
    s.paint(c)
    eq(c,"Q",start+[0,86],43)
    txt(c,"面外电荷",start+[0,142],27,ASH)
    for j,(p,on) in enumerate([(p1,fade(io,.25,.31)),(p2,fade(io,.84,.89))]):
        dx=1 if j else -1
        marker(c,p,E,on)
        arrow(c,p+[0,-43],p+[dx*82,-43],JADE,on,3.3,15)
        txt(c,"外法线",p+[dx*50,-80],26,EDGE,on)
        txt(c,"穿出" if j else "穿入",p+[dx*84,32],28,STAR,on)
        eq(c,r"+1" if j else r"-1",p+[dx*71,155],49,on,color=PHI)
    b.math(c,[r"\Phi_{\rm in}+\Phi_{\rm out}=-1+1",r"\Phi_{\rm ext}=-1+1=0"],
           {("Φ",0):p1,("Φ",1):p2,("1",0):p1,("1",1):p2},(960,827))
    txt(c,"同一束电场线",(1112,165),27,E,b.lock)


def work(s,c,b):
    s.camera4(219,-.42*(1-b.orbit),.26*(1-b.orbit),b.lock,(949,432))
    source=-1.65*X
    ra=1.54
    u=b.move
    pos=source+ra*(1+u)*X
    end=pos+1.32*X/(1+u)**2
    s.charge(source,.235,Q)
    s.charge(pos,.115,Q)
    field(s,source,1.21,48)
    keyline(s,source,source+4.03*X)
    for slope in [-.33,.22]:
        keyline(s,source+X*.17,source+4*(X+slope*Y),.45)
    s.arrow(pos,end,STAR,.027)
    s.paint(c)
    a=s.project(source)
    A=s.project(source+ra*X)
    B=s.project(source+2*ra*X)
    p=s.project(pos);h=s.project(end)
    sources(c,a,p)
    eq(c,r"\vec F",h+[13,-42],42)
    v=np.array([0,101])
    for point,name in [(A,"A"),(B,"B")]:
        guide(c,point+[0,32],point+v,SKY,.64)
        eq(c,name,point+v+[0,46],42)
    guide(c,A+v,B+v,SKY,.76)
    arrow(c,A+v,p+v,WORK,1,4,18)
    marker(c,p+v,WORK,1,6)
    if b.u>0:
        txt(c,"位移",mix(A,p,.5)+v+[0,-32],27,WORK,fade(u,.38,.9))
    k=fade(b.t,b.why[0],b.why[0]+.95)*(1-b.form)
    eq(c,r"W_{AB}>0",(960,723),49,k)
    if b.t>b.why[1]:
        eq(c,r"\Delta W_{\rm p}=-W_{AB}",(960,822),50,
           fade(b.t,b.why[1],b.why[1]+1.05)*(1-b.form))
    seeds={"W":[A+v,p+v],"q":p,("U",0):A,("U",1):B}
    b.math(c,[r"\frac{W_{AB}}{q}",r"U_A-U_B=\frac{W_{AB}}{q}=\int_A^B\vec E\cdot d\vec l"],
           dict(seeds,E=[p,h],l=[A+v,p+v]),(960,786))
    txt(c,"电场力做正功，电位降低",(960,897),28,STAR,b.stage(1))


def potential(s,c,b):
    # 统一长度刻度。阴影按 E(x) ∝ x^-2 绘制，最右端以箭头表示向无穷远延伸。
    u=fade(b.u,.03,.37);v=fade(b.u,.58,.93)
    r=1+u+2*v
    chart=fade(b.t,b.why[3]-1.22,b.why[3]+.26)
    s.camera4(231,-.31*(1-b.orbit),.30*(1-b.orbit),b.lock,(940,412-64*chart))
    a=-1.86*X
    s.charge(a,.207,Q);s.charge(a+r*X,.09,Q)
    field(s,a,.88,37)
    for slope in [-.115,0,.115]:
        d=X+slope*Y
        keyline(s,a,a+d*4.62,.95 if not slope else .48)
    s.paint(c)
    A=s.project(a);P=s.project(a+r*X)
    eq(c,"Q",A+[0,-72],42)
    eq(c,"q",P+[0,-51],38)
    y=A[1]+147
    show=1-fade(chart,0,.5)
    if show:
        line(c,(A[0],y),(A[0]+4.04*231,y),R,.71*show,2)
        guide(c,P+[0,28],(P[0],y),R,b.lock*show)
        marker(c,(P[0],y),R,b.lock*show,8)
    for j,(dist,val) in enumerate([(1,"2"),(2,"1"),(4,r"\frac{1}{2}")]):
        x=s.project(a+dist*X)[0]
        line(c,(x,y-11),(x,y+11),R,b.lock*show,2.5)
        eq(c,"r="+str(dist),(x,y+40),39,b.lock*show,color=R)
        reveal=b.lock if j==0 else fade(b.u,.37,.42) if j==1 else fade(b.u,.93,.99)
        level(c,(x,y+157),"电位",val,STAR,reveal*show)
    chart=fade(chart,.54,1)
    if chart>0:
        x0=A[0];base_y=703
        right=1570
        arrow(c,(x0,base_y),(right+57,base_y),ASH,chart,2.3,14)
        arrow(c,(x0,base_y),(x0,472),ASH,chart,2.3,14)
        eq(c,"E",(x0-40,485),39,chart)
        eq(c,"x",(right+88,base_y),37,chart,color=R)
        eq(c,r"\infty",(right+3,base_y-37),40,chart)
        # 对数横轴会破坏面积关系，所以积分图使用独立的等距线性横轴。
        def curve(x):return np.array([x0+182*x/r,base_y-171*(r/x)**2])
        path(c,[curve(x) for x in np.linspace(r*.89,r*5.94,144)],E,chart,3.1)
        eq(c,r"E(x)=\frac{kQ}{x^2}",(x0+442,543),46,chart)
        z=fade(b.t,b.why[3]+.52,b.why[3]+2.5)
        if z>0:
            for j in range(21):
                left=r*(1+j*.235)
                right=left+.235*r
                aa=fade(z,.70*j/21,.70*j/21+.25)
                corners=[curve(left),curve(right),[curve(right)[0],base_y],[curve(left)[0],base_y]]
                face(c,corners,E,.40*aa)
                line(c,corners[0],corners[-1],STAR,.45*aa,1.35)
            txt(c,"从当前位置积到无穷远",(1262,628),27,STAR,z)
        guide(c,curve(r),[curve(r)[0],base_y+18],R,chart)
        eq(c,"r",(curve(r)[0],base_y+37),41,chart)
    eq(c,r"U(\infty)=0",(1112,172),47,fade(b.t,b.why[2],b.why[2]+.73))
    b.math(c,[r"U(r)=\int_r^\infty E(x)\,dx",
              r"U(r)=kQ\int_r^\infty\frac{dx}{x^2}=kQ\left[-\frac{1}{x}\right]_r^\infty",
              r"U(r)=\frac{kQ}{r}\ \propto\ \frac{1}{r}"],
           {"U":P,"r":(A[0]+182,703),"Q":A,"E":[A,P],"∫":(787,669),"x":(962,671)},(960,839))


def shells(s,c,b):
    split=fade(b.t,b.steps[0]-.37,b.steps[0]+1.28)
    across=fade(b.t,b.why[2],b.why[2]+2.21)
    f=b.move
    s.camera4(207-9*split,.55*(1-b.orbit),.26*(1-b.orbit),b.lock,(960-393*split,454+19*split))
    radius=.36
    angle=-1.06+1.39*f
    normal=X*cos(angle)+Y*sin(angle)
    tangent=Y*cos(angle)-X*sin(angle)
    p=normal*radius*(2+2*across)
    step=.69/(1+across)**2*(1+1.65*split)
    s.charge(O,.18,Q)
    for i in (1,2,4):
        s.shell(O,ONES*radius*i,STEEL,1 if i!=2 else 1.18)
    field(s,O,1.53,25)
    keyline(s,O,p)
    s.arrow(p,p+normal*step,E,.022)
    s.charge(p,.067,Q)
    s.paint(c)
    A=s.center
    P=s.project(p);H=s.project(p+normal*step)
    # 保留切向路径，并把直角标记锁定在空间中的切点。
    arc=[s.project(.72*(X*cos(x)+Y*sin(x))) for x in np.linspace(-1.06,angle,51)]
    path(c,arc,EDGE,.96,3.8)
    eq(c,"Q",A+[-53,-34],39)
    tt=s.project(p+tangent*.56)
    arrow(c,P,tt,JADE,b.lock*(1-across),4,16)
    n=normal[:2]*[1,-1];v=tangent[:2]*[1,-1]
    path(c,[P+26*n,P+26*(n+v),P+26*v],STAR,(1-across)*b.lock,2.2)
    eq(c,r"\vec E",H+[32,-18],40)
    eq(c,r"d\vec l",tt+[-5,-30],38,b.lock*(1-across),color=JADE)
    marker(c,arc[0],EDGE,b.lock,6)
    if not split:
        txt(c,"同心等位面",(488,192),28,SKY,b.lock)
    eq(c,r"\vec E\cdot d\vec l=0",(960,834),50,fade(b.u,.93,1)*(1-fade(across,.01,.30)))
    txt(c,"电位不变",(1435,441),29,STAR,fade(b.u,.92,1)*(1-across))
    txt(c,"向外走，电位降低",(960,841),29,STAR,fade(across,.56,.96)*(1-split))
    if split:
        grad=fade(b.t,b.steps[1],b.steps[1]+1.20)
        # 梯度与电场同量纲，使用等长、反向的箭头。
        L=P-(H-P)
        J=H
        arrow(c,P,L,R,grad,4,17)
        eq(c,r"\nabla U",L+[-45,37],41,grad,color=R)
        eq(c,r"dU=-\vec E\cdot d\vec l",(1344,361),52,1,b.write(0),{"E":[P,J],"U":P})
        eq(c,r"\vec E=-\nabla U",(1344,530),68,1,b.write(2),{"E":[P,J],"∇":[P,L],"U":P})
        txt(c,"电场垂直等位面，指向电位降低的一侧",(1330,669),28,STAR,b.write(2))


SCENES=[force,force,vectors,beam,projection,sphere,shell_change,outside,shell_change,work,potential,shells]


if __name__=="__main__":
    track(CACHE)
    render_pieces(range(len(SCENES)))
    finish()

