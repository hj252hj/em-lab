"""高斯定律样片。Python 3.11，Manim CE 0.19、ModernGL，沿用第二章渲染和配音环境。
执行 python gauss_sample.py。第一幕用等通量的线代表固定立体角，第二幕取局部均匀场。
"""
from functools import lru_cache
from math import pi, sin, cos, sqrt
from pathlib import Path
import asyncio
import subprocess
import tempfile

import cairo
import numpy as np

import ch2_derivation as base
from ch1_derivation import (WHITE, MINT, BLUE, SOFT, CORAL,
                            label, line, ink, face, halo, dot, arrow, fade, mix, span, glyph)
import space_v3 as space
from space_v3 import O, X, Y, Z, TAU

NAME = "gauss-sample"
TITLES = ["同一束电场线", "面元的投影", "球面总通量"]
SCRIPT = [
    [
        ("距离加倍，每格还剩几根线？", 1.89),
        ("近处一格，四根线。", .38),
        ("沿着这束线，退到两倍远。", .46),
        ("面积扩大到四格。", .28),
        ("每格一根，场强变为四分之一。", .42),
        ("还是四根，通量不变。", .63),
    ],[
        ("面元倾斜，通量会变吗？", 1.89),
        ("沿电场方向，看投影。", .40),
        ("投影减半，通量也减半。", .45),
        ("场强，乘以投影面积。", .42),
        ("用面积矢量来写，就是点乘。", .61),
    ],[
        ("整个球面呢？", 1.89),
        ("把各块相加，得到场强乘球面积。", .41),
        ("约掉半径的平方，只看面内净电荷。", 1.45),
    ],
]
FPS = base.FPS


def subtitles(cues):
    # 结论性后半句按中文配音中逗号处的实际停顿单独出字。
    pauses={1:1.15,4:1.16,5:1.20,8:1.18,10:1.74,12:1.38,13:1.67}
    for n,(a,b,_,_,st) in enumerate(cues):
        if n in pauses:
            first,st=st.split("，")
            split=a+pauses[n]
            yield a,split-.12,first
            a=split
        yield a,b+.13,st


def soundtrack(cache):
    base.SCRIPT,base.TITLES,base.NAME=SCRIPT,TITLES,NAME
    asyncio.run(base.synthesize(cache))
    cues,frames=base.soundtrack(cache)
    captions=[f"{i}\n{base.stamp(a)} --> {base.stamp(b)}\n{st}\n"
              for i,(a,b,st) in enumerate(subtitles(cues),1)]
    (cache/(NAME+".srt")).write_text("\n".join(captions),encoding="utf8")
    return cues,frames


BG="060D19"
AQUA="55F9D6"
ICE="81D8FF"
SUN="FFD17F"
RED="FF5839"
R=2.85
HALF=.233
SOURCE=-2.97*X
CELLS=[(-1,1),(1,1),(-1,-1),(1,-1)]


def ray(u,v):
    # 方位角 u、纬度的正弦 v。球面元 r² du dv，展开后保面积。
    rho=sqrt(1-v*v)
    roll=.325
    z=rho*sin(u)
    return np.array([rho*cos(u),v*cos(roll)-z*sin(roll),v*sin(roll)+z*cos(roll)])


class Lens(space.Studio):
    """透视主镜头渐变到正交镜头。三个场景共用同一个深度缓冲区。"""
    def __init__(self):
        old=space.VERT
        space.VERT=old.replace("in vec3 vertex;", "uniform float lockView;\nin vec3 vertex;").replace(
            "ndc*depth+", "ndc*mix(depth,dist,lockView)+").replace(
            "(depth-1.)*1.031746-1.,depth);",
            "((depth-1.)*1.031746-1.)*mix(1.,dist/depth,lockView),mix(depth,dist,lockView));")
        try:
            super().__init__()
        finally:
            space.VERT=old

    def shot(self,center,scale,yaw,pitch,lock,color,ground):
        self.camera(center,scale,yaw,pitch,color,ground)
        self.lock=lock
        self.p['lockView']=lock

    def project(self,p):
        x,y,z=self.view @ p
        return self.center+np.array([x,-y])*space.F/(self.dist-z*(1-self.lock))

    def paint(self,c,a=1):
        if a<1: c.push_group()
        self.show(c,2000)
        if a<1:
            c.pop_group_to_source()
            c.paint_with_alpha(a)


@lru_cache(1)
def studio():
    return Lens()


def path(c,pts,col,a,w=2,closed=False):
    if a<.001: return
    c.move_to(*pts[0])
    for point in pts[1:]: c.line_to(*point)
    if closed: c.close_path()
    ink(c,col,a)
    c.set_line_width(w)
    c.stroke()


def dash(c,a,b,col,alpha,w=2):
    c.set_dash([9,10])
    line(c,a,b,col,alpha,w)
    c.set_dash([])


def glass(c,pts,col,a,w=3,opacity=.18):
    if a<.001: return
    face(c,pts,col,opacity*a)
    path(c,pts,col,.075*a,w*5,True)
    path(c,pts,col,a,w,True)


def text(c,s,p,size=40,col=WHITE,a=1,font="bold"):
    label(c,s,*p,size,col,a,font)


def tex(c,s,p,size=54,col=WHITE,a=1):
    text(c,s,p,size,col,a,"tex")


def point(c,p,a=1,k=1,col=AQUA):
    halo(c,p,48*k,col,.35*a)
    dot(c,p,14*k,BG,.85*a)
    dot(c,p,14*k,col,.88*a,2.35*k)
    dot(c,p,6.4*k,col,a)
    dot(c,p,3*k,WHITE,a)


def corners(at):
    return np.array([at(u,v) for u,v in [(-1,1),(1,1),(1,-1),(-1,-1)]])


def tile(c,at,opacity,split,marks,flash=0):
    # 同一组归一化参数用在球面和等面积平面上，线的交点始终跟随面元。
    t=np.linspace(-1,1,17)
    top=[at(u,1) for u in t]
    border=top+[at(1,-u) for u in t]+[at(-u,-1) for u in t]+[at(-1,u) for u in t]
    glass(c,border,SUN,opacity,3.7)
    if split>0:
        r=-1+2*split
        path(c,[at(u,0) for u in np.linspace(-1,r,16)],SUN,opacity,3)
        path(c,[at(0,-u) for u in np.linspace(-1,r,16)],SUN,opacity,3)
    for i,(u,v) in enumerate(CELLS):
        p=at(.5*u,.5*v)
        if split==1 and flash:
            f=span(flash,i*.16,i*.16+.50,.15)
            if f: face(c,corners(lambda h,k:at(.5*(u+h),.5*(v+k))),SUN,.23*f)
        point(c,p,opacity,marks)


def beam(s,c,t,q):
    # 四条代表线均占相同立体角。透视只用于开场定位，比较时正交锁定。
    orbit=fade(t,.10,q[0][1]+.6)
    expand=fade(t,q[2][0]+.15,q[2][1]-.39)
    flatten=fade(t,q[2][1]-.02,q[3][0]+.82)
    compare=fade(t,q[3][0]+.18,q[3][1]-.05)
    near=fade(t,q[1][0]-.08,q[1][0]+.44)
    lock=fade(t,q[0][1]-.36,q[0][1]+.72)
    s.shot((944,465),227,.23+.65*orbit,.31-.29*orbit,lock,MINT,-1.81)
    r=R*(1+expand)
    x=s.project(SOURCE)
    def on_sphere(length,u,v):
        return s.project(SOURCE+length*ray(u*HALF,v*HALF))
    if flatten<1:
        s.charge(SOURCE,.23,RED)
        # 锥边只描轮廓，电场线用实心青色箭头。
        for u,v in CELLS:
            d=ray(.5*u*HALF,.5*v*HALF)
            length=R*(1.31+.94*expand)*(.76+.24*fade(t,0,1.10))
            s.rod(SOURCE,SOURCE+length*d,.0105,AQUA,.97)
            s.rod(SOURCE+(length-.154)*d,SOURCE+length*d,.041,AQUA,1,0)
            s.rod(SOURCE+1.63*d,SOURCE+1.80*d,.037,AQUA,.99,0)
        cone=1-fade(flatten,.01,.62)
        s.paint(c,cone)
        rim=[CELLS[i] for i in (0,1,3,2)]
        for i,(u,v) in enumerate(rim):
            end=on_sphere(r,u,v)
            nxt=on_sphere(r,*rim[(i+1)%4])
            face(c,[x,end,nxt],AQUA,cone*(.035 if i%2 else .050))
            dash(c,mix(x,end,.115),end,ICE,.43*cone,1.65)
        halo(c,x,95,RED,.19*cone)
        text(c,"正点电荷",x+[0,103],31,CORAL,cone)
        y=877
        end=on_sphere(r,0,0)[0]
        k=cone*near
        line(c,(x[0],y),(end,y),SOFT,.8*k,2)
        for u in (x[0],end): line(c,(u,y-13),(u,y+13),SOFT,k,3)
        if expand==0 or expand==1:
            tex(c,"r" if expand==0 else "2r",((x[0]+end)/2,y+35),47,WHITE,k)
        if expand==0:
            text(c,"1 格", (s.center[0]-91,181),47,SUN,near)
            title=fade(t,q[1][0]+.78,q[1][0]+1.27)
            text(c,"4 根", (s.center[0]+50,181),47,AQUA,title)
        p=on_sphere(R,0,0)
        if t<q[1][0]:
            text(c,"同一束电场线", (p[0],166),39,WHITE,span(t,.30,q[1][0]-.10,.4))
    # 横向展开两片球面。保留近处的参照物，交点不会随切镜消失。
    def near_at(u,v):
        return mix(on_sphere(R,-u,v),np.array([505+119*u,465-119*v]),flatten)
    def far_at(u,v):
        return mix(on_sphere(r,-u,v),np.array([1375+238*u,465-238*v]),flatten)
    if expand>0:
        tile(c,near_at,fade(expand,0,.26)*(.44+.56*flatten),0,.74+.40*flatten)
    flash=fade(t,q[3][1]-.22,q[4][0]+1.30)
    tile(c,far_at,fade(t,.02,.56),compare,.91+.33*flatten,flash)
    if flatten>0:
        key=fade(flatten,.45,.95)
        tex(c,"r",(505,144),66,WHITE,key)
        tex(c,"2r",(1375,144),66,WHITE,key)
        text(c,"球面等面积展开  ·  每根线代表相同的通量",(960,65),30,SOFT,key)
        for x0,n in [(505,1),(1375,4)]:
            text(c,f"{n} 格",(x0,767),48,SUN,key if n==1 else compare)
        a=fade(t,q[4][0],q[4][0]+.31)
        b=fade(t,q[4][0]+.97,q[4][0]+1.6)
        flux=fade(t,q[5][0],q[5][0]+.84)
        old=1-fade(flux,0,.36)
        new=fade(flux,.45,.96)
        text(c,"每格 4 根",(505,849),42,AQUA,key*old)
        text(c,"每格 1 根",(1375,849),42,AQUA,a*old)
        for x0 in (505,1375):
            text(c,"共 4 根",(x0,849),42,AQUA,new)
        arrow(c,(804,465),(1036,465),SOFT,key*.9,4,21)
        text(c,"距离加倍",(918,389),37,WHITE,key*old)
        text(c,"场强变为",(918,532),35,MINT,b*old)
        tex(c,r"\frac{1}{4}",(918,628),80,AQUA,b*old)
        flux=fade(t,q[5][0]+.54,q[5][0]+1.42)
        text(c,"通量不变",(918,378),50,MINT,fade(flux,.66,1))
        from_shape(c,corners(near_at),r"\Phi_1",(832,561),flux,ICE,54)
        from_shape(c,corners(far_at),r"\Phi_2",(1004,561),flux,ICE,54)
        tex(c,"=",(918,561),55,WHITE,fade(flux,.65,1))



@lru_cache(None)
def pixels(symbol,size):
    """按各行的墨迹宽度取样，保持字形内部左右次序。"""
    m=glyph(symbol,size,"tex")
    h,w=m.get_height(),m.get_width()
    data=np.frombuffer(m.get_data(),np.uint8).reshape(h,-1)[:,:w]
    y,x=np.nonzero(data>110)
    sel=np.linspace(0,len(x)-1,1600,dtype=int)
    rows=sel.reshape(40,40)
    ordered=np.take_along_axis(rows,np.argsort(x[rows],axis=1),axis=1).ravel()
    return np.column_stack((x[ordered]-w/2,y[ordered]-h/2))


def from_shape(c,shape,symbol,dest,k,col,size=78):
    """面元、场强箭头和投影的复制品连续收束为各自的符号。"""
    if k<=0: return
    dest=np.array(dest)
    if k<1:
        points=pixels(symbol,size)
        # 将同一行的点顺序对应到面元或箭头的横切片。
        v=np.arange(len(points))/len(points)
        u=(np.arange(len(points))%40)/39
        if len(shape)==2:
            p,q=shape
            d=q-p
            n=np.array([-d[1],d[0]])/np.linalg.norm(d)
            width=np.where(u>.78,22*(1-u)/.22,8)
            start=p+u[:,None]*d+((2*v-1)*width)[:,None]*n
        else:
            A,B,C,D=shape
            start=A+u[:,None]*(B-A)+v[:,None]*(D-A)
        pathpoints=mix(start,points+dest,k)
        pathpoints[:,1]+=sin(pi*k)*56
        ink(c,col,span(k,0,1,.12)*.91)
        for x,y in pathpoints: c.rectangle(x-1.3,y-1.3,2.6,2.6)
        c.fill()
    tex(c,symbol,dest,size,col,fade(k,.78,1))


def arc(c,s,p,r,theta,col,a):
    path(c,[s.project(p+r*(cos(h)*X+sin(h)*Y)) for h in np.linspace(0,theta,41)],col,a,3)


def tilt(s,c,t,q):
    base_t=q[6][0]
    swing=fade(t,base_t-.16,q[6][1]+.90)
    lock=fade(t,q[6][1]-.54,q[6][1]+.76)
    turn=fade(t,q[7][0]+.04,q[7][1]-.04)
    theta=turn*pi/3
    measure=fade(t,q[8][0],q[8][0]+.35)
    deriv=fade(t,q[9][0]-.43,q[9][0]-.08)
    s.shot((912,431),254,-.34-.38*swing,.29-.14*swing,lock,ICE,-1.68)
    P=-1.16*X
    T=1.71*X
    N=cos(theta)*X+sin(theta)*Y
    U=-sin(theta)*X+cos(theta)*Y
    def plate(u,v): return P+.83*(v*U+u*Z)
    def shadow(u,v): return T+.83*(v*cos(theta)*Y+u*Z)
    # 过面元各点沿电场方向投射，投影的高度严格乘 cos(theta)。
    A=corners(lambda u,v:s.project(plate(u,v)))
    B=corners(lambda u,v:s.project(shadow(u,v)))
    flat=corners(lambda u,v:s.project(T+.83*(v*Y+u*Z)))
    E_end=P+1.88*X
    S_end=P+1.17*N
    normal=fade(turn,.12,.7)
    trace=fade(t,q[7][0]-.04,q[7][0]+.55)
    # 只转动面元。背景电场线的方向和疏密保持不变。
    for v in (-.75,-.25,.25,.75):
        b=T+.83*(v*Y-.38*Z)
        s.arrow(b-5.27*X,b+.60*X,MINT,.010,.57)
    s.arrow(P-1.76*X,P-.14*X,AQUA,.021,.88)
    s.arrow(P,E_end,AQUA,.033)
    s.arrow(P,S_end,SUN,.028,normal)
    s.paint(c)
    if turn>0:
        for i in range(4):
            dash(c,flat[i],flat[(i+1)%4],SOFT,.53*turn,2.2)
    for p,z in zip(A,B):
        dash(c,p,z,ICE,.30+.52*trace,2)
    glass(c,A,SUN,1,4,.26)
    glass(c,B,ICE,.84,4,.27)
    for i in range(-3,4):
        u=i/4
        line(c,s.project(plate(u,1)),s.project(plate(u,-1)),SUN,.32,1.8)
        line(c,s.project(plate(1,u)),s.project(plate(-1,u)),SUN,.32,1.8)
        line(c,s.project(shadow(u,1)),s.project(shadow(u,-1)),ICE,.36,1.7)
    point(c,s.project(P),1,.68,WHITE)
    arc(c,s,P,.55,theta,WHITE,normal)
    A0,A1=s.project(P),s.project(E_end)
    theta_pos=s.project(P+.78*(cos(theta/2)*X+sin(theta/2)*Y))
    text(c,"面元",(450,109),39,SUN)
    text(c,"沿电场方向的投影",(1358,109),39,ICE)
    text(c,"局部近似匀强电场",(399,713),29,SOFT,1-deriv)
    if not turn:
        text(c,"电场方向",s.project(P-1.26*X)+[-15,-60],36,AQUA,1-trace)
    if normal:
        tex(c,r"\theta",theta_pos,40,WHITE,normal)
        tex(c,r"\hat{\mathbf{n}}",s.project(S_end)+[32,-17],43,SUN,normal)
        text(c,"法线",s.project(S_end)+[95,-17],32,SUN,normal)
    tex(c,r"\mathbf{E}",A1+[-12,40],46,AQUA,.95)
    if measure:
        x=max(flat[:,0])+52
        y=s.project(T)[1]
        a=measure*(1-deriv)
        text(c,"投影面积",(x+85,y-55),32,ICE,a)
        tex(c,r"\times\,\frac{1}{2}",(x+85,y+37),75,ICE,a)
        tex(c,r"60^\circ",theta_pos+[38,-44],43,WHITE,a)
    # 先从通量的蓝色截面中收取 dΦ，再将场强箭头和金色面元变成 E、dS。
    y=825
    combine=fade(t,q[10][0]+.43,q[10][1]-.48)
    flux=fade(t,q[8][0]+1.01,q[8][1]-.04)
    ef=fade(t,q[9][0]-.06,q[9][0]+.74)
    area=fade(t,q[9][0]+.76,q[9][1]-.31)
    cs=fade(t,q[9][0]+1.16,q[9][1]+.19)
    from_shape(c,B,r"d\Phi",(608+76*combine,y),flux,ICE,82)
    if flux>0:
        tex(c,r"\times\,\frac{1}{2}",(806,y),75,ICE,fade(flux,.75,1)*(1-deriv))
    tex(c,"=",(755+80*combine,y),81,WHITE,ef)
    ex=864+86*combine
    from_shape(c,[A0,A1],"E",(ex,y),ef,AQUA,84)
    sx=994+144*combine
    from_shape(c,A,r"dS",(sx,y),area,SUN,80)
    if cs:
        factor=mix(theta_pos,np.array([1220.,y]),cs)
        factor=mix(factor,np.array([1029.,y]),combine)
        factor[1]-=85*sin(pi*combine)
        tex(c,r"\cos\theta",factor,round(38+38*cs-50*combine),WHITE,
            fade(cs,.15,.32)*(1-fade(combine,.24,.75)))
    if combine:
        # 法向箭头带入 dS，点乘代替夹角的余弦。
        arrow(c,(ex-21,y-47),(ex+24,y-47),AQUA,combine,4,15)
        tip=s.project(S_end)
        a=mix(A0,np.array([sx+1,y-47]),combine)
        b=mix(tip,np.array([sx+46,y-47]),combine)
        arrow(c,a,b,SUN,combine,4,15)
        dot(c,(1029,y+2),8,WHITE,fade(combine,.50,.86))



def radial(i,j):
    u,v=TAU*i/22,pi*(j/12-.5)
    return np.array([cos(v)*cos(u),sin(v),cos(v)*sin(u)])


@lru_cache(1)
def facets():
    # 球壳网格与着色器经纬线重合，亮起的先后由相对起点的球心角决定。
    seed=radial(1.5,7.5)
    cells=[]
    for i in range(22):
        for j in range(12):
            d=radial(i+.5,j+.5)
            cell=corners(lambda u,v:radial(i+.5+.5*u,j+.5+.5*v))
            cells.append((d,cell,np.arccos(np.clip(seed@d,-1,1))/pi))
    return cells


def total(s,c,t,q):
    start=q[12][0]
    sub=q[13][0]
    orb=fade(t,q[11][0]-.20,start-.33)
    lock=fade(t,q[11][1],start-.39)
    s.shot((960,440),200,-.20+.57*orb,.20,lock,BLUE,-1.66)
    rad=1.30
    d=radial(1.5,7.5)
    A=s.project(rad*d)
    B=s.project((rad+.81)*d)
    sphere=fade(t,start,start+1.58)
    s.charge(O,.222,RED)
    s.shell(O,np.full(3,rad),ICE,.96)
    s.arrow(rad*d,(rad+.81)*d,AQUA,.031)
    for i in range(1,22,3):
        for j in (3,6,9):
            direction=radial(i+.5,j+.5)
            if abs(direction@s.view[2])>.91: continue
            s.arrow(.24*direction,1.62*direction,MINT,.012,.18+.32*sphere,3)
    s.paint(c)
    halo(c,s.center,102,RED,.22)
    dash(c,s.center+.25*(A-s.center),A,SUN,.94,3)
    tex(c,"r",mix(s.center,A,.61)+[0,29],42,SUN)
    tex(c,"Q",s.center+[-62,48],47,CORAL)
    tex(c,"E",B+[21,-20],48,AQUA)
    for normal,cell,dist in facets():
        first=dist<.001
        if not first and (not sphere or normal@s.view[2]<.05): continue
        corners2=np.array([s.project(rad*v) for v in cell])
        if first:
            patch=corners2
            glass(c,patch,SUN,1,3.4,.46)
        else:
            k=fade(sphere,.78*dist,.78*dist+.19)
            glass(c,corners2,SUN,k*(.29+.55*sin(pi*k)),1.65,.28)
    text(c,"点电荷位于球心",(960,88),39,WHITE,1-fade(t,start-.16,start+.14))
    text(c,"球面上场强大小相等，方向沿外法线",(960,88),38,WHITE,
         span(t,start+.14,sub-.98,.29))
    text(c,"代入点电荷的场强",(960,88),39,AQUA,span(t,sub-.98,sub+1.60,.30))
    text(c,"高斯定律",(960,88),48,ICE,fade(t,sub+1.6,sub+2.12))
    tex(c,r"d\Phi",A+[82,31],49,ICE,1-fade(t,start,start+.59))

    # 由一个小面元推广到整个球面，再把 E 换成点电荷场强的表达式。
    y=813
    collect=fade(t,start+.28,start+1.20)
    e=fade(t,start+.89,start+1.8)
    area=fade(t,start+1.37,start+2.24)
    plug=fade(t,sub-.86,sub+.05)
    cancel=fade(t,sub+.26,sub+1.44)
    close=fade(t,sub+1.55,sub+2.36)
    left=658-100*plug+249*close
    mid=864-10*plug+188*close
    right=1091+115*plug
    from_shape(c,patch,r"\Phi",(left,y),collect,ICE,78)
    tex(c,"=",(left+109,y),72,WHITE,fade(collect,.72,1))
    if plug<.44:
        c.push_group()
        from_shape(c,[A,B],"E",(mid,y),e,AQUA,77)
        c.pop_group_to_source()
        c.paint_with_alpha(1-fade(plug,.04,.44))
    if close<.23:
        c.push_group()
        tex(c,r"\times",(972+111*plug,y),60,WHITE,fade(area,.70,1))
        from_shape(c,patch,r"4\pi",(right,y),area,SUN,70)
        from_shape(c,patch,"r^2",(right+119,y-5),area,SUN,70)
        c.pop_group_to_source()
        c.paint_with_alpha(1-fade(close,0,.23))
    if plug>0:
        k=fade(plug,.45,1)
        w=145-78*close
        # Q 从球心移入分子，面积中的 r² 与场强分母的 r² 一起消掉。
        tex(c,"Q",mix(s.center+[-62,48],np.array([mid,y-47]),plug),65,CORAL,fade(plug,.22,.54))
        line(c,(mid-w*k,y),(mid+w*k,y),AQUA,k,4)
        tex(c,r"\varepsilon_0",(mid,y+43),64,AQUA,k)
        rem=k*(1-fade(close,0,.21))
        tex(c,r"4\pi",(854-93,y+43),59,AQUA,rem)
        tex(c,"r^2",(854+94,y+38),59,AQUA,rem)
        for x0,y0,width,h in [(948,y+38,35,28),(1325,y-5,42,33),
                              (761,y+43,41,27),(1206,y,50,35)]:
            p=np.array([x0-width,y0+h])
            r=np.array([x0+width,y0-h])
            f=fade(cancel,0,.63) if x0 in (948,1325) else fade(cancel,.59,1)
            if f: line(c,p,mix(p,r,f),CORAL,rem,5)


def draw(c,t,cues,duration):
    first=cues[6][0]-.25
    second=cues[11][0]-.24
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    ink(c,BG)
    c.paint()
    scene=beam if t<first else tilt if t<second else total
    scene(studio(),c,t,cues)
    ink(c,BG,max(1-fade(abs(t-x),0,.21) for x in [0,first,second,duration]))
    c.paint()
    for a,b,st in subtitles(cues):
        if a-.04<t<b: base.subtitle(c,st,t-a,b-.13-t)


def render(cache):
    cues,frames=soundtrack(cache)
    base.draw=draw
    with base.tempconfig({"media_dir":str(cache),"pixel_width":1920,"pixel_height":1080,
                          "frame_rate":FPS,"disable_caching":True,"renderer":"cairo",
                          "output_file":NAME,"progress_bar":"none"}):
        scene=base.Electrostatics(cues,frames/FPS)
        scene.render()
        movie=scene.renderer.file_writer.movie_file_path
    subprocess.run([base.imageio_ffmpeg.get_ffmpeg_exe(),"-hide_banner","-loglevel","error",
                    "-y","-i",str(movie),"-i",str(cache/"voice.wav"),
                    "-c:v","copy","-c:a","aac","-b:a","128k","-ar","48000",
                    "-movflags","+faststart",str(base.ROOT/(NAME+".mp4"))],check=True)
    for suffix in (".srt","-narration.txt"):
        (base.ROOT/(NAME+suffix)).write_bytes((cache/(NAME+suffix)).read_bytes())


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as folder:
        render(Path(folder))
