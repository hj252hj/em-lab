"""第二章·静电场 v8。沿用 v6 制作包里的 v5 场景、v4 光学和 Manim 相机。
同目录运行 python ch2_derivation_v8.py。帧率 30，声轨 24 kHz 采样定位。
物理模型采用孤立点电荷、真空、微扰可忽略的正试探电荷。
"""
import asyncio, json, shutil, subprocess, sys
from functools import lru_cache
from math import sin,cos,pi,sqrt
import numpy as np
import cairo
from PIL import ImageFont
import ch2_derivation_v4 as v
from ch2_derivation_v4 import (base,g,space,O,X,Y,Z,TAU,mix,span,fade,ink,face,line,
    dot,arrow,halo,path,guide,txt,marker,level,capsule,subtitle,STAR,E,Q,EDGE,JADE,
    R,PHI,MILK,NIGHT,STEEL,WORK,SR,FPS,FONT,ROOT)
NAME="ch2-derivation-v8"
CACHE=v.CACHE.with_name("ch2v8")
SKY="7DD3FC"; LILAC="C4B5FD"; GRAD="FF9AD3"; NOTE="CBD5E1"
v.CODES.update({"ε":NOTE,"ϵ":NOTE,"∇":GRAD})
base.art.font=lru_cache(None)(lambda kind,sz:ImageFont.truetype(str(CACHE/FONT),sz))

# 题目，独立观察秒数，解说。以音频采样点标定动作，所有切点落在整帧上。
LESSONS=[
    ["库仑力",3.5,[["两个正电荷离得更远，推力会怎么变？",0.33],["距离加倍，推力从四份降到一份。",1.42],["源电荷加倍，力也加倍。",1.56],["试探电荷加倍，力再翻倍。",0.65],["把右边换成等量的负电荷。",0.48],["看，力的大小没变，方向却反了。",0.46],["算力的大小，电荷量的乘积要取绝对值。",0.52],["实验表明，力和距离的平方成反比。",0.61],["最后乘上由实验确定的比例常数。",0.35],["记住这里的四倍圆周率，算球面通量时会用到。",1.38]]],
    ["电场强度",3.5,[["换一颗电量加倍的试探电荷，场会变吗？",0.33],["同一点，推力从一份变两份。",0.33],["每单位电荷受的力却没变。",0.83],["这个比值就叫电场强度。",2.05],["约掉试探电荷量，只剩场源和距离。",1.05],["拿走试探电荷，场还在。",2.1]]],
    ["场强叠加",4.15,[["两颗电荷一起作用，合场强指向哪儿？",0.33],["两个场源一样远。",0.33],["左边电量是三倍，场强就是三份。",0.33],["下面电量是四倍，场强就是四份。",0.33],["就在这两支箭头所在的平面合成。",0.33],["留住原箭头，复制第二支。",0.33],["把副本平移到第一支的末端。",0.57],["从共同起点连到终点，就是合场强。",0.86],["两支箭头垂直，合起来有五份。",2.07]]],
    ["一束电场线",4,[["距离加倍，同样大的一格里还剩几根线？",0.33],["把两个截面按同一比例展开。",0.33],["约定每根线代表相同的一小份通量。",0.33],["如果每根线只代表原来的一半呢？",4.2],["线数翻倍，这一束的通量没变。",0.96],["换回原来的画法，看近处这一格。",0.35],["四根线，都穿过它。",0.55],["距离加倍，原来的一格铺开成四格。",0.33],["每格只穿一根，场强只剩四分之一。",0.33],["在正对电场的小面上，场强乘面积就给出通量。",0.67],["场强减到四分之一，面积变成四倍。",0.55],["两者相乘，这一束的通量不变。",1.76]]],
    ["面元投影",3.6,[["只把这块小面倾斜，通量会变吗？",0.33],["沿电场方向看。",0.61],["原来的四格，投影只占两格。",0.33],["回到侧面，看法线。",0.44],["它和电场夹六十度，投影正好减半。",1.28],["转到九十度，通量就变成零。",0.88],["给这块小面一个方向，就沿着法线。",1.7],["场强乘投影面积，得到这一小块的通量。",1.2],["两个矢量的大小相乘，再乘夹角的余弦。",0.33],["这个运算，叫点乘。",1.94]]],
    ["球面通量",3.9,[["整个球面的通量，怎么从一小块算出来？",0.33],["球面各处离中心的电荷一样远。",0.33],["所以各处场强一样大。",0.33],["电场沿外法线，夹角为零。",0.33],["把每一小块的通量加起来。",0.85],["提出相同的场强，剩下的就是球面积。",1.09],["代入点电荷的场强。",0.45],["四倍圆周率和半径的平方，正好都能约掉。",0.33],["只剩电荷量除以真空介电常数。",0.33],["我们把这个电荷的总通量记作一份。",1.25]]],
    ["曲面变形",4.15,[["把球面拉长压扁，总通量会变吗？",0.33],["固定这束线，只改倾角。",0.33],["面变大，正投影不变。",0.33],["再让交点移到两倍远。",0.33],["投影面积变为四倍，场强剩四分之一。",0.33],["两者相乘，这一束的通量没变。",1.32],["每束都不变，整个面的总通量也不变。",1.73]]],
    ["凹面剖切",4.18,[["同一条线穿过三次，会多算吗？",0.33],["沿这条线，过电荷做一个剖面。",0.33],["转正，看三个交点。",0.33],["第一次穿出，记正。",0.33],["接着穿入记负，再穿出记正。",0.33],["一进一出抵消，净穿出一次。",0.52],["这里假定点电荷不在积分曲面上。",1.49]]],
    ["面外电荷",4.46,[["电荷放在面外，它给这个面贡献多少通量？",0.33],["两处法线都朝外。",0.33],["穿入这边，电场逆着外法线，记负。",0.33],["穿出那边，电场顺着外法线，记正。",0.33],["近处场强大，穿过的面积小。",0.33],["远处场强小，穿过的面积大。",0.33],["同一束线，进出的通量大小相等。",0.49],["正负抵消，净通量为零。",0.33],["球里面仍然有电场。",0.33],["只是穿进去多少，就穿出来多少。",1.54]]],
    ["高斯定律",3.55,[["面内再添一个正电荷呢？",0.33],["一颗一份，两颗两份。",0.33],["再加一颗等量负电荷。",0.33],["有些线止于负电荷，净穿出一份。",0.33],["面外这颗电荷的贡献，仍然一进一出。",0.49],["面内带符号相加，得到净电荷。",1.16],["积分符号上的圈，提醒我们要加遍整个闭合面。",0.33],["结果等于面内净电荷除以真空介电常数。",0.33],["这就是高斯定律。",2.24]]],
    ["电场力做功",3.7,[["正电荷顺着电场走，电位怎么变？",0.33],["力顺着位移，做正功。",0.33],["做多少功，电势能就减少多少。",0.66],["每单位电荷的电势能，叫作电位。",0.33],["所以沿着电场走，电位降低。",0.33],["力在变，把路程切成小段。",0.33],["每段用力乘距离，估算做功。",0.57],["继续细分，用力点乘微小位移。",0.62],["再除以电荷量，就只剩电场和位移。",0.7],["逐段相加，得到起点比终点高出的电位。",0.56],["看右边，减少的能量就是电场力做的功。",1.81]]],
    ["从路程到面积",3.7,[["终点一直往远处移，怎样求出起点的电位？",0.33],["看终点，越往外，场强箭头越短。",0.33],["对这颗孤立电荷，我们选无穷远处作零电位。",0.33],["零点可以选，换个零点，电位差也不变。",0.33],["现在只剩起点的电位。",0.61],["沿半径向外，位移和电场同向。",0.33],["所以每一小段，只要用场强乘这段距离。",0.43],["把距离尺移下来。",0.33],["转动场强箭头，量出曲线的高度。",0.46],["近处高四份。",0.44],["两倍远，高一份。",0.45],["四倍远，只高四分之一份。",0.33],["把各处的高度连成曲线。",0.33],["从射线上取一小段，落到横轴上就是宽度。",0.53],["宽乘高，这块面积近似给出单位电荷的做功。",0.33],["小段越细，估算就越准。",0.55],["从起点一直积到无穷远，就是这里的电位。",2.2]]],
    ["点电荷的电位",3.88,[["距离加倍，电位也会只剩四分之一吗？",0.33],["把原来的面积横向拉到两倍。",0.33],["对应的高度缩到四分之一。",0.52],["两倍乘四分之一，面积正好减半。",1.2],["再用积分验算，把常量提出来。",0.33],["剩下的是距离平方的倒数。",0.33],["它的原函数，是负的距离倒数。",0.62],["代入无穷远，第一项是零。",0.59],["再减去起点的值，两个负号抵消。",0.79],["所以，电位和距离成反比。",0.57],["这里约定，两份图上面积，算一份电位。",0.87],["距离一，电位两份。",1.67],["距离二，电位一份。",1.65],["距离四，电位半份。",2.29]]],
    ["等位面与电场",3.88,[["沿同一个球面走，电场力会做功吗？",0.33],["半径没变，电位也没变。",0.33],["电位相同的点连成的面，叫等位面。",0.33],["位移垂直电场，做功为零。",1.69],["同样降低半份电位，哪里走的距离最短？",2.47],["再添一层，让相邻两层都相差半份电位。",0.6],["把半径上的三段距离取下来。",1.2],["最里面只用走三分之一。",0.33],["中间走三分之二。",0.33],["最外面要走两格。",0.33],["同样的电位降，路越短，平均场强越大。",0.6],["想知道一个点的场强，就把测量间隔缩小。",1.25],["间隔趋近于零，得到的就是这点的场强大小。",1.02],["在同一点，换个方向试试。",0.69],["沿半径向外，电位降低。",1.48],["沿等位面走，电位不变。",1.53],["向内，电位升高。",0.33],["上升最快的方向，就是梯度的方向。",0.33],["它的大小，告诉我们电位上升得多快。",0.33],["沿任意方向走一小步，用梯度点乘位移。",0.76],["电场力做正功，电位就降低，所以这里有个负号。",0.52],["按刚才的做功关系，电位变化还可以这样写。",1.2],["对每个方向都成立，电场就是电位的负梯度。",0.55],["它垂直等位面，指向低电位。",2.87]]]
]

def track():
    CACHE.mkdir(exist_ok=True,parents=True)
    # “荷除”连读易错，用语音逗号保留“荷”的四声。
    def spoken(line):return line.replace("净电荷除以","净电荷，除以")
    speech=[spoken(line) for _,_,cues in LESSONS for line,_ in cues]
    assert base.VOICE=="zh-CN-XiaoxiaoNeural"
    for f in [FONT]+[line+".mp3" for line in speech]:
        for name in ("ch2v5","ch2v4"):
            other=CACHE.with_name(name)/f
            if not (CACHE/f).exists() and other.exists():shutil.copyfile(other,CACHE/f)
    if not (CACHE/FONT).exists():
        v.urllib.request.urlretrieve("https://raw.githubusercontent.com/adobe-fonts/source-han-sans/release/OTF/SimplifiedChinese/"+FONT,CACHE/FONT)
    old=v.LESSONS
    v.LESSONS=[("",speech[0],0,list(dict.fromkeys(speech[1:])),[])]
    try:asyncio.run(v.voices(CACHE))
    finally:v.LESSONS=old
    audio=[];cues=[];script=["静电场　｜　第二章公式的由来　v8　　晓晓"];story=[]
    n=0
    def wait(t):
        nonlocal n
        samples=round(t*SR)
        audio.append(np.zeros(samples,np.float32))
        n+=samples
    for i,(name,d,lines) in enumerate(LESSONS):
        start=n/SR
        script.extend(["",f"{i+1:02}　{name}",""])
        wait([.40,.69,1.4,2.48,2.1,2.14,1.44,1.92,2.44,1.84,1.62,1.8,.52,4.8][i])
        times=[];ends=[]
        for j,(sentence,pause) in enumerate(lines):
            x=base.speech(CACHE,spoken(sentence))
            # 仅在该录音的句中静音内收短停顿，保留已渲染的镜头时长。
            if spoken(sentence)!=sentence and len(x)==96767 and np.max(abs(x[49200:51600]))<.008:
                x=np.concatenate([x[:49200],x[51327:]])
            x*=min(.096/np.sqrt(np.mean(x*x)),.83/max(abs(x)))
            a=n/SR
            audio.append(x);n+=len(x)
            cues.append((a,n/SR+.09,sentence))
            times.append(a-start);ends.append(n/SR-start)
            script.append(base.stamp(a)+"　"+sentence)
            if not j and d:
                wait(2.48)
                begin=n/SR-start
                wait(d+2.1)
            else:wait(pause)
        wait(((-n)%(SR//FPS))/SR)
        if not d:begin=times[0]
        story.append(dict(i=i,start=start,begin=begin,end=begin+d,m=times,ends=ends,dur=n/SR-start))
        print(i,name,round(start,2),round(n/SR-start,2),[round(t,1) for t in times],flush=True)
    print("总时长",n/SR)
    base.sf.write(CACHE/"voice.wav",np.concatenate(audio),SR)
    (CACHE/"timing.json").write_text(json.dumps([story,cues],ensure_ascii=False),encoding="utf8")
    (CACHE/(NAME+".srt")).write_text("\n".join(f"{i}\n{base.stamp(a)} --> {base.stamp(b)}\n{s}\n" for i,(a,b,s) in enumerate(cues,1)),encoding="utf8")
    (CACHE/(NAME+"-narration.txt")).write_text("\n".join(script)+"\n",encoding="utf-8-sig")


# 约 58 mm 全画幅等效焦距。深凹面为椭球各截圆的连续下移，剖面也使用此参数化。
space.F=3080.
ONES=np.ones(3)
def notch(x):
    return 1.55*np.exp(-((x-1.25)/.47)**2)

class Camera(v.Optics):
    def __init__(self):
        vert,frag=space.VERT,v.FRAG
        space.VERT=vert.replace("in vec3 vertex;","uniform vec2 sculpt;\nin vec3 vertex;").replace(
            "world=p+q*vertex; n=vertex/q;", """world=p+q*vertex; n=vertex/q;
            float f=(world.x-1.25)/.47, notch=1.55*sculpt.x*exp(-f*f);
            world.y-=notch;
            n.x-=n.y*2.*notch*f/.47;
            world.x+=world.y*sculpt.y;
            n.y-=n.x*sculpt.y;""")
        v.FRAG=frag.replace("out vec4 color;","uniform vec3 sliceMode;\nout vec4 color;").replace(
            "float plus=min","float plus=min").replace("c=mix(c,CREAM", "c=mix(c,CREAM").replace(
            "vec2 u=abs(N.xy);","""bool minus=c.b>c.r;
            if(minus)c=mix(vec3(.08,.25,.52),vec3(.56,.85,1.),light*.80+.32*pow(spec,15.));
            vec2 u=abs(N.xy);""").replace("c=mix(c,vec3(1.0000000,0.9529412", "if(minus)plus=max(u.y-.068,u.x-.35);c=mix(c,vec3(1.0000000,0.9529412").replace(
            "vec3 b=normalize(local);","""vec3 b=normalize(local);
            if(sliceMode.x>0. && b.z>1.-sliceMode.x)discard;
            float ang=mod(atan(b.z,b.x)+6.283185,6.283185);
            if(ang>sliceMode.y*6.283186)discard;
            if(b.z>0. && b.y<0. && b.z>1.-sliceMode.z)discard;""").replace(
            ".115+.28*grid+rim*.63+shine+wave*.075",".108+.33*grid+rim*.74+shine*.76+wave*.026").replace(
            v.rgb(v.SKY),v.rgb(SKY)).replace(".90+.10*max(0.,d)",".80+.24*max(0.,d)").replace(
            "if(material==3.)","if(material==0.)c+=.17*pow(spec,12.);if(material==3.)")
        assert "if(minus)plus" in v.FRAG
        try:super().__init__()
        finally:space.VERT,v.FRAG=vert,frag
        self.params=None

    def cam(self,x=960,y=422,zoom=248,yaw=0,pitch=0,lock=1,notch=0,tilt=0,clip=0,sweep=1,openq=0):
        self.camera4(zoom,yaw,pitch,lock,(x,y))
        params=(notch,tilt,clip,sweep,openq)
        if self.params!=params:self.last=None
        self.params=params
        self.p["sculpt"]=(notch,tilt)
        self.p["sliceMode"]=(clip,sweep,openq)

    def vec(self,p,q,col=E,a=1,width=3.35):
        if np.linalg.norm(q-p)<.005:return
        self.arrow(p,q,col,width/self.zoom,a)

    def ray(self,p,q,a=.87,width=1.46):
        d=q-p
        leng=np.linalg.norm(d)*self.zoom
        if leng<5 or a<.001:return
        h=q-d*min(.3,18/leng)
        self.rod(p,h,width/self.zoom,E,a)
        self.rod(h,q,4.4*width/self.zoom,E,a,0)

    def aura(self,p=O,size=1.07,a=1,n=32):
        for j in range(n):
            h=2*(j+.5)/n-1
            phi=j*2.399963+.36
            d=np.array([sqrt(1-h*h)*cos(phi),h,sqrt(1-h*h)*sin(phi)])
            if d[0]>.02 and abs(h)<.27: continue
            back=self.view[2]@d
            self.ray(p,p+size*d,a*(.45 if back>.05 else .18),1.03 if back>.05 else .77)
    def frame5(self,c):
        self.paint(c)

@lru_cache(1)
def studio():return Camera()

def pt(x,y):return np.array([x,y],float)
def norm(a):return a/np.linalg.norm(a)
def shine(c,p,col,a=1,size=7):
    if a<=0:return
    halo(c,p,size*3.8,col,.3*a)
    marker(c,p,col,a,size)

def eq(c,src,p,size=54,a=1,u=1,links=None,color=None,mark=0):
    """先从模型提取实物对应的符号，按次序落到固定基线。"""
    if a<.002 or u<=0:return
    w,items=v.typeset(src,size)
    assert p[0]-w/2>12 and p[0]+w/2<1908,(src,p,w)
    if u>=1 or not links:
        v.eq(c,src,p,size,a,u,color=color,mark=mark)
        return
    seen=set();fly={}
    for j,(key,L,*_) in enumerate(items):
        if key in links and key not in seen and key==L:
            fly[j]=links[key];seen.add(key)
    for j,(key,L,x,y,curve,box) in enumerate(items):
        tx,ty=x+p[0],y+p[1]
        f=fade(u,.36+.41*(.5+x/w),.58+.41*(.5+x/w))
        if j in fly:
            start=.58*list(fly).index(j)/max(1,len(fly)-1)
            k=fade(u,start,start+.40)
            dest=pt(tx+(box[0]+box[2])/2,ty+(box[1]+box[3])/2)
            z=mix(np.asarray(fly[j]),dest,k)
            z[1]-=31*sin(pi*k)
            tx,ty=z-dest+[tx,ty]
            f=fade(k,0,.23)
            halo(c,z,46,v.formula_color(key),sin(k*pi)*.19*a)
        if f<=0:continue
        c.save();c.translate(tx,ty);c.append_path(curve)
        ink(c,color or v.formula_color(key),a*f);c.fill();c.restore()

def scale_r(c,x,y,z,a=1,label=""):
    if a<=0:return
    line(c,(x,y),(z,y),R,a,3.3)
    for x1 in (x,z):line(c,(x1,y-10),(x1,y+10),LILAC,a,3)
    if label:eq(c,label,((x+z)/2,y+45),45,a,color=LILAC)

def board(c,x,y,w,h,a):
    if a<=0:return
    c.new_sub_path()
    for dx,dy,j in [(w-25,25,0),(w-25,h-25,1),(25,h-25,2),(25,25,3)]:
        c.arc(x+dx,y+dy,25,(j-1)*pi/2,j*pi/2)
    c.close_path();ink(c,"11192B",.87*a);c.fill_preserve()
    ink(c,SKY,.19*a);c.set_line_width(1.5);c.stroke()

def value(c,p,kind,num,col,a=1):
    if a<.002:return
    if col==PHI:
        capsule(c,p,196,118,NIGHT,.85*a)
        halo(c,p,127,PHI,.12*a)
    level(c,p,kind,num,col,a)

class Cue:
    def __init__(self,data,t):
        self.__dict__.update(data)
        self.t=t
        self.mov=fade(t,self.begin,self.end)
        self.inp=fade(t,0,self.m[0]+.2)
        self.out=fade(t,self.dur-.62,self.dur-.03)
    def f(self,i,d=1.1,delay=0):
        return fade(self.t,self.m[i]+delay,self.m[i]+delay+d)
    def between(self,i,j):
        return fade(self.t,self.m[i],self.m[j]-.22)
    def pulse(self,j):
        return span(self.t,self.m[j],self.m[j+1] if j+1<len(self.m) else self.dur,.6)
    def math(self,c,j,src,links=None,p=(960,822),size=60,until=None,d=1.72,mark=0,delay=0):
        a=(1-self.out)
        if until is not None:a*=1-fade(self.t,self.m[until]-.29,self.m[until]+.05)
        eq(c,src,p,size,a,self.f(j,d,delay),links,mark=mark)

def draw(c,t,data,duration):
    info,lines=data
    b=Cue(info,t)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    SCENES[b.i](studio(),c,b)
    i=b.i
    txt(c,"静电场",(102,72),27,NOTE,.94,0)
    line(c,(210,59),(210,85),SKY,.5,1.6)
    txt(c,("库仑定律与电场强度" if i<3 else "电通量与高斯定律" if i<10 else "电位"),(236,72),27,MILK,.92,0)
    txt(c,LESSONS[i][0],(1816,72),29,STAR,1,1)
    for j in range(len(LESSONS)):
        x=668+42*j
        line(c,(x,72),(x+30,72),E if j==i else SKY,1 if j==i else .55 if j<i else .19,3 if j==i else 2)
    for start,stop,st in lines:
        if start<=t<=stop:subtitle(c,st,span(t,start,stop,.075))
    op=1-fade(t,0,.45) if i==0 else b.out if i==len(LESSONS)-1 else 0
    if op>0:ink(c,NIGHT,op);c.paint()

def render(indices):
    story,cues=json.loads((CACHE/"timing.json").read_text(encoding="utf8"))
    base.draw=draw
    for i in indices:
        info=story[i];start=info["start"]
        lines=[(a-start,b-start,s) for a,b,s in cues if start<a<start+info["dur"]]
        dest=f"take{i:02}"
        seconds=round(FPS*info["dur"])/FPS-1e-8
        print("渲染",dest,LESSONS[i][0],seconds,flush=True)
        with base.tempconfig({"media_dir":str(CACHE/dest),"pixel_width":1920,"pixel_height":1080,
              "frame_rate":FPS,"disable_caching":True,"renderer":"cairo","output_file":dest,
              "progress_bar":"none","verbosity":"ERROR"}):
            scene=base.Electrostatics((info,lines),seconds)
            scene.render()
            v.Path(scene.renderer.file_writer.movie_file_path).replace(CACHE/(dest+".mp4"))
        print("已完成",dest,flush=True)

def finish():
    v.CACHE,v.NAME,v.LESSONS=CACHE,NAME,LESSONS
    v.finish()


SCENES=[]
def force(s,c,b):
    field=b.i==1
    t=b.t
    swap=0;reverse=False;vis=1
    if field:
        a=b.inp; orbit=0
        dist=2; src=1
        test=1+b.mov
        gone=b.f(5,1.55)
    else:
        a=0;orbit=1-fade(t,.2,b.begin-.68)
        dist=1+b.mov
        src=1+b.f(2,1.1,-1.28)-b.out
        test=1+b.f(3,1.18,-1.39)-b.out
        swap=b.f(4,1.42,.27)*(1-b.out)
        reverse=swap>=.5;vis=abs(1-2*swap)
        gone=0
    s.cam(550,419,264,-.30*orbit,.14*orbit,1-orbit)
    P=dist*X
    force_len=4*src*test/dist**2
    s.aura(size=1.1)
    for i,j in g.CELLS:s.ray(O,3*X+.86*i*Y+.63*j*Z,.36,1.24)
    s.charge(O,.203*src**(1/3),Q)
    s.charge(P,.098*test**(1/3)*(1-gone)*vis,'71B5F4' if reverse else Q)
    off=.32*a*(1-gone)*Y
    end=P+X*.32*force_len*(1-2*swap)
    s.vec(P,end,STAR,1-gone,5.8)
    s.vec(P+off,P+off+.32*X,E,a,3.5)
    s.paint(c)
    A,B,H=map(s.project,(O,P,end))
    if field:eq(c,"2q" if test>=1.99 else "q",B+[-58,-43],41,1-gone)
    if not field:
        eq(c,"2Q" if src>=1.99 else "Q",A+[0,-82],44)
        eq(c,'-2q' if reverse else '2q' if test>=1.99 else 'q',B+[0,-61],42,vis,color=SKY if reverse else Q)
        txt(c,'异号相吸' if reverse else '同号相斥',(1334,277),31,STAR,vis*(1-orbit)*(1-b.out))
        txt(c,"源电荷",A+[0,-133],27,NOTE,1-b.mov)
        txt(c,"试探电荷",B+[0,-115],27,NOTE,1-b.mov)
    if field:
        k=s.project(P+off)
        guide(c,B,k,NOTE,.43*(1-gone))
        eq(c,r"\vec E",k+[119,-15],44,a)
        txt(c,"场强  1 份",(1410,238),32,E,a)
        shine(c,B,E,gone)
        eq(c,"P",B+[0,40],39,gone)
        eq(c,"Q",A+[0,-82],44,1)
    eq(c,r"\vec F",H+[27,35 if field else -40],43,(1-gone)*vis)
    st=dist in (1,2) and test in (1,2) and src in (1,2)
    if st:
        value(c,(1590,420),"力的大小" if not field else "推力",str(round(force_len)),STAR,(1-gone)*(1-orbit))
    scale_r(c,A[0],679,B[0],(1-orbit)*(1-b.out if field else 1),"r="+str(int(dist)) if dist in (1,2) else "")
    bar=pt(B[0],552)
    show=(b.mov if not field else 1)*(1-gone)
    guide(c,bar,bar+[338,0],NOTE,show*.78)
    for j in range(5):
        x=bar+[84.48*j,0]
        line(c,x-[0,9],x+[0,9],NOTE,show*.85,2.1)
    line(c,bar,bar+[84.48*force_len,0],STAR,show,5)
    if not field:
        txt(c,"原力  4 份",bar+[-100,0],27,NOTE,show*(1-b.f(2)))
        pulse=b.pulse(1)
        if pulse:
            for j in range(4):
                u=fade(t,b.m[1]+.22*j,b.m[1]+.65+.22*j)*(1-fade(t,b.m[1]+1.3,b.m[1]+2.35) if j else 1)
                line(c,bar+[84.48*j,0],bar+[84.48*(j+1),0],STAR,u*pulse,8)
        links={"F":H,"Q":A,"q":B,"r":pt((A[0]+B[0])/2,707)}
        b.math(c,6,r"F\propto |Qq|",links,until=7)
        b.math(c,7,r"F\propto\frac{|Qq|}{r^2}",links,until=8)
        b.math(c,8,r"F=k\,\frac{|Qq|}{r^2}\qquad k=\frac{1}{4\pi\varepsilon_0}",links,size=61)
    else:
        links={"E":k,"F":H,"q":B,"Q":A,"r":pt(814,679)}
        b.math(c,2,r"\frac{2F}{2q}=\frac{F}{q}",links,until=3)
        b.math(c,3,r"\vec E=\frac{\vec F}{q}",links,until=4)
        b.math(c,4,r"E=\frac{kQq}{r^2q}=\frac{kQ}{r^2}",links)
        txt(c,"同一点",(854,260),28,NOTE,b.pulse(1))
SCENES.extend([force,force])

def vectors(s,c,b):
    enter=fade(b.t,0,2.75)
    angle=sin(pi*enter)
    turn=b.f(4,1.65)
    k=b.mov
    second=fade(k,.04,.43)
    s.cam(550+118*enter,419+60*enter,264-120*enter,-.35*angle-.21*enter*(1-turn),
          .27*angle+.18*enter*(1-turn),1-.85*angle-.7*enter*(1-turn))
    P=2*X;B=P-2*Y
    s.aura(size=1.1-.30*enter)
    s.aura(B,.79,second,24)
    s.charge(O,.203+.032*enter,Q);s.charge(B,.25*second,Q)
    s.ray(O,P,.85*enter)
    s.ray(B,P,second*.9)
    H=P+X*(.32+.91*enter)
    V=P+1.64*Y
    C=H+1.64*Y
    shift=b.f(6,2.14,.12);diag=b.f(7,2.02);copy=b.f(5,1.53)
    s.vec(P,H,E,1-.45*diag,3.75)
    s.vec(P,V,E,fade(k,.34,.96)*(1-.68*shift),3.75)
    D=mix(P,H,shift)
    if copy:s.vec(D,D+1.64*Y,STAR,(1-.5*diag)*copy,3.3)
    s.vec(P,mix(P,C,diag),E,1,4.9)
    s.paint(c)
    A,D0,p,h,l,z=map(s.project,(O,B,P,H,V,C))
    for j in range(-5,6):
        for U,W in [(X,Y),(Y,X)]:
            line(c,s.project(P+.42*j*U-2.18*W),s.project(P+.42*j*U+2.18*W),SKY,.14*turn*(1-b.out),1.25)
    guide(c,l,z,E,.68*shift)
    shine(c,p,STAR,1,7)
    eq(c,"P",p+[-30,32],36)
    eq(c,"3Q",A+[-88,0],45,enter)
    eq(c,"4Q",D0+[-91,0],45,second)
    for j,r in enumerate([A,D0]):
        off=pt(0,-179) if not j else pt(169,0)
        u=b.f(1,.89,j*.55)*(1-turn)
        line(c,r+off,p+off,R,u,2.6)
        for r0 in [r,p]:
            line(c,r0+off-off*.062,r0+off+off*.062,R,u,2.6)
        eq(c,"r=2",mix(r,p,.5)+1.26*off,38,u,color=LILAC)
    eq(c,r"E_1=3",mix(p,h,.5)+[0,47],42,b.f(2,.6))
    eq(c,r"E_2=4",mix(p,l,.5)+[-88,0],42,b.f(3,.6))
    if copy:
        path(c,[h+[-24,0],h+[-24,-24],h+[0,-24]],NOTE,shift,2.2)
        txt(c,"副本",mix(l,z,shift)+[61,-34],27,STAR,copy*(1-diag))
    if diag:
        shine(c,z,E,diag)
        eq(c,r"\vec E",mix(p,z,.62)+[-45,-25],45,diag)
    txt(c,"在两支箭头所在的平面合成",(960,854),29,SKY,turn*(1-b.f(5)))
    b.math(c,7,r"\vec E=\vec E_1+\vec E_2",{"E":z},(1447,389),62,delay=1.3)
    b.math(c,8,r"E=\sqrt{3^2+4^2}=5",{"3":h,"4":l},(1458,512),64)
SCENES.append(vectors)


H=.355
def window(s,u,v,r=1):return s.project(r*(X+H*(u*Z+v*Y)))
def cone_model(s,c,r,vis=1,fade_near=1,grid=0,keep=1):
    s.charge(O,.235-.112*vis,Q);s.aura(size=.61,a=.7)
    for i,j in g.CELLS:
        d=X+H*(i*Z+j*Y)
        s.rod(O,r*d,1.08/s.zoom,EDGE,.50*vis)
        a=.96 if (s.view[2]@(i*Z+j*Y)>0) else .57
        s.ray(O,(r+.22)*(X+H/2*(i*Z+j*Y)),a*vis,1.65)
    s.paint(c)
    A=s.center
    outline=g.corners(lambda u,v:window(s,u,v,r))
    for j in range(4):face(c,[A,outline[j],outline[(j+1)%4]],E,.033*vis)
    if r>1:
        v.cell(c,lambda x,y:window(s,x,y,r),vis*keep,grid)
    v.cell(c,lambda x,y:window(s,x,y),fade_near)
    eq(c,"Q",A+[0,88],44,vis)

def beam(s,c,b):
    t=b.t; enter=fade(t,.58,2.75)
    flat=b.f(1,1.53)*(1-fade(t,b.dur-2.15,b.dur-.15))
    u=b.mov;r=1+u
    k=fade(u,.28,1)
    s.cam(668-182*enter,479-55*enter,144+266*enter,-.69*enter-.13*k,.24*enter-.14*k,1-enter+.42*k)
    if enter<1:
        s.charge(2*X-2*Y,.25*(1-fade(t,0,1.13)),Q)
        retire=1-fade(t,0,1.21)
        s.vec(2*X,2*X+(1.23*X+1.64*Y)*retire,E,retire,4.9)
        s.ray(O,2*X,1-enter)
    cone_model(s,c,r,enter,(1-.43*k)*enter,fade(u,.72,1),fade(u,0,.23))
    if flat:
        ink(c,NIGHT,.77*flat);c.paint()
        for idx,rr in enumerate([1,2]):
            x0=561+793*idx
            def place(i,j):
                return mix(window(s,i,j,rr),pt(x0+rr*125*i,422-rr*125*j),flat)
            split=b.f(4,1.47,-1.68)*(1-b.f(5,1.48))
            v.glass(c,g.corners(place),flat)
            if idx:
                for d in (-1,1):line(c,place(d,0),place(-d,0),EDGE,flat,1.5)
                line(c,place(0,-1),place(0,1),EDGE,flat,2)
            else:face(c,g.corners(place),EDGE,.17*b.pulse(6))
            for n,(u0,v0) in enumerate(g.CELLS):
                if idx:
                    a=span(t,b.m[7]+.55*n,b.m[7]+.55*n+1,.32)
                    face(c,g.corners(lambda x,y:place((u0+x)/2,(v0+y)/2)),EDGE,.25*a)
                mid=place(u0/2,v0/2)
                marker(c,mid-[20*split,0],E,flat,12-2*split)
                if split:marker(c,mid+[20*split,0],E,flat*split,10)
            eq(c,f"r={rr}",(x0,134),42,flat,color=LILAC)
            txt(c,"4 格   每格 1 根" if idx else "1 格   共 4 根",(x0,723),31,EDGE,flat*b.f(6+idx,.43))
        txt(c,"同一比例展开",(913,330),28,NOTE,flat)
        arrow(c,(758,410),(1031,410),LILAC,flat,3.2,17)
        eq(c,r"\frac{E_2}{E_1}=\frac{1}{4}",(902,510),54,flat,b.f(8,1.27))
        txt(c,"每根线代表等量通量",(960,824),32,NOTE,b.f(2,.74)*(1-b.f(4,.46,-1.68)))
        eq(c,r"8\times\frac{1}{2}\Delta\Phi=4\,\Delta\Phi",(960,822),54,split,b.f(4,1.1))
    if 0<r-1 or enter>0:
        u0=s.project(O);u1=s.project(r*X)
        scale_r(c,u0[0],788,u1[0],(1-b.f(1,.85))*enter,"r=1" if u==0 else "r=2" if u==1 else "")
    links={"S":pt(1354,667),"E":pt(900,501),"Φ":pt(558,560)}
    b.math(c,9,r"\Delta\Phi\approx E\,\Delta S",links,(960,833),62,until=10)
    b.math(c,10,r"\frac{\Delta\Phi_2}{\Delta\Phi_1}=\frac{1}{4}\times4=1",links,(960,840),62)

def projection(s,c,b):
    t=b.t; enter=fade(t,0,2.27)
    front=b.f(1,1.72)-b.f(3,1.78)
    ninety=b.f(5,1.05,-1.16)-b.f(6,1.12,-.66)
    theta=pi/3*b.mov+pi/6*ninety
    co=cos(theta);sn=sin(theta)
    yaw=-.82+.27*enter-(pi/2-.55)*front
    s.cam(486-118*enter+592*front,424,410+174*enter+88*front,yaw,.1+.025*enter-.125*front,.42+.58*enter)
    n=co*X+sn*Y; side=co*Y-sn*X; P=X;V=2.21*X
    def plate(i,j):return P+H*(i*Z+j*side)
    def shade(i,j):return V+H*(i*Z+j*co*Y)
    def basis(i,j):return V+H*(i*Z+j*Y)
    if enter<1:
        s.charge(O,.123*(1-enter),Q);s.aura(size=.61,a=.7*(1-enter))
    for i,j in g.CELLS:
        p=X+.5*H*(i*Z+j*Y)
        s.ray(mix(O,p-.88*X,enter),mix(2.22*p,p+1.72*X,enter),(.7-.33*enter)*(1-front),1.3)
    s.vec(P-.84*X,P-.025*X,E,enter*(1-front),2)
    s.vec(P,P+.77*X,E,enter*(1-front),4.5)
    s.vec(P,P+.45*n,JADE,(1-front)*b.mov,3.85)
    s.paint(c)
    A=g.corners(lambda i,j:s.project(plate(i,j)))
    B=g.corners(lambda i,j:s.project(shade(i,j)))
    F=g.corners(lambda i,j:s.project(basis(i,j)))
    if enter<1:v.cell(c,lambda i,j:window(s,i,j,2),1-enter,1)
    for i in range(4):
        guide(c,F[i],F[(i+1)%4],NOTE,enter*.76)
        guide(c,A[i],B[i],SKY,.65*enter*(1-front))
    face(c,B,SKY,.14*enter)
    path(c,B,SKY,.8*enter,2.3,True)
    v.glass(c,A)
    for h in [-.5,0,.5]:
        line(c,s.project(plate(-1,h)),s.project(plate(1,h)),EDGE,.48*enter,1.7)
        line(c,s.project(basis(-1,h)),s.project(basis(1,h)),SKY,enter*.38,1.6)
    if front:
        for j in [-.5,.5]:txt(c,"覆盖",(960,424+62*j),27,EDGE,fade(front,.94,1))
        txt(c,"沿场线看",(483,352),32,NOTE,front)
        txt(c,"4 格 → 2 格",(1465,433),40,STAR,front)
    alpha=(1-front)*enter
    p=s.project(P);h=s.project(P+.77*X);k=s.project(P+.45*n)
    txt(c,"实际面元",(613,148),30,JADE,alpha)
    txt(c,"垂直投影",(1366,149),30,SKY,alpha)
    txt(c,"小范围内近似匀强场",(363,738),25,NOTE,alpha*(1-b.f(5)))
    eq(c,r"\vec E",h+[0,40],44,alpha)
    eq(c,r"\hat n",k+[36,-13],43,alpha*b.mov,color=JADE)
    if theta>0:
        g.arc(c,s,P,.2,theta,STAR,alpha)
        if b.mov==1 and ninety in (0,1):
            eq(c,r"90^\circ" if ninety else r"60^\circ",p+[136,-119],40,alpha)
    if b.mov==1 and ninety in (0,1):
        eq(c,r"S_\perp=0" if ninety==1 else r"S_\perp=\frac{S}{2}",(1659,731),46,alpha*abs(2*ninety-1)**3)
    eq(c,r"d\Phi=0",(960,835),62,fade(ninety,.98,1))
    links={"S":A.mean(axis=0),"E":h,"n":k,"θ":p+[111,-90],"Φ":B.mean(axis=0)}
    b.math(c,6,r"d\vec S=\hat n\,dS",links,size=62,until=7,d=1.24)
    b.math(c,7,r"d\Phi=E\,dS\cos\theta",links,size=62,until=8)
    b.math(c,8,r"d\Phi=E\,dS\cos\theta=\vec E\cdot d\vec S",links,size=62)
SCENES.extend([beam,projection])

def tile(s,c,center,u,w,a):
    A=g.corners(lambda i,j:s.project(center+i*u+j*w))
    v.glass(c,A,a)
    return A

def sphere(s,c,b):
    t=b.t
    enter=fade(t,0,2.55)
    r=1
    yaw=-.55+.69*enter
    s.cam(368+592*enter,424,584-336*enter,yaw,.125+.015*enter,1-.77*enter)
    s.shell(O,ONES,STEEL,enter)
    s.charge(O,.18*enter,Q)
    s.aura(size=1.3,a=.66*enter)
    s.patch=1.16*b.between(4,5)
    dirs=[norm(mix(X,pt3,enter)) for pt3 in [np.array([.85,.36,.4]),np.array([-.64,.6,.48]),np.array([-.76,-.42,.49]),np.array([.44,-.74,.48])]]
    pts=[]
    for j,d in enumerate(dirs):
        u=1 if j==0 else fade(b.mov,(j-1)*.27+.02,j*.27+.11)
        h=np.cross(d,Z);h=norm(h)
        w=np.cross(h,d)
        k=d+(.77-.35*enter)*d
        s.vec(d,k,E,u,3.4)
        s.vec(d+h*.089,d*1.32+h*.089,JADE,u*b.f(3,1.2,j*.16),2.45)
        pts.append((d,k,h,w,u))
    s.paint(c)
    for j,(d,k,h,w,u) in enumerate(pts):
        p=s.project(d)
        if j==0 and enter<1:
            h=mix(sqrt(.75)*X-.5*Y,h,enter);w=mix(Z,w,enter)
        width=.355-.238*enter
        tile(s,c,d,h*width,w*width,u)
        shine(c,p,STAR,u,5.5)
        a=b.f(1,.56,.31*j)
        guide(c,s.center,p,LILAC,a*.78)
        eq(c,"r",mix(s.center,p,.68)+[19,0],37,a,color=LILAC)
        if b.pulse(2):halo(c,s.project(k),45,E,b.pulse(2)*.43)
    A=s.center;d=dirs[0];B=s.project(d);K=s.project(d*1.42)
    eq(c,"Q",A+[-58,48],43,enter)
    eq(c,r"\vec E",K+[35,6],45,enter)
    eq(c,r"dS",B+[31,53],37,enter*(1-b.f(1)))
    txt(c,"等距   场强同大",(462,382),29,E,b.f(2)*(1-b.out))
    txt(c,"外法线与电场同向",(1497,380),28,JADE,b.f(3)*(1-b.out))
    eq(c,r"\theta=0^\circ",(1497,457),47,b.f(3)*(1-b.out))
    cover=b.between(4,5)
    if 0<cover<1:
        for normal,quad,dist in g.facets():
            if normal@s.view[2]<.05:continue
            k=fade(cover,.86*dist,.86*dist+.14)
            if 0<k<1:
                poly=np.array([s.project(vv) for vv in quad])
                face(c,poly,JADE,.28*sin(pi*k));path(c,poly,EDGE,.83*sin(pi*k),1.55,True)
    links={"E":K,"S":B,"Σ":B,"∑":B,"Q":A,"Φ":B,"r":mix(A,B,.5)}
    b.math(c,4,r"\Phi=\sum_i E\,\Delta S_i",links,until=5)
    b.math(c,5,r"\Phi=E\sum_i\Delta S_i=E\,4\pi r^2",links,until=6)
    end=1-b.f(8,.32,-.32)
    u=b.f(6,1.54)
    eq(c,r"\Phi=\frac{Q}{4\pi\varepsilon_0 r^2}\times4\pi r^2",(960,821),66,end,u,links,mark=b.f(7,1.5,.21))
    if b.m[7]<=t<b.m[8]:
        j=b.f(7,1.36)
        for z in [K,s.project(-Y)]:
            if j<1:eq(c,"r^2",mix(z,pt(960,720),j),44,sin(pi*j),color=LILAC)
    b.math(c,8,r"\Phi=\frac{Q}{\varepsilon_0}",links,size=73)
    value(c,(460,530),"总通量","1",PHI,b.f(9,.75)*(1-b.out))
SCENES.append(sphere)


# x = a * b.x + shear * y，单位球 b 被拉伸、剪切。
def deform(s,c,b):
    t=b.t
    first=fade(t,0,1.92)
    replay=b.f(1,1.43,-.74)
    lean=.72*(b.mov-replay+b.f(1,1.76,.8))
    pull=b.mov-b.f(1,1.78,-.68)+b.f(3,2.26)
    pull=max(0.,min(1.,pull))
    r=1+pull
    s.cam(960-235*first,424,248-18*first,.14-.85*first,.14+.12*first,.23+.42*first,tilt=lean)
    s.charge(O,.184,Q)
    s.shell(O,np.array([r,1.,1.]),STEEL,1)
    s.aura(size=.93,a=.49)
    def point(i,j):
        t0=X+(i*Z+j*Y)*.18
        # 逆变换求光线与剪切椭球的精确交点
        return t0/np.linalg.norm([(1-lean*t0[1])/r,t0[1],t0[2]])
    for i,j in g.CELLS:
        d=X+.09*(i*Z+j*Y)
        s.ray(O,d*2.85,first*(.94 if i>0 else .54))
    P=X*r;H=P+X*.83/r**2
    s.vec(P,H,E,first,4.3)
    s.vec(P,P+.51*norm(X-lean*Y),JADE,first*lean,3)
    s.paint(c)
    A=s.center;B=s.project(P)
    v.glass(c,g.corners(lambda i,j:s.project(point(i,j))),first)
    old=g.corners(lambda i,j:s.project(X+.18*(i*Z+j*Y)))
    path(c,old,SKY,pull*.95,2.1,True)
    for i,j in g.CELLS:
        shine(c,s.project(point(i/2,j/2)),E,first,6)
    eq(c,"Q",A+[-54,55],43)
    value(c,(212,414),"总通量","1",PHI,first)
    focus=b.f(1,.7)
    # 局部切面在同一条射线上正投影，法向投影宽度无余弦误差。
    if focus:
        q=g.corners(lambda i,j:s.project(P+.18*r*(i*Z+j*Y)))
        path(c,q,SKY,focus,2.6,True)
        for a,d in zip(q,g.corners(lambda i,j:s.project(P+.18*r*(i*Z+j*Y+lean*j*X)))):
            guide(c,a,d,NOTE,focus)
        txt(c,"正投影",(1321,224),28,SKY,focus)
        guide(c,q[1],(1270,241),SKY,focus*.75)
        for j in range(2):
            x0=1420+j*213;size=45*(r if j else 1)
            p=pt(x0,442)
            face(c,g.corners(lambda x,y:p+pt(x,y)*size),JADE,.14*focus)
            path(c,g.corners(lambda x,y:p+pt(x,y)*size),EDGE,focus,2,True)
            for i0,j0 in g.CELLS:shine(c,p+pt(i0,j0)*size*.5,E,focus,5.5)
            if j:
                for dr in (pt(size,0),pt(0,size)):line(c,p-dr,p+dr,EDGE,pull*focus,2)
            txt(c,"原投影" if not j else "现投影",(x0,318),26,NOTE,focus)
        if pull==1:
            eq(c,r"\frac{dS_{\perp 2}}{dS_{\perp 1}}=4",(1412,625),45,b.f(4,.8),color=EDGE)
            eq(c,r"\frac{E_2}{E_1}=\frac{1}{4}",(1664,625),45,b.f(4,.85,1.38),color=E)
            eq(c,r"4\times\frac{1}{4}=1",(1533,763),50,b.f(5,1.15),color=STAR)
    scale_r(c,A[0],711,B[0],first,"r=2" if pull==1 else "r=1" if pull==0 else "")
    links={"E":s.project(H),"S":B,"Φ":pt(212,429),"Q":A}
    b.math(c,5,r"E_1\,dS_{\perp1}=E_2\,dS_{\perp2}",links,(960,845),60,until=6)
    b.math(c,6,r"\Phi=\frac{Q}{\varepsilon_0}",links,(960,844),62)
SCENES.append(deform)

@lru_cache(1)
def crossings():
    from scipy.optimize import brentq
    def f(x):return (x/3)**2+(notch(x)/1.10)**2-1
    return [brentq(f,a,b) for a,b in [(0,1.25),(1.25,2),(2,3)]]

def cut(s,c,b):
    t=b.t
    k=fade(t,0,2.1);depth=fade(b.mov,0,.48)
    plane=b.f(1,1.42)-b.f(6,1.5)
    front=b.f(2,1.78)-b.f(6,1.73)
    s.cam(725+176*k,424-49*k,230-42*k,-.71+.24*k+.47*front,.26+.11*k-.37*front,
          .65+.35*front,notch=depth,tilt=.72*(1-k),clip=plane)
    radii=np.array([2+k,1+.10*k,1+.10*k])
    s.shell(O,radii,STEEL,1-.76*front)
    s.charge(O,.19,Q)
    s.aura(size=1.03,a=.32)
    s.ray(O,3.72*X,1,2)
    hits=[]
    for i,x in enumerate(crossings()):
        y=notch(x)
        n=norm(np.array([x/9-2*y*y*(x-1.25)/(.47**2*1.21),y/1.21,0]))
        a=fade(b.mov,.48+.165*i,.63+.165*i)
        point=x*X
        hits.append((s.project(point),a))
        s.vec(point,point+n*.238,JADE,a,3.2)
    s.paint(c)
    eq(c,"Q",s.center+[-32,74],44)
    if plane:
        A=g.corners(lambda i,j:s.project(i*3.22*X+(1.94*j-.65)*Y))
        face(c,A,SKY,.1*plane*(1-front))
        path(c,A,SKY,plane*(1-front)*.72,2.5,True)
        x=np.linspace(0,TAU,450);xx=3*np.cos(x)
        curve=[s.project(np.array([u,vv,0])) for u,vv in zip(xx,1.1*np.sin(x)-notch(xx))]
        face(c,curve,STEEL,.18*plane)
        path(c,curve,SKY,plane,3.3,True)
        txt(c,"过电荷与射线的截面",(540,146),28,SKY,plane)
    for i,(p,u) in enumerate(hits):
        shine(c,p,E,u,9)
        k1=b.f(3 if not i else 4,.55,1.1 if i==2 else 0)
        if k1:
            txt(c,["出","入","出"][i],p+[0,-81],31,STAR,k1*front)
            eq(c,[r"+\Delta\Phi",r"-\Delta\Phi",r"+\Delta\Phi"][i],p+[0,-131],36,k1*front*(1-b.f(5,.47) if i else 1),color=PHI)
    if b.f(5):
        u=b.f(5,1.25)
        for i,label in enumerate([r"-\Delta\Phi",r"+\Delta\Phi"]):
            p=hits[i+1][0]+[0,-131]
            eq(c,label,mix(p,pt(1356+i*129,614),u),42,span(u,0,1,.12),color=PHI)
        halo(c,(1415,608),110,PHI,span(u,.68,1,.1)*.34)
        eq(c,r"+\Delta\Phi-\Delta\Phi+\Delta\Phi=+\Delta\Phi",(662,748),56,1-b.f(6),b.f(5,1.3,.3),color=PHI)
    txt(c,"点电荷不在积分曲面上",(960,875),30,NOTE,b.f(6)*(1-b.out))
SCENES.append(cut)

def outside(s,c,b):
    enter=fade(b.t,0,2.68)
    u=b.mov
    s.cam(901+253*enter,375+69*enter,188+64*enter,-.47-.14*enter+.07*u,.37-.16*enter,.65-.24*enter,notch=1-enter)
    S=-3.08*X
    s.shell(O,ONES*1.19+(1-enter)*np.array([1.81,-.09,-.09]),STEEL,1)
    s.charge(O,.19*(1-enter),Q);s.ray(O,3.72*X,1-enter,2)
    s.charge(S,.19*enter,Q);s.aura(S,.88,enter*.84,24)
    def points(i,j):
        d=norm(X+.19*(i*Z+j*Y))
        return v.intersections(S,d,1.19)
    def gate(i):return fade(u,.31+.52*i,.39+.52*i)
    length=.24+4.63*u
    hits=[]
    for i,j in g.CELLS:
        d=norm(X+.095*(i*Z+j*Y))
        a=.95 if s.view[2]@(i*Z+j*Y)>.05 else .43
        s.ray(S,S+length*d,enter*a,1.76)
        p1,p2=points(i/2,j/2)
        hits.append((p1,p2))
        if 0<u<1:s.ball(S+length*d,.024,STAR)
    for j in (0,1):
        d=(2*j-1)*X
        s.vec(1.19*d,1.65*d,JADE,gate(j),3.65)
    s.vec(-.34*X,.33*X,E,b.f(8,1.13),4.8)
    s.paint(c)
    a=s.project(S)
    eq(c,"Q",a+[0,85],43,enter)
    txt(c,"面外电荷",a+[0,139],27,NOTE,enter)
    txt(c,"同一束线",(737,183),29,E,gate(0))
    anchors={}
    for j in (0,1):
        f=gate(j)
        shape=[]
        for dx,dy in [(1,0),(0,-1),(-1,0),(0,1)]:
            for k in np.linspace(-1,1,19):
                shape.append(s.project(points(dx+k*dy,dy-k*dx)[j]))
        v.glass(c,shape,f)
        for a0,a1 in hits:
            shine(c,s.project([a0,a1][j]),E,f,6+3*b.pulse(2+j))
        p=s.project((2*j-1)*1.19*X)
        dx=-1 if j==0 else 1
        txt(c,"外法线",p+[dx*116,-45],27,JADE,f)
        txt(c,"穿出" if j else "穿入",p+[dx*155,176],29,STAR,f*b.f(2+j,.49))
        pos=p+[dx*155,230]
        anchors[j]=pos
        eq(c,r"+\Delta\Phi" if j else r"-\Delta\Phi",pos,49,b.f(2+j,.79,.22)*(1-b.f(7,.69)),color=PHI)
        halo(c,p,128,JADE,.24*b.pulse(4+j))
        txt(c,"场强小 · 面积大" if j else "场强大 · 面积小",(pos[0],833),29,EDGE,b.f(4+j,.92)*(1-b.f(7,.44)))
        if b.pulse(2+j):
            halo(c,p,149,JADE,.16*b.pulse(2+j))
    if b.f(7):
        u=b.f(7,1.34,-.39)
        for j in [0,1]:
            eq(c,r"+\Delta\Phi" if j else r"-\Delta\Phi",mix(anchors[j],pt(1050+84*(2*j-1),815),u),51,span(u,0,1,.12),color=PHI)
        eq(c,r"\Phi_{\rm ext}=-\Delta\Phi+\Delta\Phi=0",(1043,837),61,1-b.out,b.f(7,1.02,.78))
    eq(c,r"\vec E\ne 0",s.center+[0,-78],49,b.f(8,1.1)*(1-b.out))
SCENES.append(outside)


@lru_cache(3)
def streamlines(state):
    """按面内电荷的合场积分场线。面外贡献另按叠加原理单独显示。"""
    sources=np.array([O] if state==1 else [-.56*X,.56*X]+([O] if state==3 else []))
    charges=np.array([1,1,-1][:state],float)
    seeds=[]
    for j in range(min(2,state)):
        for k in range(8):
            angle=k*pi/2+.44+.32*j+(.6 if k>3 else 0)
            co=(1 if j==0 else -1)*(.8 if k<4 else -.58)
            d=co*X+sqrt(1-co*co)*(cos(angle)*Y+sin(angle)*Z)
            seeds.append(sources[j]+.11*d)
    def flow(p):
        r=p[:,None,:]-sources[None,:,:]
        e=(r*(charges/np.linalg.norm(r,axis=2).clip(.03)**3)[:,:,None]).sum(axis=1)
        return e/np.linalg.norm(e,axis=1)[:,None].clip(.0001)
    p=np.array(seeds);points=[p];h=.046
    for j in range(56):
        p=p+h*flow(p+.5*h*flow(p));points.append(p)
    traces=[]
    for track in np.array(points).transpose(1,0,2):
        lens=np.linalg.norm(track,axis=1)
        stopped=np.where(lens<.10)[0] if state==3 else []
        if len(stopped):
            traces.append((track[:stopped[0]+1],None))
        else:
            m=np.where(lens>1.19)[0][0]
            a0=track[m-1];direction=norm(track[m]-a0)
            cross=v.intersections(a0,direction,1.19)[1]
            traces.append((track[:m+6],cross))
    return traces

def net(s,c,b):
    enter=fade(b.t,0,2.14)
    f=b.mov
    neg=b.f(2,1.78); ext=b.f(4,1.67)
    split=b.f(6,1.67,-.25)
    s.cam(1154-194*enter-264*split,444,252-27*split,-.54+.42*enter,-.18*enter+.21*(1-enter),.41+.36*enter)
    s.shell(O,ONES*1.19,STEEL,1)
    A=-.56*f*X; B=.56*X; D=-2.31*X
    s.charge(A,.157*enter,Q);s.charge(B,.157*f,Q)
    s.charge(O,.15*neg,"71B5F4")
    s.charge(-3.08*X,.19*(1-enter),Q);s.charge(D,.144*ext,Q)
    hits=[]
    # 过渡中只改变显示的源配置，避免把场线误认成移动的电荷。
    for st,alpha in [(1,enter*(1-f)),(2,f*(1-neg)),(3,neg)]:
        if alpha<.003:continue
        for n,(points,hit) in enumerate(streamlines(st)):
            offs=(A if st==1 else A+.56*X if n<8 else O)
            pp=points+offs
            opacity=alpha*(.95 if s.view[2]@pp[-1]>0 else .42)
            for a0,a1 in zip(pp[:-1],pp[1:]):s.rod(a0,a1,1.6/s.zoom,E,opacity)
            j=max(1,len(pp)-4)
            s.ray(pp[j-1],pp[j+1],opacity,1.65)
            if hit is not None:hits.append((s.project(hit),opacity))
    if ext:
        # 偏轴束，避开面内电荷。标的是面外场独立贡献。
        for u in [-.034,.034]:
            d=norm(X+(.35+u)*Y)
            s.ray(D,D+3.86*d,ext*.71,1.3)
            for p in v.intersections(D,d,1.19):s.ball(p,.023,E,ext)
    s.paint(c)
    for p,a in hits:shine(c,p,E,a,5.3)
    z=s.center
    for j,(src,lab,alpha) in enumerate([(A,"+Q",enter),(B,"+Q",f),(O,"-Q",neg),(D,"+Q",ext)]):
        eq(c,lab,s.project(src)+[0,72],37,alpha,color=SKY if j==2 else Q)
    if ext:
        txt(c,"面外贡献",(z[0]-475,177),26,NOTE,ext)
        eq(c,r"-\Delta\Phi+\Delta\Phi=0",(z[0]-475,233),36,ext,color=PHI)
    if f in (0,1) and neg in (0,1):
        value(c,(1469,413),"总通量","2" if f and not neg else "1",PHI,enter*(1-split))
    if b.pulse(1):
        txt(c,"1 份    →    2 份",(1469,550),32,STAR,b.pulse(1))
        for n,(p,a) in enumerate(hits):
            halo(c,p,42,E,.4*span(b.t,b.m[1]+(n//8)*.94,b.m[1]+1.12+(n//8)*.94,.32))
    link={"Q":z,"E":hits[-1][0] if hits else z,"S":z+[0,-239],"Φ":pt(1469,413),"∯":z+[236,0]}
    b.math(c,5,r"Q_{\rm in}=Q+Q-Q=\sum_{\rm in}q_i=Q",link,(960,841),56,until=6)
    if split:
        a=b.f(6,1.84)
        path(c,[s.project(1.19*(cos(h)*X+sin(h)*Z)) for h in np.linspace(0,TAU*a,111)],EDGE,span(a,0,1,.24),3)
    txt(c,"闭合曲面上逐块相加",(1390,246),30,EDGE,b.f(6)*(1-b.out))
    b.math(c,6,r"\Phi=\oiint_S\vec E\cdot d\vec S",link,(1390,380),71)
    b.math(c,7,r"=\frac{Q_{\rm in}}{\varepsilon_0}",link,(1390,537),74)
    txt(c,"只计面内净电荷",(1390,686),31,STAR,b.f(8)*(1-b.out))
SCENES.append(net)

def work(s,c,b):
    t=b.t;entry=fade(t,0,1.50)
    repeat=fade(t,b.m[1]-.55,b.m[1]+.53)
    x=1+b.mov-repeat+b.f(1,1.78,.55)
    cut=b.f(5,2.31);fine=b.f(7,1.67)
    s.cam(696-264*entry,444-68*entry,225+124*entry,-.12*(1-entry),-.18*(1-entry),.77+.23*entry)
    if entry<1:
        s.shell(O,1.19*ONES,STEEL,1-entry)
        s.charge(.56*X,.157*(1-entry),Q);s.charge(O,.15*(1-entry),"71B5F4")
        s.charge(-2.31*X,.144*(1-entry),Q)
        for pp,_ in streamlines(3):
            for u,w in zip(pp,pp[1:]):s.rod(u,w,1.5/s.zoom,E,1-entry)
    s.charge(-.56*(1-entry)*X,.157-.012*entry,Q)
    s.aura(size=.7,a=.35*entry)
    s.ray(O,2.90*X,entry,1.4)
    P=x*X;F=P+.81*X/x**2
    s.charge(P,.064*entry,Q)
    s.vec(P,F,STAR,entry,5.45)
    s.paint(c)
    A,B,p,h=map(s.project,(X,2*X,P,F))
    eq(c,"Q",s.center+[0,-84],46,entry)
    eq(c,"q",p+[0,-55],42,entry)
    eq(c,r"\vec F",h+[25,-34],43,entry)
    for i,z in enumerate([A,B]):
        guide(c,z+[0,45],z+[0,156],R,entry*.83)
        eq(c,"AB"[i],z+[0,203],44,entry)
    L=A+[0,141];U=B+[0,141]
    scale_r(c,L[0],L[1],U[0],entry)
    arrow(c,L,p+[0,141],WORK,entry,5.6,20)
    txt(c,"位移",(951,467),28,WORK,entry*(1-cut))
    if entry:
        x0=1528
        capsule(c,(x0,371),69,69,"11192B",.71*entry)
        face(c,[(x0-24,478),(x0+24,478),(x0+24,478-218/x),(x0-24,478-218/x)],WORK,.78*entry)
        path(c,[(x0-24,260),(x0-24,478),(x0+24,478),(x0+24,260)],NOTE,.54*entry,2,True)
        txt(c,"电势能",(x0,545),28,NOTE,entry)
        drop=max(b.pulse(2),b.pulse(10))
        if drop:
            top=478-218/x
            face(c,[(1504,260),(1552,260),(1552,top),(1504,top)],STAR,.29*drop)
            arrow(c,(1588,260),(1588,top),STAR,drop,4,15)
            eq(c,"W_{AB}",(1670,316),43,drop,color=STAR)
        eq(c,r"W_{\rm p}",(1528,206),45,b.f(2,.68))
        if b.pulse(4):
            eq(c,"U_A>U_B",(960,677),49,b.pulse(4),color=STAR)
    if cut:
        n=4+round(28*fine)
        for j in range(n):
            u=fade(cut,.67*j/n,.67*j/n+.31)
            at=L+[349*j/n,0]
            line(c,at+[0,-12],at+[0,12],STAR,u,1.65)
            if j%max(1,n//4)==0 and n==4:
                P0=at-[0,52]
                arrow(c,P0,P0+[77/(1+j/n)**2,0],STAR,u,4.5,14)
        a=span(t,b.m[6],b.m[7]+.2,.36)
        line(c,L,L+[349/n,0],JADE,a,8)
        eq(c,r"\Delta l_i",L+[66,46],38,a,color=EDGE)
    link={"W":pt(1528,387),"l":L+[44,0],"F":h,"E":s.project(2.78*X),"q":p,"U":A}
    for j,src in enumerate([r"W_{AB}>0",r"W_{{\rm p}B}-W_{{\rm p}A}=-W_{AB}",
        r"U=\frac{W_{\rm p}}{q}",r"\Delta W_i\approx F_i\Delta l_i",
        r"dW=\vec F\cdot d\vec l=q\vec E\cdot d\vec l",r"\frac{dW}{q}=\vec E\cdot d\vec l",
        r"U_A-U_B=\frac{W_{AB}}{q}=\int_A^B\vec E\cdot d\vec l"]):
        indices=[1,2,3,6,7,8,9,None]
        b.math(c,indices[j],src,link,(960,800),64,until=indices[j+1],d=1.30 if j<3 else 1.73)
SCENES.append(work)


# 上下两把尺由同一个世界坐标投影。图的纵轴取 50 px/场强份，
# 一份电位对应两份场强乘一份距离。阴影的右端在显示窗口外继续。
def chart(s,c,b):
    formal=b.i==12;t=b.t
    entry=1 if formal else fade(t,0,1.60)
    down=1 if formal else b.f(7,1.59)
    turn=1 if formal else b.f(8,2.57)
    curve=1 if formal else b.f(12,2.39)
    whole=1 if formal else b.f(16,1.58,-.36)
    show=0
    if formal:
        stretch=1+b.f(1,1.83)
        shrink=1-.75*b.f(2,1.64)
        show=b.f(9,1.16,.06)
        step=b.f(12,1.16,-1.48)
        last=b.f(13,1.19,-1.48)
        r=1+b.mov-b.f(4,1.4)+step+2*last
    else:
        r=2-entry
    x0,y0=mix(432,343,entry),mix(376,258,entry)
    z=mix(349,218,entry)
    Y0=mix(y0+141,614,down)
    def x(u):return x0+z*u
    xr=x(r)
    s.cam(x0,y0,z)
    s.charge(O,.145+.045*entry,Q)
    s.aura(size=.7,a=.35)
    s.ray(O,mix(2.90,6.15,entry)*X,.82,1.4)
    s.charge(r*X,.064+.013*entry,Q)
    def field(p):
        # 落点移到球体表层，小箭头亦可见
        foot=p*X+.082*X
        s.vec(foot,foot+200/z/p**2*X,E,.96*(1-witness),3.14)
    far=2+4.07*b.mov
    witness=(1-b.f(2,.75))*entry if not formal else 0
    if witness:
        s.ball(far*X,.033,SKY,witness)
        s.vec(far*X,(far+200/z/far**2)*X,E,witness,3.36)
    field(r)
    s.paint(c)
    eq(c,"Q",(x0,y0-77),45)
    eq(c,"q",(xr,y0-52),41)
    eq(c,r"\vec E",(xr+40+200/r**2,y0-47),42,entry*(1-witness))
    board(c,212,349,1496,345,down)
    for j in (1,2,4):
        a=entry*(1 if formal else b.f(7,.65))
        line(c,(x(j),y0+33),(x(j),y0+49),R,a,3)
        eq(c,str(j),(x(j),y0+69),34,a,color=LILAC)
        if down:
            guide(c,(x(j),350),(x(j),Y0),NOTE,.19*down)
        line(c,(x(j),Y0-8),(x(j),Y0+11),LILAC,a*down,2.4)
        eq(c,str(j),(x(j),Y0+40),36,a*down,color=LILAC)
    line(c,(x0,Y0),(x(6.03),Y0),R,entry,3.2)
    arrow(c,(x(6.03),Y0),(x(6.12),Y0),LILAC,entry,3,13)
    eq(c,"x",(x(6.11),Y0+39),36,down,color=LILAC)
    if down:
        arrow(c,(x0,Y0),(x0,Y0-232*down),NOTE,down,2,15)
        eq(c,"E",(x0-49,Y0-215*down),41,down)
    if not formal:
        # 终点沿射线退出窗口，窗口边缘不作为无穷远处的数值刻度。
        focus=1-b.f(7,.66)
        left=pt(x(1),Y0);right=pt(x(far),Y0)
        scale_r(c,x(1),Y0,x(far),focus*entry)
        eq(c,"A",left+[0,57],47,focus*entry,color=LILAC)
        if witness:
            guide(c,pt(x(far),y0+14),right,SKY,witness)
            shine(c,right,SKY,witness,6)
            eq(c,"B",right+[0,57],47,witness,color=SKY)
            if b.mov:
                at=pt(x(far),y0-58)
                eq(c,r"E_B",at,42,witness)
                for j in range(3):
                    r0=2+j
                    fadein=fade(far,r0,r0+.42)
                    arrow(c,pt(x(r0),y0),pt(x(r0)+200/r0**2,y0),E,.77*witness*fadein,3.4,9)
                    eq(c,r"E_B",pt(x(r0)+18,y0-58),35,.57*witness*fadein,color=E)
        farend=fade(b.mov,.93,1)*focus
        txt(c,"向更远处继续",(1413,151),28,NOTE,farend)
        eq(c,r"B\rightarrow\infty",(1586,537),51,farend,color=SKY)
        eq(c,r"U(\infty)=0",(960,574),63,b.f(2,.8)*focus,b.f(2,1.34),{"U":right})
        if b.pulse(3):
            eq(c,r"(U_A+C)-(U_B+C)=U_A-U_B",(960,698),47,b.pulse(3),color=STAR)
        if b.f(5) and not down:
            step=b.between(5,7)
            pos=pt(x(1.36+step*1.34),y0+78)
            arrow(c,pos,pos+[92,0],JADE,b.f(5,.72),5.2,16)
            eq(c,r"d\vec l",pos+[47,-41],40,b.f(5,.65),color=EDGE)
        if down and b.f(13) and not whole:
            k=b.f(13,2.6,.26);D=1-b.f(15,.5)
            P=pt(x(1),mix(y0+16,614,k))
            line(c,P,P+[54.5,0],STAR,D,6)
            line(c,P+[54.5,0],P+[54.5,-13],STAR,D,2.7)
            guide(c,(x(1.25),y0+18),P+[54.5,0],EDGE,D*.79)
            eq(c,r"dx",P+[29,-38],33,D*(1-b.f(14,.4)),color=STAR)
    if curve:
        c.save();c.rectangle(x0,350,1337,264);c.clip()
        def area(u0,u1,sx=1,sy=1):
            return [pt(x(u*sx),614-200*sy/u**2) for u in np.linspace(u0,u1,145)]
        if whole:
            L=area(r,r+whole*(6.16-r))
            face(c,[pt(xr,614)]+L+[pt(L[-1][0],614)],JADE,.54*whole)
            path(c,L,EDGE,.93,4.3)
            if formal:
                act=b.f(1,.48)*(1-b.f(4,.55))
                if act:
                    L=area(1,6.16/stretch,stretch,shrink)
                    face(c,[pt(x(stretch),614)]+L+[pt(x(6.16),614)],STAR,.23*act)
                    path(c,[pt(x(stretch),614)]+L,STAR,act,3.3)
                    path(c,area(1,6.16),STAR,.38*act,2)
        if not formal:
            single=b.f(14,1.14,-.77)
            scan=b.f(15,2.78,-.55)
            if single:
                divs=4*2**int(fade(scan,.48,1)*3)
                count=1+int(5*divs*fade(scan,0,.58))
                for i in range(count):
                    u=1+i/divs;lev=614-200/u**2*single
                    left,right=x(u),x(u+1/divs)
                    pts=[(left,614),(left,lev),(right,lev),(right,614)]
                    face(c,pts,JADE,(1-whole)*(.56 if i==0 else .36))
                    path(c,pts,EDGE,.81*(1-whole),min(2,22/divs))
                if 0<scan<.58:line(c,(right,365),(right,614),STAR,.61,2.2)
        path(c,area(.89,.89+5.27*curve),E,.98,3.5)
        c.restore()
        eq(c,r"E(x)=\frac{kQ}{x^2}",(1334,427),48,curve*(1-show))
        txt(c,"含右侧延伸至无穷远的面积" if whole else "向无穷远延伸",(1452,555),25,NOTE,curve)
        arrow(c,(1619,596),(1680,596),EDGE,whole,3,11)
        if not formal:
            label=single*(1-b.f(15,.51,-.52))
            eq(c,"dx",(x(1.125),576),34,label,color=STAR)
            eq(c,"E(x)",(x(1)-71,515),38,label)
    if turn:
        a=(1-b.f(13,1.1)) if not formal else 0
        for j,mag in zip((1,2,4),("4","1",r"\frac{1}{4}")):
            p=pt(x(j),mix(y0,614,turn));height=200/j**2
            q=p+height*pt(cos(pi/2*turn),-sin(pi/2*turn))
            arrow(c,p,q,E,a*fade(turn,0,.23),3.6,min(15,height*.51))
            shine(c,q,E,a*turn,5)
            if not formal:
                cue={1:9,2:10,4:11}[j]
                eq(c,mag,q+[53,-19 if j!=4 else -39],44,b.f(cue,.32,-.40)*a,color=STAR)
                halo(c,q,64,E,.29*b.pulse(cue))
    line(c,(xr,y0+19),(xr,y0+47),R,entry*.89,2.8)
    line(c,(xr,y0+91),(xr,Y0),R,entry*.89,2.8)
    shine(c,pt(xr,Y0),LILAC,entry,6)
    eq(c,"r",(xr-29,Y0-26),43,entry*down,color=LILAC)
    if formal:
        txt(c,"横向 × 2",(665,402),29,STAR,b.f(1)*(1-b.f(4,.39)))
        txt(c,"纵向 × ¼",(1008,402),29,STAR,b.f(2)*(1-b.f(4,.39)))
        read=b.f(11,.4,-.51)*(1-b.out)
        txt(c,"2 份图上面积 ＝ 1 份电位",(992,413),29,NOTE,b.f(10,.63)*(1-b.out))
        txt(c,"1 份场强 × 1 份距离 ＝ 1 份图上面积",(985,490),26,EDGE,b.f(10,.6)*(1-read)*(1-b.out))
        for j,n in zip((1,2,4),("2","1",r"\frac{1}{2}")):
            if r==j:
                level(c,(1412,443),"电位",n,STAR,read)
                eq(c,fr"\int_{{{j}}}^\infty E(x)\,dx={4//j}",(988,522),44,read)
                txt(c,"面积",(829,521),24,EDGE,read)
                shine(c,pt(xr,614-200/r**2),EDGE,show,5)
    L={"r":pt(xr,Y0),"E":pt(x(1),414),"x":pt(x(1.1),594),"Q":pt(x0,y0),
       "U":pt(xr,y0),"∫":pt(xr+52,577)}
    if not formal:
        p=(960,829)
        eq(c,r"U_A-U_B=\int_A^B\vec E\cdot d\vec l",p,65,1-b.f(2,.54))
        b.math(c,2,r"U_A-0=\int_A^\infty\vec E\cdot d\vec l",L,p,65,until=4)
        b.math(c,4,r"U(r)=\int_r^\infty\vec E\cdot d\vec l",L,p,65,until=6,d=1.56)
        b.math(c,6,r"\vec E\cdot d\vec l=E(x)\,dx",L,p,65,until=8,d=1.45)
        b.math(c,13,r"\frac{dW}{q}=E(x)\,dx",L,p,66,until=16)
        eq(c,r"U(r)=\int_r^\infty E(x)\,dx",(960,808),68,1,b.f(16,1.80),L)
    else:
        eq(c,r"U(r)=\int_r^\infty E(x)\,dx",(960,808),68,1-b.f(3,.56))
        b.math(c,3,r"2\times\frac{1}{4}=\frac{1}{2}",L,(960,807),71,until=4,delay=.32,d=1.03)
        if b.f(4):
            a=(1-show)
            eq(c,r"U(r)=kQ\int_r^\infty\frac{1}{x^2}\,dx",(631,806),58,a,b.f(4,2.48),L)
            eq(c,r"=kQ\left[-\frac{1}{x}\right]_r^\infty",(1274,764),56,a,b.f(6,1.72),L)
            eq(c,r"=kQ[\,0",(1169,873),54,a,b.f(7,1.3))
            eq(c,r"-\left(-\frac{1}{r}\right)\,]",(1348,873),54,a,b.f(8,1.68),{"r":pt(xr,Y0)})
            eq(c,r"U(r)=\frac{kQ}{r}",(960,809),76,1-b.out,b.f(9,1.49),L)
SCENES.extend([chart,chart])


def equipotential(s,c,b):
    t=b.t
    pull=fade(t,0,2.15);sweep=fade(t,1.58,5.78)
    turn=fade(t,1.70,7.2)
    split=b.f(18,2.13);trial=b.f(4,1.36)
    add=b.f(5,2.27)*(1-b.f(11,1.71))
    measure=b.f(6,2.2)*(1-b.f(11,1.42))
    limit=b.f(11,1.42)*(1-b.f(13,1.26))
    zoomout=b.f(5,1.65)*(1-b.f(13,1.69))
    direction=b.f(13,1.67)*(1-split)
    phi=pi/2*(b.f(15,1.13,-1.34)+b.f(16,1.21,-1.39))
    shrink=b.f(11,3.43,.79)
    flat=fade(t,b.begin+.86,b.end)-.30*trial+.30*b.f(5,1.61)-.23*b.f(13,1.76)+.23*split
    rot=(1-flat)*(-.46*pull+.72*turn)
    s.cam(343+544*pull-309*split,258+212*pull+13*split-105*zoomout,218-138*pull+5*split-21*zoomout,rot,
          .28*pull*(1-flat),1-.94*pull*(1-flat),sweep=sweep,openq=fade(t,2.4,5.8))
    s.aura(size=3.81,a=.29*pull,n=18)
    s.charge(O,.19+.164*pull,Q)
    s.ray(O,(6.15-1.98*pull)*X,.77-.56*trial)
    def unit(theta):return X*cos(theta)+Y*sin(theta)
    replay=sin(pi*b.between(1,2))
    theta=-.96*(1-b.mov)*fade(t,2.71,5.72)-.48*replay
    r=4-2*fade(t,2.73,5.72)
    N=unit(theta);T=unit(theta+pi/2)
    P=r*N
    tangent=P+1.12*T
    H=P+1.26*N;G=P-1.26*N
    for j in (1,2,4):
        s.shell(O,ONES*j,STEEL,(.91 if j!=2 else 1.15)*fade(sweep,0,.09))
        if 0<sweep<1:
            # 绕 y 轴旋转的母线与玻璃球面的裁剪角度相同。
            meridian=cos(TAU*sweep)*X+sin(TAU*sweep)*Z
            pp=[j*(cos(u)*meridian+sin(u)*Y) for u in np.linspace(-pi/2,pi/2,38)]
            for a,h in zip(pp,pp[1:]):
                if h[2] <= 0 or h[1]>=0:s.rod(a,h,1.64/s.zoom,EDGE,.9*span(sweep,0,1,.07))
    if add:s.shell(O,ONES*(4/3),STEEL,add)
    s.charge(P,.077+.06*pull,Q)
    s.vec(P,H,E,turn*(1-trial+split))
    s.vec(P,tangent,JADE,b.mov*(1-trial),4.26)
    s.vec(P,G,GRAD,b.f(17,1.28),4.22)
    for a,h in zip(np.linspace(-.96,theta,44)[:-1],np.linspace(-.96,theta,44)[1:]):
        if abs(a-h)>1e-5:s.rod(2*unit(a),2*unit(h),.024,JADE,b.mov*(1-trial))
    if add:
        for j in (1,4/3,2,4):s.ball(j*X,.058,STAR,add)
    delta=.84*(1-shrink)
    if limit:
        s.ball((2+delta)*X,.085,EDGE,limit)
        if delta>.01:s.rod(P,(2+delta)*X,.039,EDGE,limit)
    if direction:
        U=unit(phi)
        s.vec(P,P+1.26*U,JADE,direction*(1-b.f(17,.74)),4.23)
        arc=np.linspace(0,phi,40)
        for a,h0 in zip(arc,arc[1:]):
            if h0-a>.0001:s.rod(P+1.26*unit(a),P+1.26*unit(h0),.009,EDGE,.49*direction)
    # 同一支试探位移，出现在梯度定义和电场做功两处。
    small=b.f(19,1.28,-.36)*(1-b.f(22,1.04))
    probe=P+1.30*unit(.92)
    if small:s.vec(P,mix(P,probe,small),JADE,small,4.2)
    s.paint(c)
    A=s.project(O);p=s.project(P);h=s.project(H);g=s.project(G);tp=s.project(tangent)
    if pull<1:
        y=mix(614,A[1],pull)
        scale_r(c,A[0],y,A[0]+s.zoom*6.1,1-pull)
        board(c,212,349,1496,345,1-fade(t,0,.61))
        line(c,p,pt(p[0],y),R,1-pull,2.6)
    eq(c,"Q",A+[0,-59],39,1-pull)
    for j,number,angle,dy in [(1,"2",2.43,-142),(2,"1",pi,0),(4,r"\frac{1}{2}",3.73,185)]:
        a=fade(t,1.72,3.43)*(1-trial)
        origin=s.project(j*X)
        end=s.project(j*unit(angle))
        point=mix(origin,end,a)
        shine(c,point,LILAC,1-trial,5.5)
        eq(c,str(j),origin+[0,66],35,1-fade(t,1.72,3.43),color=LILAC)
        dest=A+[-478,dy]
        guide(c,dest+[74,0],point,SKY,a*.79)
        level(c,dest,"电位",number,STAR,a)
    eq(c,r"\vec E",h+[23,-32],43,turn*(1-trial+split))
    eq(c,r"d\vec l",tp+[0,-34],40,b.mov*(1-trial),color=JADE)
    path(c,[s.project(P+.29*d) for d in (N,N+T,T)],STAR,b.mov*(1-trial),2.5)
    link={"E":h,"∇":g,"U":p,"l":tp,"W":p}
    txt(c,"沿球面走，半径不变",(1452,426),30,STAR,b.f(1)*(1-trial))
    b.math(c,3,r"dW=q\vec E\cdot d\vec l=0",link,(960,871),58,until=4,d=1.18)
    if add:
        radii=[1,4/3,2,4]
        pts=[s.project(j*X) for j in radii]
        txt(c,"相邻两层 · 电位都降半份",(960,656),31,STAR,add)
        for j,(rad,val) in enumerate(zip(radii,["2",r"\frac{3}{2}","1",r"\frac{1}{2}"])):
            anchor=pts[j]
            mark=pt(429+354*(rad-1),806)
            d=mix(anchor,mark,measure)
            loc=A+pt(-498,[-138,-42,60,169][j])
            dotpos=s.project(rad*unit([2.20,2.87,3.40,3.79][j]))
            shine(c,dotpos,STAR,add,5)
            guide(c,loc+[98,0],dotpos,SKY,.65*add)
            eq(c,r"U="+val,loc,44,add,color=STAR)
            if measure:
                guide(c,anchor,d,LILAC,.32*measure)
                line(c,d-[0,11],d+[0,11],LILAC,measure,3)
                shine(c,d,LILAC,measure,4)
                eq(c,["1",r"\frac{4}{3}","2","4"][j],d+[0,-53],39,fade(measure,.81,1),color=LILAC)
                if j:
                    hot=b.pulse(j+6)
                    c0=[STAR,JADE,SKY][j-1]
                    line(c,last,d,c0,measure*(.68+.32*hot),4+4*hot)
                    eq(c,[r"\frac{1}{3}",r"\frac{2}{3}","2"][j-1],mix(last,d,.5)+[0,61],46,
                       b.f(j+6,.49,-.57)*measure,color=c0)
                    if hot:halo(c,mix(last,d,.5),78,c0,.27*hot)
            last=d
        txt(c,"半径",(260,755),29,LILAC,measure)
        txt(c,"间距",(260,864),29,NOTE,measure)
        if b.f(10):
            txt(c,"沿半径的平均场强",(1487,304),29,E,add)
            eq(c,r"\overline{E}_r=\frac{|\Delta U|}{\Delta r}",(1487,436),55,add,b.f(10,1.25),
               {"U":A+[-498,60],"r":pt(654,806)})
    if limit:
        end=s.project(P+delta*X)
        for anchor in [p,end]:guide(c,anchor,anchor+[0,146],EDGE,.73*limit)
        magnified=pt(1050,735)
        for sign,x2 in [(0,p),(1,end)]:
            dest=magnified+[sign*delta*458,0]
            guide(c,x2,dest,EDGE,limit*.48)
            shine(c,dest,EDGE,limit,7)
        line(c,magnified,magnified+[458*delta,0],EDGE,limit,5)
        txt(c,"测量间隔",(852,731),28,EDGE,limit)
        eq(c,r"\Delta r\rightarrow 0",(1219,733),43,fade(shrink,.91,1)*limit,color=LILAC)
        eq(c,r"|E_r|=\lim_{\Delta r\to 0}\frac{|\Delta U|}{\Delta r}",(960,864),56,limit,b.f(12,1.61,-.8),
           {"U":p,"r":magnified,"E":p})
    if direction:
        txt(c,"同一点 · 每单位路程的电位变化",(960,829),30,NOTE,direction)
        base0=pt(960,889);amount=-cos(phi)
        line(c,base0-[295,0],base0+[295,0],SKY,.4*direction,3)
        line(c,base0-[0,10],base0+[0,10],MILK,direction,3)
        col=E if amount<-.02 else GRAD if amount>.02 else JADE
        end=base0+[295*amount,0]
        line(c,base0,end,col,direction,8);shine(c,end,col,direction,7)
        for word,x1,co in [("下降",595,E),("上升",1325,GRAD)]:txt(c,word,(x1,889),30,co,direction)
        txt(c,"零",(960,921),23,NOTE,direction)
        shine(c,p,STAR,direction,5)
        eq(c,"P",p+[27,39],36,direction)
        if phi in (0,pi/2,pi):
            j=round(2*phi/pi)
            txt(c,["向外 · 电位降低","沿面 · 电位不变","向内 · 电位升高"][j],(1472,401),33,col,direction*b.f(14+j,.39))
            eq(c,[r"dU<0",r"dU=0",r"dU>0"][j],(1472,491),49,direction*b.f(14+j,.62),color=col)
        if b.f(17):eq(c,r"\nabla U",g+[-7,49],42,b.f(17)*(1-split),color=GRAD)
    if split:
        eq(c,r"\nabla U",g+[-7,49],42,split,color=GRAD)
        txt(c,"上升最快",g+[-51,104],26,GRAD,split)
        txt(c,"降低最快",h+[15,62],26,E,split)
        if small:
            link["l"]=s.project(probe)
            eq(c,r"d\vec l",link["l"]+[19,-35],40,small,color=JADE)
        for k,src in enumerate([r"dU=\nabla U\cdot d\vec l",r"dU=-\vec E\cdot d\vec l"]):
            y=312+k*124
            b.math(c,[19,21][k],src,link,(1362,y),64)
            w=v.typeset(src,64)[0]
            line(c,(1362+w/2-60,y+48),(1362+w/2,y+48),EDGE,b.f(21,.68,1.53)*(1-b.f(23)),3.5)
        txt(c,"电场力做正功 · 电位降低",(1362,444),31,STAR,b.pulse(20))
        b.math(c,22,r"\vec E=-\nabla U",link,(1362,614),84,d=2.1)
        txt(c,"垂直等位面，指向低电位",(1362,734),32,STAR,b.f(23))
SCENES.append(equipotential)

if __name__=="__main__":
    track()
    render(range(len(SCENES)))
    finish()

