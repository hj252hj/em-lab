"""静电场 v3 · Python 3.11，Manim CE 0.19，ModernGL 3.3。运行 python ch2_derivation_v3.py。
沿用第二章原片的 Manim 场景、章节标题、语音和字幕合成。每种量单独归一化。
真空中的正点电荷，忽略试探电荷的反作用。光点表示场线方向，不代表电荷流。
"""
from functools import lru_cache
from math import pi, sin, cos, sqrt
from pathlib import Path
import tempfile

import cairo
import numpy as np

import ch2_derivation as base
from space_v3 import Studio, O, X, Y, Z, TAU, TOP, H
from ch1_derivation import (WHITE, SOFT, MINT, BLUE, GOLD, CORAL, VIOLET,
                            fade, span, mix, label, equation, line, dot, halo, ink)

NAME = "ch2-derivation-v3"
SCRIPT = [
    [
        ("绕着正电荷看，电场线向四面八方伸展。", .50),
        ("放一个小正电荷，试试它受到的力。", .47),
        ("距离是一，把这时的力记作四份。", .55),
        ("把距离拉到二，力只剩一份。", .56),
        ("距离加倍，力变为四分之一。", .54),
        ("实验还发现，力正比于两个电荷量的乘积。", .38),
        ("合起来，就是库仑定律。", .63),
        ("用力除以试探电荷的电量，就得到场强。", .63),
        ("距离加倍，场强也从四份减到一份。", .63),
        ("两个电荷在同一点产生的场强，怎么加？", .47),
        ("把两支箭头首尾相接。", .47),
        ("从起点指向终点，就是合场强。", .95),
    ],[
        ("用球面包住电荷，看电场怎样穿过球面。", .45),
        ("这里每一小块的通量，等于场强乘以面积。", .47),
        ("把各小块的通量相加，总通量记作一份。", .51),
        ("现在，把半径扩大一倍。", .48),
        ("场强变为四分之一，面积变为四倍。", .49),
        ("两者相乘，通量还是一份。", .54),
        ("把球面拉长，通量也不变。", .55),
        ("面内电荷量加倍，通量变成两份。", .58),
        ("单看面外的电荷，场线一进一出。", .41),
        ("正负抵消，净通量为零。", .49),
        ("总通量等于面内净电荷量，除以真空介电常数。", .39),
        ("这就是高斯定律。", .93),
    ],[
        ("让正试探电荷顺着电场线移动。", .46),
        ("电场力做的功除以电量，就是电位的下降量。", .55),
        ("选无穷远为电位零点。", .37),
        ("把场强从这里沿径向积到无穷远，就得到电位。", .62),
        ("距离是一，电位记作两份。", .50),
        ("距离变成二，电位是一份。", .51),
        ("距离变成四，电位只剩半份。", .54),
        ("电位与距离成反比。", .50),
        ("沿同一个球壳移动，电位不变，电场力不做功。", .47),
        ("所以，电场线垂直于等位面。", .42),
        ("梯度指向电位升高最快的方向。", .40),
        ("电场方向相反，所以公式里有个负号。", 1.08),
    ],
]
base.SCRIPT, base.NAME = SCRIPT, NAME


RED, AMBER = "FF593C", "FFBC30"
CENTER = 1480
UNIT = np.ones(3)

# 以初始距离为长度单位。F、E 各用初值的四分之一为一份，U 用初值的一半。
def levels(r):
    return 4/r**2, 2/r


def focus(c, text, alpha, y=338, color=WHITE, size=42):
    label(c,text,CENTER,y,size,color,alpha,"bold",maxw=690)


def math(c,expr,a,y=535,col=WHITE,size=77):
    equation(c,expr,y,size,a,col,CENTER,680)


def value(c,name,n,col,a,caption=""):
    if a<.001: return
    focus(c,name,a,316)
    halo(c,(CENTER,512),280,col,.115*a)
    label(c,("0","1","2","4",r"\frac{1}{2}")[(0,1,2,4,.5).index(n)],
          CENTER-35,510,152 if n==.5 else 176,col,a,"tex")
    label(c,"份",CENTER+80,548,48,col,a,"bold")
    # 每一条代表一份。半份保留半段底线。
    width=115
    start=CENTER-max(n,1)*width/2
    for i in range(max(1,int(n))):
        x=start+i*width+7
        line(c,(x,668),(x+101,668),SOFT,.23*a,13)
        if n: line(c,(x,668),(x+101*min(n,1),668),col,a,13)
    if caption: focus(c,caption,a,778,SOFT,33)


def tag(c,s,p,col,a=1,size=40,kind="tex"):
    base.tag(c,s,*p,col,a,size,kind)


def distance(c,A,B,text,a):
    if a<.001: return
    x,y=A; u,v=B
    y=max(y,v)+100
    for h in (x,u): line(c,(h,y-16),(h,y+16),SOFT,a,2.8)
    line(c,(x,y),(u,y),SOFT,a,2.8)
    tag(c,text,((x+u)/2,y+45),WHITE,a,39)


@lru_cache(None)
def directions(count,shift=0.):
    # 等立体角取样，视点转动时方向仍固定在三维世界坐标上。
    i=np.arange(count)
    h=(i+.5)*2/count-1
    az=i*pi*(3-sqrt(5))+shift
    r=np.sqrt(1-h*h)
    return np.column_stack((r*np.cos(az),h,r*np.sin(az)))


def field(s,t,reach,a=1,n=52,radii=None,extra=0.,col=MINT,reserve=False):
    if a<.001: return
    for k,v in enumerate(directions(n,extra)):
        if reserve and v[0]>0 and abs(.986*v[1]-.169*v[2])<.15*v[0]:
            continue
        w=1/s.zoom
        s.rod(O,v*reach,w*1.03,col,.67*a,kind=3)
        head=reach*(.64+.14*sin(2.1*k))
        s.rod(v*head,v*(head+19*w),6.2*w,col,.95*a,0,3)
        p=(t*.249+k*.618)%1
        s.ball(v*reach*p,w*(2.6+1.4*p),col,a*span(p,.08,1,.11))
        if radii is not None:
            hit=1/np.linalg.norm(v/radii)
            s.ball(v*hit,w*4.1,col,.84*a)


def coulomb(s,c,t,u):
    if u>=9:
        superpose(s,c,t,u-9)
        return
    slide=fade(u,.66,1.24)
    scale=mix(192,246,slide)
    s.camera((mix(960,365,slide),510),scale,
             mix(-1.02,0,fade(u,0,1.26)),.17+.22*sin(pi*min(u/1.4,1)),MINT,-384/scale)
    s.charge(O,mix(.36,.222,slide),RED)
    reach=mix(3.13,2.46,slide)*(.45+.55*fade(t,0,1.05))
    field(s,t,reach,1-.5*slide,66,reserve=True)
    f=fade(u,1.14,1.47)
    move=fade(u,3.035,3.41)-fade(u,7.69,8.04)+fade(u,8.43,8.65)
    r=1+move
    p=r*X
    s.charge(p,.122*f,AMBER)
    E=fade(u,7.22,7.5)
    tint=GOLD if E<.5 else MINT
    power=levels(r)[0]
    length=power*.318*fade(u,1.5,1.77)
    start=p+.132*X
    s.arrow(start,start+X*length,tint,.029)
    s.show(c,mix(1930,1200,slide))
    A,B=s.project(O),s.project(p)
    tag(c,"Q",A+[-54,-82],CORAL,slide,45)
    tag(c,"q",B+[0,-65],GOLD,f,42)
    tag(c,r"\mathbf{F}" if E<.5 else r"\mathbf{E}",
        s.project(start+X*(length*.6))+[8,-51],tint,fade(u,1.60,1.82),42)
    m=1 if move==0 else 2
    distance(c,A,B,"r" if u<2.08 or 0<move<1 else f"r={m}",f)
    focus(c,"正试探电荷",span(u,1.45,2,.14),466,GOLD,49)
    focus(c,"金色箭头表示受力",span(u,1.63,2,.12),572,SOFT,34)
    if u<4:
        a=span(u,2.12,3.025,.125)+span(u,3.43,4,.12)
        value(c,"试探电荷受力",levels(m)[0],GOLD,a,f"距离为{'一' if m==1 else '二'}")
    elif u<5:
        for i in range(2):
            a=span(u,4+.14*i,5,.12)
            y=321+151*i
            equation(c,f"r={i+1}",y,46,a,WHITE,1215)
            base.arrow(c,(1314,y),(1314+302/(i+1)**2,y),GOLD,a,11,31)
            label(c,("4 份","1 份")[i],1746,y,45,GOLD,a,"bold")
        math(c,r"F\propto\frac{1}{r^2}",span(u,4.39,5,.14),681,MINT)
    elif u<7:
        focus(c,"电荷量的乘积",span(u,5,6,.13))
        math(c,r"F\propto |Qq|",span(u,5.27,6,.15),514,GOLD)
        math(c,r"F\propto\frac{1}{r^2}",span(u,5,6,.12),714,MINT,63)
        focus(c,"库仑定律",span(u,6,7,.12),301)
        math(c,r"F=k\frac{|Qq|}{r^2}",span(u,6.12,7,.12),516,GOLD,88)
        math(c,r"k=\frac{1}{4\pi\varepsilon_0}",span(u,6.4,7,.15),743,SOFT,56)
    elif u<8:
        focus(c,"单位正电荷所受的力",span(u,7,8,.14),276)
        math(c,r"\mathbf{E}=\frac{\mathbf{F}}{q}",span(u,7.18,8,.14),445,MINT,78)
        math(c,r"E=\frac{kQ}{r^2}",span(u,7.48,8,.11),633,WHITE,58)
    else:
        value(c,"电场强度",levels(m)[0],MINT,span(u,8.05,8.43,.09)+span(u,8.65,9,.08))


SOURCES=np.array([[-1.08,.81,0],[-1.08,-.81,0]])


@lru_cache(None)
def lines():
    # 弧长参数化，沿两点电荷合场的方向作中点积分。
    def unit(p):
        d=p[:,None]-SOURCES
        v=(d/np.linalg.norm(d,axis=2,keepdims=True)**3).sum(axis=1)
        return v/np.linalg.norm(v,axis=1,keepdims=True)
    paths=[np.repeat(SOURCES,23,axis=0)+.15*np.vstack((directions(23),directions(23,1.1)))]
    for i in range(64):
        p=paths[-1]
        paths.append(p+.049*unit(p+.0245*unit(p)))
    return np.stack(paths,axis=1)


def superpose(s,c,t,u):
    # 两个电场矢量共面，合成时相机转正，让长度和角度可直接比较。
    s.camera((554,517),232,-.53*(1-fade(u,0,.78)),.24*(1-fade(u,0,.74)),MINT,-1.6)
    for i,source in enumerate(SOURCES):
        s.charge(source,.184,RED)
        color=(MINT,BLUE)[i]
        xyz=lines()[23*i:23*(i+1)]
        s.paths(xyz,color,.0037,.46)
        for k,curve in enumerate(xyz):
            j=16+k%13
            s.rod(curve[j],curve[j+2],.022,color,.62,0,3)
            d=((t*.22+k*.618)%1)*63
            s.ball(mix(curve[int(d)],curve[int(d)+1],d%1),.012,color,.8*span(d,0,63,7))
        s.rod(source,O,.004,SOFT,.55)
    s.ball(O,.027,WHITE)
    a,b=-SOURCES*.854
    h=fade(u,1.16,1.70)
    z=fade(u,2.22,2.59)
    s.arrow(O,a*fade(u,.21,.46),MINT,.02)
    s.arrow(h*a,h*a+b*fade(u,.47,.72),BLUE,.02)
    if h:
        s.rod(O,b,.004,BLUE,.43*h)
        s.rod(b,b+a,.004,BLUE,.43*h)
    s.arrow(O,(a+b)*z,GOLD,.026)
    s.show(c)
    for i,v in enumerate(SOURCES):
        tag(c,"Q_"+str(i+1),s.project(v)+[-80,0],CORAL,1)
    tag(c,"P",s.project(O)+[-19,-43],WHITE,1)
    tag(c,r"\mathbf{E}_1",s.project(.6*a)+[-20,48],MINT,fade(u,.4,.54),41)
    tag(c,r"\mathbf{E}_2",s.project(.6*b+h*a)+[43,35],BLUE,fade(u,.63,.75),41)
    tag(c,r"\mathbf{E}",s.project((a+b)*.52)+[0,-52],GOLD,z,46)
    focus(c,"同一点的两个场强",span(u,.28,1,.15),468)
    focus(c,"箭头的长度和方向都要保留",span(u,1,2,.17),471,WHITE,39)
    focus(c,"首尾相接",span(u,1.44,2,.14),580,BLUE,49)
    focus(c,"电场的叠加原理",fade(u,2.09,2.37),365)
    math(c,r"\mathbf{E}=\mathbf{E}_1+\mathbf{E}_2",fade(u,2.55,2.75),550,GOLD,72)




def outside(s,c,t,u):
    # 球心在原点，面外电荷距球心 2R。每条射线的两根分别为穿入、穿出点。
    R=1.39
    src=-2*R*X
    s.camera((689,527),187,mix(-.24,.24,fade(u,0,1.64)),.19,BLUE,-1.83)
    s.charge(src,.197,RED)
    s.shell(O,R*UNIT,BLUE,.93)
    enter=fade(u,.29,.49)
    leave=fade(u,.54,.76)
    for i in range(18):
        angle=TAU*i/18
        v=cos(angle)*Y+sin(angle)*Z
        theta=(.32,.46,.505)[i%3]
        d=cos(theta)*X+sin(theta)*v
        w=sqrt(R*R-(2*R*sin(theta))**2)
        lo,hi=2*R*cos(theta)-w,2*R*cos(theta)+w
        far=4.75*R
        a,b=src+d*lo,src+d*hi
        s.rod(src,a,.006,BLUE,.80,kind=3)
        s.rod(a,b,.005,MINT,.56*enter,kind=3)
        s.rod(b,src+far*d,.006,GOLD,.89*leave,kind=3)
        s.rod(a-.13*d,a,.036,BLUE,enter,0)
        s.rod(b,b+.13*d,.036,GOLD,leave,0)
        path=mix(.45,lo,fade(u,.11,.43))
        path=mix(path,hi,fade(u,.43,.68))
        path=mix(path,far,fade(u,.68,1.04))
        if u>1.04:
            path=far*((t*.31+i*.618)%1)
        s.ball(src+d*path,.024,WHITE,span(path,.25,far,.48))
    s.show(c,1165)
    tag(c,"面外电荷",s.project(src)+[0,-91],CORAL,1,33,"bold")
    tag(c,"穿入",s.project(-R*X)+[-55,-234],BLUE,enter,36,"bold")
    tag(c,"穿出",s.project(R*X)+[22,-234],GOLD,leave,36,"bold")
    focus(c,"只看面外电荷",span(u,.05,1,.12),335)
    focus(c,"穿入为负",span(u,.34,1,.09),494,BLUE,47)
    focus(c,"穿出为正",span(u,.64,1,.09),625,GOLD,47)
    value(c,"面外电荷的净通量",0,MINT,fade(u,1.18,1.52),"穿入、穿出相互抵消")


def gauss(s,c,t,u):
    # 面元和求和各用一句，共用球面静止的这个镜头。
    u=u if u<1 else (u+1)/2 if u<3 else u-1
    if 7<=u<9:
        outside(s,c,t,u-7)
        return
    result=u>=9
    r=1+fade(u,2.08,2.73)
    deform=fade(u,5.03,5.61)
    twice=0 if result else fade(u,6.11,6.34)
    yaw=-.66+.91*fade(u,0,1.26)+.32*fade(u,1.3,2.85)-.75*fade(u,4.65,6.4)
    if result: yaw=-.46+.93*fade(u,9,10.82)
    s.camera((561,531),153,yaw,.23+.11*sin(u*1.15),BLUE,-2.24)
    radii=r*np.array([1+.37*deform,1-.29*deform,1-.22*deform])
    op=fade(u,.11,.53)
    s.shell(O,radii,BLUE,op)
    s.charge(O,.267+.045*twice,RED)
    field(s,t,3.38,.95,46,radii if op>.85 else None)
    if twice: field(s,t,3.38,twice*.94,46,radii,pi)
    s.patch=span(u,.71,1.7,.22)
    v=np.array([.56,.56,.78])
    v/=np.linalg.norm(v)
    s.arrow(r*v,r*v+.70*v,GOLD,.024,s.patch)
    s.show(c)
    tag(c,r"Q_{\rm in}" if result else ("2Q" if twice>.5 else "Q"),
        s.project(O)+[-65,69],CORAL,fade(u,.26,.48),43)
    tag(c,r"\Delta S",s.project(r*v)+[73,-35],GOLD,s.patch,40)
    if u<3:
        a=span(u,.65,1.50,.16)
        focus(c,"正对电场的一小块球面",a,365)
        math(c,r"\Delta\Phi=E\,\Delta S",span(u,1.16,1.50,.08),543,GOLD,64)
        value(c,"球面总通量",1,GOLD,span(u,1.50,3,.12))
        math(c,r"\Phi=E\cdot 4\pi r^2",span(u,1.66,3,.12),790,WHITE,56)
        a=span(u,1.57,2.05,.13)+span(u,2.74,3,.085)
        tag(c,r"r=1" if r==1 else "r=2",s.project(O)+[r*153+90,60],WHITE,a,42)
    elif u<5:
        a=span(u,3,4,.11)
        focus(c,"半径加倍",a,300)
        math(c,r"E\ \times\ \frac{1}{4}",span(u,3.12,4,.1),463,MINT,73)
        math(c,r"S\ \times\ 4",span(u,3.54,4,.12),670,BLUE,77)
        focus(c,"总通量仍是 1 份",span(u,4.31,5,.12),724,GOLD,51)
        math(c,r"\Phi=\frac{kQ}{r^2}\cdot4\pi r^2",span(u,4,5,.11),367,WHITE,67)
        math(c,r"=\frac{Q}{\varepsilon_0}",span(u,4.21,5,.11),547,MINT,67)
    elif u<7:
        value(c,"闭合面总通量",1,GOLD,span(u,5,6.11,.1),"形状改变，面内电荷量不变")
        value(c,"闭合面总通量",2,GOLD,span(u,6.38,7,.13),"面内电荷量加倍")
    else:
        focus(c,"闭合面上的总通量",span(u,9.02,10,.14),287)
        focus(c,"高斯定律",fade(u,10,10.25),287,BLUE,53)
        math(c,r"\Phi=\oiint_S \mathbf{E}\cdot\hat{\mathbf{n}}\,dS",
             fade(u,9.13,9.36),460,WHITE,62)
        math(c,r"=\frac{Q_{\rm in}}{\varepsilon_0}",fade(u,9.49,9.71),644,GOLD,79)
        focus(c,"只取闭合面内的净电荷量",fade(u,9.7,9.83),812,SOFT,33)



def work(s,c,t,u):
    s.camera((303,546),242,-.42*(1-fade(u,0,.71)),.17,VIOLET,-1.45)
    s.charge(O,.193,RED)
    field(s,t,2.5,.54,47,reserve=True)
    r=1+fade(u,.17,.72)
    a=1-fade(u,1.84,2)
    s.charge(r*X,.118*a,AMBER)
    s.ball(X,.026,WHITE)
    s.ball(2*X,.026*a,WHITE)
    s.rod(O,X,.005,MINT,.88)
    if r>1: s.rod(X,r*X,.01,GOLD,a)
    s.arrow(X*(r+.123),X*(r+.123+1.14/r**2),GOLD,.027,a)
    s.show(c)
    A,B=s.project(X),s.project(2*X)
    tag(c,"A",A+[0,66],WHITE,a,43)
    tag(c,"B",B+[0,66],WHITE,a,43)
    tag(c,r"\mathbf{F}",s.project(X*(r+.123+.59/r**2))+[8,-51],GOLD,a,43)
    focus(c,"电场力做正功",span(u,.56,1.91,.12),344,GOLD,47)
    math(c,r"W_{AB}=q\int_A^B\mathbf{E}\cdot d\mathbf{\ell}",span(u,.7,1.91,.13),500,WHITE,57)
    math(c,r"U_A-U_B=\frac{W_{AB}}{q}",span(u,1.33,1.94,.15),708,VIOLET,68)
    if u>=2:
        # 在原来的径向路径上累积小段 E(s) ds。柱高按 1/s² 缩短。
        a=fade(u,2.02,2.22)
        base.arrow(c,A,(1053,A[1]),SOFT,a,3,15)
        tag(c,r"\infty",(1084,A[1]),WHITE,a,50)
        tag(c,r"r",A+[0,53],GOLD,a,47)
        z=fade(u,3.025,3.50)
        for j in range(43):
            x=A[0]+11*j
            y=A[1]-232/(1+j*11/242)**2
            k=fade(z,j/45,(j+2)/45)
            line(c,(x,A[1]),(x,y),MINT,.44*k,9)
            dot(c,(x,y),3.2,MINT,k)
        tag(c,r"E(s)=\frac{kQ}{s^2}",(806,283),MINT,fade(u,2.92,3.21),45)
        focus(c,"无穷远处",span(u,2.04,3,.14),356)
        math(c,r"U(\infty)=0",span(u,2.36,3,.17),538,GOLD,76)
        focus(c,"把沿途的贡献加起来",fade(u,3.06,3.25),276)
        math(c,r"U(r)=\int_r^{\infty}\frac{kQ}{s^2}\,ds",fade(u,3.32,3.51),469,WHITE,66)
        math(c,r"=\frac{kQ}{r}",fade(u,3.63,3.78),694,GOLD,82)


def potential(s,c,t,u):
    if u<4:
        work(s,c,t,u)
        return
    # 大圆弧位于 X、V 张成的平面内，结尾镜头正对该平面以显示真实直角。
    u-=4
    yaw=-.69+.53*fade(u,0,.43)+.22*fade(u,1,1.38)+.22*fade(u,2,2.37)
    yaw+=.34*fade(u,3,3.86)-.62*fade(u,3.86,4.76)
    pitch=.28+.07*fade(u,0,4.66)
    s.camera((536,546),75,yaw,pitch,VIOLET,-4.52)
    r=1+fade(u,1.03,1.38)+2*fade(u,2.035,2.37)
    theta=.52*fade(u,4.05,4.56)
    v=cos(.35)*Y-sin(.35)*Z
    radial=cos(theta)*X+sin(theta)*v
    tangent=-sin(theta)*X+cos(theta)*v
    p=r*radial
    s.charge(O,.333,RED)
    s.charge(p,.227,AMBER)
    for i,radius in enumerate((1,2,4)):
        opacity=fade(u,.04+.11*i,.29+.11*i)
        selected=max(0,1-abs(r-radius)*2)
        s.shell(O,UNIT*radius,(MINT,BLUE,VIOLET)[i],(.60+.39*selected)*opacity)
    field(s,t,5.71,.55,39,col=VIOLET)
    s.rod(O,p,.015,GOLD,.72)
    if theta>.0001:
        angles=np.linspace(0,theta,56)
        path=4*(np.cos(angles[:,None])*X+np.sin(angles[:,None])*v)
        s.paths(path[None],GOLD,.041,1)
    # 切向位移和法向电场，方向随试探电荷而变。
    a=span(u,4.14,6,.18)
    s.arrow(p-.64*tangent,p+1.13*tangent,GOLD,.042,a)
    corner=p+.55*(radial+tangent)
    s.rod(p+.55*radial,corner,.017,WHITE,a)
    s.rod(corner,p+.55*tangent,.017,WHITE,a)
    b=max(span(u,4.18,6,.17),fade(u,7.04,7.32))
    g=fade(u,6.12,6.49)
    s.arrow(p+.235*radial,p+1.96*radial,MINT,.050,b)
    s.arrow(p-.235*radial,p-1.96*radial,GOLD,.050,g)
    s.show(c)
    if u<4:
        tag(c,"Q",s.project(O)+[-27,-55],CORAL,1,37)
        for i,radius in enumerate((1,2,4)):
            a=span(u,i+.39,i+1,.11)
            if a>.001:
                A,B=s.project(O),s.project(p)
                distance(c,A,B,f"r={radius}",a)
                value(c,"点电荷的电位",levels(radius)[1],GOLD,a)
        focus(c,"距离加倍，电位减半",span(u,3,4,.12),345)
        math(c,r"U=\frac{kQ}{r}",span(u,3.08,4,.13),527,GOLD,84)
        math(c,r"U\propto\frac{1}{r}",span(u,3.39,4,.12),738,VIOLET,66)
    else:
        tag(c,r"\mathbf{E}",s.project(p+1.39*radial)+[29,34],MINT,b,45)
        tag(c,r"\nabla U",s.project(p-1.22*radial)+[-14,-47],GOLD,g,43)
        focus(c,"沿同一个等位面移动",span(u,4.08,5,.13),341)
        math(c,r"\Delta U=0",span(u,4.43,5,.1),511,VIOLET,71)
        math(c,r"W=0",span(u,4.66,5,.1),671,GOLD,66)
        focus(c,"电场垂直于等位面",span(u,5,6,.13),338,MINT)
        math(c,r"\mathbf{E}\cdot d\mathbf{\ell}=0",span(u,5.16,6,.14),520,WHITE,72)
        math(c,r"\mathbf{E}\perp d\mathbf{\ell}",span(u,5.44,6,.14),693,MINT,73)
        focus(c,"电位升高最快的方向",span(u,6,7,.16),362)
        math(c,r"\nabla U",span(u,6.4,7,.13),564,GOLD,92)
        focus(c,"电场指向电位降低最快的方向",fade(u,7.08,7.28),351,MINT,41)
        math(c,r"\mathbf{E}=-\nabla U",fade(u,7.42,7.65),547,WHITE,92)
        focus(c,"负号表示方向相反",fade(u,7.66,7.81),730,GOLD,36)



@lru_cache(1)
def studio():
    return Studio()


def draw(c,t,cues,duration):
    cuts=[0]+[a-.45 for a,_,j,i,_ in cues if i==0 and j]+[duration]
    chapter=sum(t>=s for s in cuts[1:3])
    section=[cue for cue in cues if cue[2]==chapter]
    start,stop,j,i,text=next((v for v in reversed(section) if t>=v[0]),section[0])
    u=i+.85*max(0,min(1,(t-start)/(stop-start)))
    if i<len(section)-1:
        switch=section[i+1][0]
        u+=.15*fade(t,switch-.30,switch)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    bg="060D19"
    ink(c,bg)
    c.paint()
    (coulomb,gauss,potential)[j](studio(),c,t,u)
    for boundary in ((9,),(8,10),(4,))[j]:
        a=1-fade(abs(t-section[boundary][0]),0,.26)
        if a:
            ink(c,bg,a)
            c.rectangle(0,TOP,1920,H)
            c.fill()
    base.heading(c,j,(t-cuts[j])/(cuts[j+1]-cuts[j]))
    base.subtitle(c,text,t-start,stop-t)
    ink(c,bg,max(1-fade(abs(t-cut),0,.36) for cut in cuts[1:]))
    c.paint()


if __name__=="__main__":
    base.draw=draw
    with tempfile.TemporaryDirectory() as folder:
        base.render(Path(folder))



