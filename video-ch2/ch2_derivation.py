"""静电场 · Python 3.11，Manim CE 0.19。运行 python ch2_derivation.py。
沿用相邻 video-ch1 中的绘图、字幕和语音工具。需要同样的字体和依赖。
真空、固定正点电荷，试探电荷对源场的影响忽略。光点只指示场线方向。
"""
from pathlib import Path
import asyncio
from functools import lru_cache
from math import sin, cos, pi, hypot, sqrt, asin
import sys
import subprocess
import tempfile

import cairo
import edge_tts
import imageio_ffmpeg
from manim import Camera, Scene, UpdateFromAlphaFunc, linear, tempconfig
import numpy as np
import soundfile as sf

ROOT = Path(__file__).resolve().parent
sys.path.insert(0,str(ROOT.parent/"video-ch1"))
import ch1_derivation as art
from ch1_derivation import (BLUE, MINT, GOLD, VIOLET, WHITE, SOFT, CORAL, FAINT,
                            INK, MID, LEFT, RIGHT, TAU, dot, line, halo, arrow,
                            ink, label, equation, number, fade, span, mix, orbit)
from ch1_derivation_v2 import VOICE, RATE, SR, FPS, speech, stamp, subtitle

NAME = "ch2-derivation"
TITLES = ["库仑定律与电场强度","电通量与高斯定律","电位"]
COLORS = [MINT, BLUE, VIOLET]
SCRIPT = [
    [
        ("看这个正电荷，电场线从它向四周伸展。", .52),
        ("放入一个正试探电荷，金色箭头表示它受到的力。", .55),
        ("把距离从一米拉到两米，注意箭头的长度。", .48),
        ("距离加倍，力只剩四分之一，这就是平方反比。", .65),
        ("实验还发现，力正比于两个电荷量的乘积。", .35),
        ("合起来，就是库仑定律。", .74),
        ("用力除以试探电荷的电荷量，就得到电场强度。", .8),
        ("两个电荷同时存在，这一点的场强怎么算？", .46),
        ("把两支场强箭头首尾相接。", .48),
        ("从起点指向终点，就是合场强。", 1.04),
    ],[
        ("用一个球面，包住正电荷。", .5),
        ("这里，场强乘以每小块球面的面积，再相加，就是电通量。", .52),
        ("现在，把球的半径扩大一倍。", .55),
        ("场强只剩四分之一，面积却变成四倍。", .5),
        ("两者相乘，总通量不变。", .65),
        ("把球面拉长，包住的电荷没变，通量也不变。", .61),
        ("再单独看面外电荷的贡献。", .45),
        ("场线从这边穿进来，又从那边穿出去。", .46),
        ("一进一出，净通量为零。", .56),
        ("总通量等于面内净电荷量，除以真空介电常数。", .39),
        ("这就是高斯定律。", 1.04),
    ],[
        ("让正试探电荷沿电场线向外移动。", .47),
        ("电场力做正功，电势能就减少。", .44),
        ("每单位电荷减少的电势能，就是电位差。", .66),
        ("把无穷远处的电位定为零。", .39),
        ("从这里到无穷远，对场强沿路积分，就得到这里的电位。", .73),
        ("场强与距离的平方成反比，电位却与距离成反比。", .54),
        ("距离加倍，电位从约三十六伏，降到十八伏。", .68),
        ("沿同一个球面移动，电位不变，电场力不做功。", .55),
        ("所以，电场线垂直于等位面。", .58),
        ("梯度指向电位升高最快的方向。", .5),
        ("电场方向正好相反，所以公式里有个负号。", 1.2),
    ],
]

EPS = 8.8541878188e-12
K = 1/(4*pi*EPS)
Q, TEST = 4e-9, 1e-12
S = K*Q
FLUX = Q/EPS


async def synthesize(cache):
    slots = asyncio.Semaphore(3)
    async def say(text):
        path = cache/(text+".mp3")
        if path.is_file() and path.stat().st_size > 1000:
            return
        async with slots:
            await edge_tts.Communicate(text,VOICE,rate=RATE).save(str(path))
    await asyncio.gather(*(say(s) for section in SCRIPT for s,_ in section))


def soundtrack(cache):
    parts = [np.zeros(int(.45*SR))]
    cues, captions, script = [], [], ["电磁场与电磁波　第 2 章　静电场"]
    for j,section in enumerate(SCRIPT):
        script.extend(["",TITLES[j],""])
        for i,(s,pause) in enumerate(section):
            x = speech(cache,s)
            x *= min(.095/np.sqrt(np.mean(x*x)),.88/np.max(abs(x)))
            start = sum(map(len,parts))/SR
            stop = start + len(x)/SR
            cues.append((start,stop,j,i,s))
            captions.append(f"{len(cues)}\n{stamp(start)} --> {stamp(stop+.13)}\n{s}\n")
            script.append(f"{stamp(start)[:8]}  {s}")
            parts.extend([x,np.zeros(round(pause*SR))])
    samples = np.concatenate(parts)
    frames = int(np.ceil(len(samples)*FPS/SR))
    sf.write(cache/"voice.wav",np.pad(samples,(0,frames*SR//FPS-len(samples))),SR)
    (cache/(NAME+".srt")).write_text("\n".join(captions),encoding="utf8")
    (cache/(NAME+"-narration.txt")).write_text("\n".join(script)+"\n",encoding="utf-8-sig")
    return cues,frames


@lru_cache(3)
def backdrop(j):
    surface = cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080)
    c = cairo.Context(surface)
    art.background(c,j==2)
    if j==1:
        halo(c,(540,517),700,BLUE,.10)
    art.grid(c,(545,520),1080,False)
    return surface


def heading(c,j,progress):
    col = COLORS[j]
    p = (107,77)
    if j==0:
        dot(c,p,7,col)
        for k in range(8):
            arrow(c,orbit(p,13,k*pi/4),orbit(p,30,k*pi/4),col,1,2.6,9)
    elif j==1:
        dot(c,p,25,col,1,3)
        c.save()
        c.translate(*p)
        c.scale(1,.38)
        dot(c,(0,0),26,col,.85,4)
        c.restore()
        arrow(c,(107,79),(107,42),col,1,3,12)
    else:
        for r in (8,17,27):
            dot(c,p,r,col,1,3)
        arrow(c,(114,70),(134,50),WHITE,1,3,11)
    label(c,TITLES[j],162,76,49,WHITE,1,"bold",0)
    label(c,"电磁场与电磁波",1514,77,26,SOFT,1,"cn",1)
    line(c,(1550,65),(1550,90),FAINT,.65)
    label(c,"第 2 章   静电场",1840,77,27,WHITE,1,"cn",1)
    line(c,(80,137),(1840,137),FAINT,.31)
    line(c,(80,137),(80+1760*progress,137),col,.95,3)


def title(c,s,a,col=WHITE,y=274):
    label(c,s,MID,y,44,col,a,"bold",maxw=700)


def metric(c,y,name,value,unit,col,a,dec=2,big=False):
    if a < .001:
        return
    dot(c,(1128,y),5,col,a)
    label(c,name,1151,y,35 if big else 31,col,a,"bold",0)
    number(c,value,1646,y,56 if big else 45,col,a,dec)
    label(c,unit,1675,y,30,col if big else SOFT,a,"cn",0)


def rule(c,y,a):
    line(c,(LEFT,y),(RIGHT,y),FAINT,.42*a,1.8)


def tag(c,s,x,y,col,a,size=31,kind="bold"):
    if a<.002:
        return
    halo(c,(x,y),size*2.2,INK,a)
    label(c,s,x,y,size,col,a,kind)


def charge(c,p,r,col,a=1):
    if a<=.001:
        return
    halo(c,p,2.5*r,col,.38*a)
    dot(c,p,r+4,INK,a)
    dot(c,p,r,col,a,2.7)
    g = cairo.RadialGradient(p[0]-r*.32,p[1]-r*.35,1,*p,r)
    for f,k in ((0,1),(.42,.93),(1,.53)):
        g.add_color_stop_rgba(f,*art.bgr(col),a*k)
    c.set_source(g)
    c.arc(*p,r,0,TAU)
    c.fill()
    x,y = p
    for dx,dy in ((.39*r,0),(0,.39*r)):
        line(c,(x-dx,y-dy),(x+dx,y+dy),INK,a,max(3.5,r*.15))


def rays(c,p,t,a,reach=560,n=24,skip=False,col=MINT):
    # 静电场不随时间变化。箭头位置固定，光点标出场线方向。
    if a<=.001:
        return
    x,y = p
    for i in range(n):
        theta = i*TAU/n
        if skip and i==0:
            continue
        u,v = cos(theta),-sin(theta)
        right = max(1051,min(1850,2*x-60))
        L = min(reach,(right-x if u>0 else x-60)/max(abs(u),1e-6),
                      (899-y if v>0 else y-161)/max(abs(v),1e-6))
        start,stop = orbit(p,36,theta),orbit(p,L,theta)
        line(c,start,stop,col,.18*a,1.8)
        for d in (106,228,353,478,603):
            if d<L-8:
                arrow(c,orbit(p,d-39,theta),orbit(p,d,theta),col,.72*a,2.9,13)
        for b in (0,1):
            d = 34+(94*t+41*i+310*b)%620
            if d < L:
                b1 = .9*a*fade(d,34,71)*fade(L-d,0,70)
                pt = orbit(p,d,theta)
                line(c,orbit(p,d-22,theta),pt,col,b1*.55,3)
                dot(c,pt,3.6,WHITE,b1)


def scale_bar(c,x1,x2,y,a):
    for x in (x1,x2):
        line(c,(x,y-10),(x,y+10),SOFT,a,2)
    line(c,(x1,y),(x2,y),SOFT,a,2)
    tag(c,"r",(x1+x2)/2,y+27,WHITE,a,37,"tex")


def coulomb(c,t,q):
    if q>=7:
        superposition(c,t,q-7)
        return
    move = fade(q,.74,1.18)
    origin = (mix(960,304,move),508)
    a = 1-fade(q,6.94,7)
    rays(c,origin,t,(.35+.65*fade(q,.02,.49))*a,
         75+645*fade(q,0,.69),skip=(q>=.94))
    charge(c,origin,36,CORAL,a)
    tag(c,"Q",origin[0],444,CORAL,a,40,"tex")
    b = fade(q,1.04,1.32)*a
    r = 1+fade(q,2.21,2.80)
    field = S/r**2
    force = TEST*field
    x,y = origin[0]+277*r,508
    show = fade(q,1.45,1.74)*a
    scale_bar(c,origin[0],x,y+74,b)
    charge(c,(x,y),23,GOLD,b)
    tag(c,"q",x,y-54,GOLD,b,40,"tex")
    length = 292*force/(S*TEST)
    col = GOLD if q<6.56 else MINT
    arrow(c,(x+28,y),(x+28+length,y),col,show,8,27)
    tag(c,r"\mathbf{F}" if q<6.56 else r"\mathbf{E}",x+28+length/2,y-40,col,show,42,"tex")
    label(c,r"Q=+4\,\mathrm{nC}\qquad q=+1\,\mathrm{pC}",546,864,37,SOFT,b,"tex")
    if q<4:
        title(c,"真空中的两个正电荷",span(q,1.27,3,.19))
        metric(c,439,"距离  r",r,"m",WHITE,span(q,1.42,3,.19))
        metric(c,573,"受力  F",force*1e12,"pN",GOLD,span(q,1.65,3,.19),2,True)
        rule(c,680,span(q,2.1,3,.14))
        label(c,"电荷量保持不变",MID,761,31,SOFT,span(q,2.12,3,.16))
        b = span(q,3,4,.1)
        for i in range(2):
            strength = b*fade(q,3+.24*i,3.13+.24*i)
            yy = 329+i*141
            label(c,("1 m","2 m")[i],1184,yy,34,WHITE,strength)
            arrow(c,(1270,yy),(1270+316/(i+1)**2,yy),GOLD,strength,8,26)
            label(c,f"{S/(i+1)**2:.2f} pN",1720,yy,33,GOLD,strength)
        rule(c,575,b)
        equation(c,r"F\ \propto\ \frac{1}{r^2}",722,76,span(q,3.50,4,.13),MINT)
    elif q<6:
        title(c,"两个电荷量的乘积",span(q,4,5,.15))
        equation(c,r"F\ \propto\ |Qq|",466,65,span(q,4.33,5,.16),GOLD)
        equation(c,r"F\ \propto\ \frac{1}{r^2}",704,61,span(q,4.60,5,.12),MINT)
        title(c,"库仑定律",span(q,5,6,.12))
        equation(c,r"F=k\frac{|Qq|}{r^2}",494,79,span(q,5.1,6,.14),GOLD)
        equation(c,r"k=\frac{1}{4\pi\varepsilon_0}",731,53,span(q,5.34,6,.15),SOFT)
    else:
        title(c,"单位正电荷受到的力",span(q,6,7,.12))
        equation(c,r"\mathbf{E}=\frac{\mathbf{F}}{q}",444,72,span(q,6.17,7,.14),MINT)
        equation(c,r"E=\frac{kQ}{r^2}",626,58,span(q,6.48,7,.13))
        metric(c,796,"场强  E",field,"N/C",MINT,span(q,6.64,7,.12))


@lru_cache(1)
def combined_lines():
    """两个等量正电荷的合场线。以弧长为参数沿归一化的合场方向积分。"""
    sources = np.array([[308.,337.],[308.,697.]])
    def direction(x):
        d = x-sources
        v = np.sum(d/np.linalg.norm(d,axis=1)[:,None]**3,axis=0)
        return v/np.linalg.norm(v)
    curves = []
    for source in sources:
        for i in range(18):
            x = np.array(orbit(source,34,(i+.23)*TAU/18))
            path = [x]
            for _ in range(155):
                x = x+8*direction(x+4*direction(x))
                if not (70<x[0]<1046 and 175<x[1]<889):
                    break
                path.append(x)
            curves.append(np.array(path))
    return curves


def superposition(c,t,q):
    alpha = fade(q,0,.23)
    for i,pts in enumerate(combined_lines()):
        col = MINT if i<18 else BLUE
        c.move_to(*pts[0])
        for point in pts[1:]:
            c.line_to(*point)
        ink(c,col,.20*alpha)
        c.set_line_width(1.8)
        c.stroke()
        for j in range(11,len(pts),25):
            arrow(c,pts[j-3],pts[j],col,.51*alpha,2.5,11)
        j = (t*12.5+7*i)%len(pts)
        if j<len(pts)-1:
            p = mix(pts[int(j)],pts[int(j)+1],j%1)
            dot(c,p,3,col,alpha*.87)
    # 米制坐标中两源为 (-0.8, ±0.6)，观察点为原点。屏幕 y 向下。
    P = np.array([548.,517.])
    first,second = (np.array([.8,sign*.6])*S for sign in (1,-1))
    v1,v2 = first*7.1,second*7.1
    for i,v in enumerate((v1,v2)):
        source = (308,337+360*i)
        charge(c,source,31,CORAL,alpha)
        tag(c,("Q_1","Q_2")[i],241,source[1],WHITE,alpha,35,"tex")
        line(c,source,P,WHITE,.28*alpha)
        s = fade(q,.25+.28*i,.47+.28*i)
        start = P+i*v1*fade(q,1.28,1.82)
        color = (MINT,BLUE)[i]
        if i and q>1.28:
            arrow(c,P,P+v,BLUE,.29,3,17)
            line(c,P+v,P+v1+v2,WHITE,.19)
        arrow(c,start,start+v*s,color,1,7,25)
        tag(c,(r"\mathbf{E}_1",r"\mathbf{E}_2")[i],start[0]+v[0]*.6-7,
            start[1]+v[1]*.6+(42 if not i else -42),color,s,38,"tex")
    a = fade(q,2.05,2.54)
    arrow(c,P,P+(v1+v2)*a,GOLD,1,8,28)
    tag(c,r"\mathbf{E}",P[0]+v1[0]+6,P[1]-44,GOLD,a,42,"tex")
    dot(c,P,8,INK,alpha)
    dot(c,P,5,WHITE,alpha)
    tag(c,"P",P[0]-13,P[1]-34,WHITE,alpha,32,"tex")
    title(c,"同一点的两个场强",span(q,.43,1.96,.16))
    for j,y in enumerate((468,597)):
        b = span(q,.63+.15*j,1.96,.15)
        color = (MINT,BLUE)[j]
        metric(c,y,"场强",np.linalg.norm((first,second)[j]),"N/C",color,b)
        label(c,("E_1","E_2")[j],1261,y,39,color,b,"tex")
    label(c,"保持方向，平移第二支箭头",MID,753,32,SOFT,span(q,1.12,1.96,.16))
    title(c,"电场的叠加原理",fade(q,2.1,2.31))
    equation(c,r"\mathbf{E}=\mathbf{E}_1+\mathbf{E}_2",481,68,fade(q,2.49,2.71),GOLD)
    metric(c,685,"合场强大小",np.linalg.norm(first+second),"N/C",GOLD,fade(q,2.62,2.83),2,True)


def shell(c,p,rx,ry,a,patch=0):
    """绕屏幕水平轴旋转的经纬网，正投影。三条半轴为 rx、ry、ry。"""
    if a<=.001 or min(rx,ry)<1:
        return
    x,y = p
    c.save()
    c.translate(x,y)
    c.scale(rx,ry)
    g = cairo.RadialGradient(-.36,-.4,.04,0,0,1)
    for f,k in ((0,.20),(.71,.085),(.94,.16),(1,.30)):
        g.add_color_stop_rgba(f,*art.bgr(BLUE),a*k)
    c.set_source(g)
    c.arc(0,0,1,0,TAU)
    c.fill()
    dot(c,(0,0),1,BLUE,a,2.8/ry)
    c.restore()
    tilt = .36
    def surface(u,v):
        return (x+rx*cos(v)*cos(u),y-ry*(sin(v)*cos(tilt)+cos(v)*sin(u)*sin(tilt)))
    for j in range(1,10):
        v = pi*(j/10-.5)
        c.save()
        c.translate(x,y-ry*sin(v)*cos(tilt))
        c.scale(rx*cos(v),ry*cos(v)*sin(tilt))
        c.arc(0,0,1,0,TAU)
        c.restore()
    for j in range(10):
        u = j*pi/10
        c.move_to(*surface(u,0))
        for k in range(1,65):
            c.line_to(*surface(u,TAU*k/64))
    ink(c,BLUE,.43*a)
    c.set_line_width(1.45)
    c.stroke()
    if patch:
        tile = [surface(i*pi/10,j*pi/10) for i,j in ((-4,2),(-3,2),(-3,3),(-4,3))]
        art.face(c,tile,GOLD,.63*patch,patch,3)
        mid = surface(-.35*pi,.25*pi)
        tip = (x+1.83*(mid[0]-x),y+1.83*(mid[1]-y))
        arrow(c,mid,tip,GOLD,patch,5,20)
        tag(c,r"\Delta S",tip[0]+53,tip[1]+7,GOLD,patch,39,"tex")


def enclosed(c,t,q):
    center = (534,528)
    r = 1+fade(q,2.27,2.80)
    e,area = S/r**2,4*pi*r**2
    deform = fade(q,5.10,5.52)
    a = 1-fade(q,5.9,6)
    scale = 151*r*fade(q,.18,.81)
    rx,ry = scale*(1+.39*deform),scale*(1-.28*deform)
    tile = span(q,1.07,1.82,.16)
    rays(c,center,t,a*(.75-.38*tile),560,24)
    shell(c,center,rx,ry,a,tile)
    if scale>2:
        for j in range(24):
            th = j*TAU/24
            # 经过中心的截面中，射线与椭球的交点。
            d = 1/hypot(cos(th)/rx,sin(th)/ry)
            pt = orbit(center,d,th)
            glow = .5+.5*cos(4*t-.14*j)
            if tile and j!=2:
                glow *= .24
            halo(c,pt,19,MINT,a*glow*.68)
            dot(c,pt,3.8,MINT,a)
    charge(c,center,30,CORAL,a)
    tag(c,"+4 nC",534,594,WHITE,a,27)
    b = span(q,.85,5,.12)
    if b:
        line(c,center,orbit(center,rx,0),WHITE,.7*b,2)
        tag(c,"r",534+rx*.56,500,WHITE,b,39,"tex")
        charge(c,center,30,CORAL,a)
    title(c,"球面上的一小块",span(q,1.08,1.76,.13))
    equation(c,r"\Delta\Phi\approx E\,\Delta S",458,60,span(q,1.32,1.76,.12),GOLD)
    if 1.76<q<5.05:
        b = span(q,1.76,5,.11)
        metric(c,276,"半径  r",r,"m",WHITE,b)
        metric(c,392,"场强  E",e,"N/C",MINT,b)
        metric(c,506,"面积  S",area,"m²",BLUE,b)
        rule(c,584,b)
        equation(c,r"\Phi=E\cdot 4\pi r^2",678,53,span(q,1.76,4,.11),GOLD)
        equation(c,r"\Phi=\frac{kQ}{r^2}\cdot 4\pi r^2=\frac{Q}{\varepsilon_0}",
                 687,48,span(q,4,5,.13),GOLD)
        if 3<q<4:
            tag(c,r"\times\,\frac{1}{4}",1370,392,MINT,span(q,3.04,4,.12),38,"tex")
            tag(c,r"\times\,4",1370,506,BLUE,span(q,3.5,4,.12),38,"tex")
    metric(c,819,"总通量  Φ",e*area,"N·m²/C",GOLD,span(q,1.8,6,.15),2,True)
    if 5<=q<=6:
        b = span(q,5,6,.11)
        title(c,"改变形状，电荷量不变",b)
        metric(c,439,"面内电荷",Q*1e9,"nC",CORAL,b,1)
        equation(c,r"\Phi=\frac{Q}{\varepsilon_0}",621,62,span(q,5.47,6,.14),WHITE)


def outside(c,t,q):
    center = (671,525)
    radius = 260
    distance = 2*radius
    x,y = center[0]-distance,center[1]
    a = span(q,0,3,.18)
    shell(c,center,radius,radius,a)
    for i in range(-8,9):
        theta = i*.085
        # 球心在射线方向的投影加减半弦长，给出两个精确交点。
        d2 = radius**2-(distance*sin(theta))**2
        def at(d):
            return orbit((x,y),d,theta)
        start = at(36)
        end = at(min(905/cos(theta),351/max(.01,abs(sin(theta)))))
        if d2<0:
            arrow(c,start,end,MINT,.26*a,2,12)
            continue
        middle = distance*cos(theta)
        enter,leave = middle-sqrt(d2),middle+sqrt(d2)
        p1,p2 = at(enter),at(leave)
        line(c,start,p1,BLUE,.44*a)
        line(c,p1,p2,SOFT,.34*a)
        line(c,p2,end,GOLD,.50*a)
        dot(c,at(38+(t*.68+i*.055)%1*(enter-38)),3,BLUE,.85*a)
        b1,b2 = fade(q,1.03,1.29)*a,fade(q,1.48,1.77)*a
        arrow(c,at(enter-45),at(enter+7),BLUE,b1,4,16)
        arrow(c,at(leave-17),at(leave+34),GOLD,b2,4,16)
        dot(c,p1,5,BLUE,b1)
        dot(c,p2,5,GOLD,b2)
        phase = fade(q,1.07,1.86) if q<2 else (t*.57+i*.04)%1
        head = at(mix(enter-60,leave+52,phase))
        b = span(q,1.02,3,.13)*fade(1-phase,0,.07)*fade(phase,0,.07)
        halo(c,head,18,WHITE,.54*b)
        dot(c,head,4.2,WHITE,b)
    charge(c,(x,y),33,CORAL,a)
    tag(c,"面外电荷",157,446,CORAL,a,29)
    tag(c,"穿入",393,258,BLUE,span(q,1.04,3,.16))
    tag(c,"穿出",936,258,GOLD,span(q,1.48,3,.16))
    title(c,"只看面外电荷的贡献",span(q,.38,3,.16))
    # 立体角为 2π(1−cos α)，sin α = R/d。两部分的通量绝对值相同。
    part = FLUX/2*(1-sqrt(1-(radius/distance)**2))
    for i,col in enumerate((BLUE,GOLD)):
        b = span(q,1.26+i*.44,3,.12)
        metric(c,435+115*i,("穿入","穿出")[i],part,"N·m²/C",col,b)
        label(c,("−","+")[i],1445,435+115*i,46,col,b,"tex")
    b = span(q,2.36,3,.14)
    rule(c,639,b)
    equation(c,r"\Phi_{\mathrm{ext}}=0",767,64,b,MINT)


def gauss(c,t,q):
    if q<6:
        enclosed(c,t,q)
    elif q<9:
        outside(c,t,q-6)
    else:
        center = (538,528)
        a = fade(q,9,9.24)
        rays(c,center,t,.7*a,520)
        shell(c,center,365,263,a)
        charge(c,center,32,CORAL,a)
        tag(c,r"Q_{\mathrm{in}}",538,602,WHITE,a,40,"tex")
        title(c,"高斯定律",fade(q,10,10.3))
        equation(c,r"\Phi=\oiint_S\mathbf{E}\cdot\hat{\mathbf{n}}\,dS",
                 448,59,a,WHITE)
        equation(c,r"=\frac{Q_{\mathrm{in}}}{\varepsilon_0}",657,73,fade(q,9.39,9.65),GOLD)
        label(c,"闭合面取外法向",MID,823,31,SOFT,fade(q,9.7,9.86))


def work_scene(c,t,q):
    a = 1-fade(q,2.90,3)
    r = 1+fade(q,.32,.89)
    x0,y = 238,501
    x = x0+282*r
    work = TEST*S*(1-1/r)
    rays(c,(x0,y),t,a*.87,745,24,True)
    line(c,(x0,y),(1031,y),MINT,a*.8,3)
    line(c,(x0+282,y),(x,y),GOLD,a,7)
    for j in range(2):
        mark = x0+282*(1+j)
        dot(c,(mark,y),7,WHITE,a)
        tag(c,("A","B")[j],mark,y+62,WHITE,a,38,"tex")
        tag(c,("1 m","2 m")[j],mark,y+118,SOFT,a,30)
    charge(c,(x0,y),34,CORAL,a)
    tag(c,"+4 nC",x0,y-70,CORAL,a,29)
    charge(c,(x,y),23,GOLD,a)
    tag(c,"+1 pC",x,y-65,GOLD,a,29)
    arrow(c,(x+29,y),(x+29+244/r**2,y),GOLD,a,8,24)
    tag(c,r"\mathbf{F}",x+29+122/r**2,y-41,GOLD,a,40,"tex")
    title(c,"电场力做正功",span(q,1.01,2,.13))
    metric(c,451,"已做功  W",work*1e12,"pJ",GOLD,span(q,.43,2,.13))
    metric(c,584,"电势能减少",work*1e12,"pJ",MINT,span(q,1.48,2,.13))
    equation(c,r"W=q\,(U_A-U_B)",748,52,span(q,1.67,2,.10))
    b = span(q,2,3,.12)
    title(c,"电位差",b)
    equation(c,r"U_A-U_B=\frac{W}{q}",484,67,b,MINT)
    equation(c,rf"\frac{{{work*1e12:.2f}\ \mathrm{{pJ}}}}{{1\ \mathrm{{pC}}}}"
             rf"\approx {work/TEST:.2f}\ \mathrm{{V}}",716,51,span(q,2.46,3,.13),GOLD)


def potential_integral(c,t,q):
    # 曲线下的面积就是单位正电荷从 r 走到无穷远时电场力所做的功。
    a = span(q,0,3,.13)
    origin = (149,789)
    def pos(x):
        return 149+106*x,789-411/x**2
    arrow(c,origin,(1019,789),WHITE,.78*a,3,17)
    arrow(c,origin,(149,208),WHITE,.78*a,3,17)
    tag(c,"E",111,218,MINT,a,43,"tex")
    tag(c,"s",1029,831,WHITE,a,40,"tex")
    b = fade(q,1.04,1.76)
    end = 1+6.9*b
    xs = np.linspace(.86,7.90,176)
    if b:
        points = [pos(x) for x in np.linspace(1,end,124)]
        art.face(c,[(255,789)]+points+[(pos(end)[0],789)],GOLD,.20*a)
        line(c,pos(end),(pos(end)[0],789),GOLD,a,3)
        dot(c,pos(end),7,GOLD,a)
        for x in np.arange(1.1,end,.14):
            line(c,(pos(x)[0],789),pos(x),GOLD,.23*a,1.6)
    c.move_to(*pos(xs[0]))
    for x in xs[1:]:
        c.line_to(*pos(x))
    ink(c,MINT,a)
    c.set_line_width(5)
    c.stroke()
    dot(c,pos(1),7,WHITE,a)
    # 沿曲线依次标出 E(s)，到右侧边缘时渐隐。
    u = ((t*0.31)%1)
    s = 1+6.9*u**2
    weight = a*fade(u,0,.08)*fade(1-u,0,.14)
    line(c,pos(s),(pos(s)[0],789),MINT,weight*.63,2.6)
    halo(c,pos(s),24,MINT,.88*weight)
    dot(c,pos(s),6,WHITE,weight)
    line(c,pos(1),(255,789),SOFT,a,2.5)
    tag(c,"r",255,834,GOLD,a,39,"tex")
    tag(c,r"E(s)=\frac{kQ}{s^2}",507,395,MINT,a,49,"tex")
    arrow(c,(769,709),(968,709),SOFT,a,2.5,14)
    tag(c,r"\infty",1007,709,WHITE,a,48,"tex")
    title(c,"选定电位零点",span(q,0,1,.16))
    equation(c,r"U(\infty)=0",485,74,span(q,.45,1,.13),GOLD)
    title(c,"曲线下的面积就是电位",span(q,1.52,2,.13))
    equation(c,r"U(r)=\int_r^\infty E(s)\,ds",468,61,span(q,1.51,2,.12),GOLD)
    equation(c,r"=\int_r^\infty\frac{kQ}{s^2}\,ds",692,57,span(q,1.71,2,.10))
    title(c,"从场强到电位",span(q,2,3,.12))
    equation(c,r"\int_r^\infty\frac{kQ}{s^2}\,ds=\frac{kQ}{r}",447,57,
             span(q,2,3,.12),WHITE)
    equation(c,r"E\propto\frac{1}{r^2}",679,57,span(q,2.05,3,.10),MINT,MID-194)
    equation(c,r"U\propto\frac{1}{r}",679,57,span(q,2.48,3,.12),GOLD,MID+192)


def surfaces(c,t,q):
    center = (520,524)
    a = fade(q,0,.12)
    r = 1+fade(q,.25,.79)
    theta = .77*fade(q,1.15,1.71)
    ez = (cos(theta),-sin(theta))
    tangent = (-sin(theta),-cos(theta))
    def here(dx,dy=0):
        return (center[0]+(154*r+dx)*ez[0]+dy*tangent[0],
                center[1]+(154*r+dx)*ez[1]+dy*tangent[1])
    # 同心球的过心截面。沿圆弧的位移与径向场正交。
    rays(c,center,t,.55*a,510,24,True,VIOLET)
    for radius in (1,1.5,2):
        dot(c,center,154*radius,VIOLET,a*.63,2.4)
        if q>=1:
            level = orbit(center,154*radius,pi+.94*(radius-1.5))
            tag(c,f"{S/radius:.2f} V",*level,WHITE,fade(q,1,1.16),28)
    dot(c,center,154*r,GOLD,.16*a,13)
    dot(c,center,154*r,GOLD,.92*a,3.5)
    line(c,center,here(0),MINT,.76*a,2.3)
    charge(c,center,31,CORAL,a)
    tag(c,"Q",520,460,CORAL,a,38,"tex")
    if q<1:
        scale_bar(c,520,here(0)[0],590,a)
    if theta:
        c.arc_negative(*center,308,0,-theta)
        ink(c,GOLD,.94)
        c.set_line_width(6)
        c.stroke()
    b = span(q,1.08,3,.18)
    if b:
        arrow(c,here(0,-66),here(0,120),GOLD,b,5,18)
        for i,j in ((here(38,0),here(38,38)),(here(38,38),here(0,38))):
            line(c,i,j,WHITE,b,3)
    out = max(span(q,1.18,3,.16),fade(q,4.04,4.38))
    if out:
        arrow(c,here(21),here(21+122*out),MINT,out,7,22)
        tag(c,r"\mathbf{E}",*here(93,-43),MINT,out,43,"tex")
    g = fade(q,3.16,3.58)
    if g:
        arrow(c,here(-21),here(-21-122*g),GOLD,g,7,22)
        tag(c,r"\nabla U",*here(-93,45),GOLD,g,42,"tex")
    charge(c,here(0),18,GOLD,a)
    label(c,"等位球面的过心截面",520,891,28,SOFT,fade(q,1,1.17))
    if q<2:
        title(c,"点电荷的电位",span(q,0,1,.12))
        title(c,"沿等位面移动",span(q,1,2,.14))
        metric(c,421,"距离  r",r,"m",WHITE,span(q,0,2,.10))
        metric(c,564,"电位  U",S/r,"V",GOLD,span(q,0,2,.10),2,True)
        equation(c,r"U=\frac{kQ}{r}",766,56,span(q,.35,1,.11),VIOLET)
        metric(c,732,"沿弧做功",0,"pJ",MINT,span(q,1.52,2,.13))
    elif q<3:
        b = span(q,2,3,.14)
        title(c,"沿切线移动，做功为零",b)
        equation(c,r"\mathbf{E}\cdot d\mathbf{\ell}=0",480,66,b)
        equation(c,r"\mathbf{E}\perp d\mathbf{\ell}",698,70,span(q,2.43,3,.12),MINT)
    else:
        title(c,"电位升高最快的方向",span(q,3,4,.13))
        title(c,"电场指向电位降低最快的方向",fade(q,4,4.26),MINT)
        equation(c,r"\nabla U",510,88,span(q,3.48,4,.12),GOLD)
        equation(c,r"\mathbf{E}=-\nabla U",517,84,fade(q,4.49,4.75),WHITE)
        label(c,"负号表示方向相反",MID,724,36,SOFT,fade(q,4.7,4.86))


def potential(c,t,q):
    if q<3:
        work_scene(c,t,q)
    elif q<6:
        potential_integral(c,t,q-3)
    else:
        surfaces(c,t,q-6)


def draw(c,t,cues,duration):
    cuts = [0]+[a-.50 for a,_,j,i,_ in cues if i==0 and j]+[duration]
    chapter = sum(t>=s for s in cuts[1:3])
    section = [cue for cue in cues if cue[2]==chapter]
    n = max((i for i,(start,*_) in enumerate(section) if t>=start),default=0)
    start,stop,j,i,text = section[n]
    f = max(0,min(.86,(t-start)/(stop-start)))
    if n<len(section)-1:
        switch = section[n+1][0]
        f += .14*fade(t,switch-.31,switch)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    c.set_source_surface(backdrop(j),0,0)
    c.paint()
    (coulomb,gauss,potential)[j](c,t,i+f)
    heading(c,j,(t-cuts[j])/(cuts[j+1]-cuts[j]))
    subtitle(c,text,t-start,stop-t)
    ink(c,"071220",max(1-fade(abs(t-cut),0,.39) for cut in cuts[1:]))
    c.paint()


class ElectrostaticCamera(Camera):
    def display_vectorized(self,mob,ctx):
        if not isinstance(mob,art.FieldLayer):
            return super().display_vectorized(mob,ctx)
        ctx.save()
        ctx.identity_matrix()
        ctx.scale(self.pixel_width/1920,self.pixel_height/1080)
        draw(ctx,mob.time,self.cues,self.seconds)
        ctx.restore()
        return self


class Electrostatics(Scene):
    def __init__(self,cues,seconds):
        super().__init__(camera_class=ElectrostaticCamera)
        self.camera.cues = cues
        self.camera.seconds = seconds

    def construct(self):
        layer = art.FieldLayer()
        self.add(layer)
        seconds = self.camera.seconds
        self.play(UpdateFromAlphaFunc(layer,lambda m,a:setattr(m,"time",float(seconds*a))),
                  rate_func=linear,run_time=seconds)


def render(cache):
    asyncio.run(synthesize(cache))
    cues,frames = soundtrack(cache)
    assert 110*FPS<=frames<=130*FPS
    with tempconfig({"media_dir":str(cache),"pixel_width":1920,"pixel_height":1080,
                     "frame_rate":FPS,"disable_caching":True,"renderer":"cairo",
                     "output_file":NAME,"progress_bar":"none"}):
        scene = Electrostatics(cues,frames/FPS)
        scene.render()
        movie = scene.renderer.file_writer.movie_file_path
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-hide_banner","-loglevel","error",
                    "-y","-i",str(movie),"-i",str(cache/"voice.wav"),
                    "-c:v","copy","-c:a","aac","-b:a","128k","-ar","48000",
                    "-movflags","+faststart",str(ROOT/(NAME+".mp4"))],check=True)
    for suffix in (".srt","-narration.txt"):
        (ROOT/(NAME+suffix)).write_bytes((cache/(NAME+suffix)).read_bytes())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        render(Path(folder))
