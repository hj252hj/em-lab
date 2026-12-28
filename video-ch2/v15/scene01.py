"""01 的镜头。沿用 v14 球面变形、面积母图、面积条和三维等值面。"""
from studio15 import *

def surface(s,c,b):
    if b.m[3]-.38<=b.t<b.m[28]-.43:return bands(s,c,b)
    # 经线的开口与 v14 选取的四分之一球面一致。刻度放在锁定的正交视图内。
    enter=b.f(0,4.9,-.52)
    out=b.f(36,1.17,-.46)
    grow=b.after(36,2.84,2.32)
    size=mix(207,133,out)*(1+grow)
    s.cam(mix(960,550,b.f(1,3.79,-.23)),426,size,-.82*(1-enter),.37*(1-enter),enter)
    s.shell(O,ONES,STEEL,.39+.61*enter)
    s.ball(O,.03,STAR,1)
    if out:
        s.shell(O,ONES/(1+grow),SKY,.30*grow)
    s.paint(c)
    A=s.center
    if enter<1:
        arc=[s.project(np.array([cos(q),sin(q),0])) for q in np.linspace(0,TAU*enter,90)]
        path(c,arc,EDGE,span(enter,0,1,.19),2.8)
        shine(c,arc[-1],STAR,span(enter,0,1,.19),6)
    if out<.55:
        # 原声先逐条指出颜色，卷合只在等面积说明开始后进行。
        class Lune:
            t=b.t
            m=[0]*16
            def f(self,j,d=1.1,delay=0):
                return {10:b.f(1,1.83,.24),11:b.f(2,1.96,-.16),
                        12:b.f(31,3.84,-.37),13:b.f(34,d,delay),14:0,15:0}[j] if j!=11 or delay<1 else b.f(28,2.66,-.12)
        temp=Lune();temp.out=0
        c.push_group();m.lunar_area(s,c,temp,1)
        c.pop_group_to_source();c.paint_with_alpha(1-fade(out,0,.55))
        if b.m[29]<b.t<b.m[30]:
            for i,col in enumerate((EDGE,SKY,LILAC,STAR)):
                phase=(b.t-b.m[29]-.85*i)/1.72
                spotlight(c,(1359,409+207*(i/2-.75)),87,col,phase)
                spotlight(c,A+pt(19,207*(i/2-.75)),85,col,phase)
        if b.pulse(1):
            trace(c,A,A+pt(-.83,-sqrt(1-.83**2))*size,STAR,(b.t-b.m[1]-1.84)/2.13)
        if b.pulse(32):
            trace(c,pt(1342,409),pt(1549,409),LILAC,(b.t-b.m[32]-.12)/1.94)
            spotlight(c,pt(1342,705),96,STAR,(b.t-b.m[32]-1.64)/1.95)
        trace(c,pt(1202,721),pt(1479,721),STAR,(b.t-b.m[35]-.65)/3.1)
        txt(c,'等面积映射只要求面积相同',(1342,806),30,NOTE,b.on(33,34))
    if out:
        for i,side in enumerate([pt(1,0),pt(0,-1)]):
            B=A+size*side
            line(c,A,B,LILAC,out,4)
            shine(c,B,STAR,out,6)
            if grow in (0,1):eq(c,"2r" if grow else "r",mix(A,B,.6)+[[0,38],[-48,0]][i],42,out,color=LILAC)
            trace(c,A,B,STAR,(b.t-b.m[37]-i*1.12)/1.9)
            trace(c,A,B,LILAC,(b.t-b.m[36]-i*1.12-.82)/1.7)
            if b.pulse(38):
                phase=(b.t-b.m[38]-1.07)/2.22
                trace(c,A+side*size/2,B,STAR,phase)
        eq(c,r"S(r)=4\pi r^2",mix(pt(1334,678),pt(1330,335),out),62,fade(out,.55,1))
        txt(c,"半径加倍",(1330,464),32,LILAC,b.f(36))
        eq(c,r"S(2r)=4\,S(r)",(1330,596),68,1,b.f(38,1.78,-.28),{"r":B,"S":A+[180,96]},STAR)

def graph(x0,z,gy,mag):
    def x(t):return x0+t*z
    def p(t):return pt(x(t),gy-mag/t**2)
    def curve(a,d,n=104):
        return [p(k) for k in np.linspace(a,d,n)]
    def area(a,d,n=104):return [pt(x(a),gy),*curve(a,d,n),pt(x(d),gy)]
    return x,p,curve,area
def chart_axes(c,x,p,gy,end,marks,opacity=1,letter="f"):
    arrow(c,(x(0),gy),(1721,gy),LILAC,opacity,2.6,14)
    arrow(c,(x(0),gy),(x(0),gy-354),NOTE,opacity,2.3,13)
    eq(c,letter,(x(0)-37,gy-337),41,opacity,color=E)
    eq(c,'x',(1751,gy+13),38,opacity,color=LILAC)
    for t in marks:
        if t>end:continue
        guide(c,pt(x(t),gy),p(t),LILAC,.68*opacity)
        line(c,(x(t),gy-9),(x(t),gy+9),LILAC,opacity,2.3)
        eq(c,str(t),(x(t),gy+36),34,opacity,color=LILAC)

def scale(s,c,b):
    # 复用 v14 的三点取样和 x→2x 的整片搬运，纵轴改用纯函数 f。
    gy=589;mag=312
    wide=b.f(13,1.72,-2.17)
    z=274-119*wide
    x,p,curve,area=graph(255,z,gy,mag)
    end=(1677-255)/z
    # 留住刚才的球面，把单位面积内的线密度转为图上的高度。
    start=b.f(1,1.72,-.88)
    transfer=start
    transition=1-fade(transfer,0,.65)
    start=fade(transfer,.33,1)
    if transition:
        u=b.f(0,2.68,.31)
        rot=b.f(0,2.54,-.25)*.24
        s.cam(550,426,266,rot,rot*.51,1)
        s.shell(O,ONES,STEEL,transition)
        s.shell(O,ONES/2,SKY,.43*transition)
        for j in range(52):
            v0=1-2*(j+.5)/52
            ang=2.39996*j
            unit=pt3(sqrt(1-v0*v0)*cos(ang),v0,sqrt(1-v0*v0)*sin(ang))
            a=transition*fade(b.t,.36,1.34)*(.37 if unit[2]<0 else 1)
            s.ray(.11*unit,unit,.6*a,1.42)
            s.ball(unit*(1+u)/2,.012,E,a)
        s.ball(O,.029,STAR,transition)
        s.paint(c)
        eq(c,r"S(2r)=4\,S(r)",(1330,362),60,transition,color=STAR)
        tx=transition*b.f(0,1.1,.69)
        txt(c,'总根数不变',(1324,519),31,NOTE,tx)
        eq(c,r"\frac{N}{S(2r)}=\frac{1}{4}\,\frac{N}{S(r)}",(1329,681),55,tx,b.f(0,1.82,1.37),{'S':pt(550,645),'N':pt(650,426)},E)
    board(c,138,135,1640,531,start)
    chart_axes(c,x,p,gy,end,[1,2,4,8],start)
    show=b.f(1,2.67,-.21)
    path(c,curve(1,1+(end-1)*show),E,show,3.8)
    if 0<transfer<1:shine(c,mix(pt(550,160),p(1),transfer),STAR,span(transfer,0,1,.11),9)
    early=1-b.f(5,.8,-.76)
    eq(c,r"f(x)=\frac{1}{x^2}",(1398,237),53,start*(1-b.f(12,.78)))
    a0=b.f(1,1.13,.72)
    if early:
        k=b.after(2,2.14,2.52)
        left=1+k;h=mag/left**2
        block(c,x(1),gy,.16*z,mag,JADE,.24*a0*early,EDGE)
        block(c,x(left),gy,(1+k)*.16*z,h,SKY,.57*a0*early,EDGE)
        line(c,p(left),pt(x(left),gy),EDGE,a0*early,4)
        eq(c,'1',p(1)+[-44,0],43,a0*early,color=STAR)
        eq(c,r'\frac{1}{4}',p(2)+[-28,-63],47,b.f(4,1.1,-.33)*early,color=STAR)
        shine(c,p(left),STAR,a0*early)
        trace(c,p(1),pt(x(1),gy),EDGE,(b.t-b.m[3])/2.1)
        trace(c,pt(x(1),gy),pt(x(2),gy),LILAC,b.sweep(2,.03))
        spotlight(c,p(1),73,STAR,(b.t-b.m[1]-.39)/1.98)
        trace(c,pt(x(2),gy),p(2),SKY,(b.t-b.m[4]+.23)/2.07)
        if b.pulse(4):
            for i in range(1,4):
                pos=pt(x(1),gy-mag*i/4)
                line(c,pos-[6,0],pos+[.16*z+6,0],STAR,b.f(4,.63,.28*i),3.4)
            trace(c,p(1)+[12,.75*mag],p(2)+[15,0],STAR,(b.t-b.m[4]-1.37)/1.98)
    compare=b.f(5,1.46,-.14)*(1-b.f(9,.81,-.84))
    colors=[JADE,SKY,LILAC,STAR]
    if compare:
        for j,u in enumerate([1,1.34,1.77]):
            ax=b.f(6,1.65,.75*(2-j));ay=b.f(7,1.32,.65*(2-j))
            left=x(u*(1+ax));w=z*.165;h=mag/u**2
            height=h*(1-.75*ay);width=w*(1+ax)
            a=compare*b.f(5,.77,.52*j)
            block(c,x(u),gy,w,h,colors[j],.27*a,colors[j])
            block(c,left,gy,width,height,colors[j],a*(.29+.34*ay),colors[j])
            if ax:
                guide(c,pt(x(u)+w/2,gy-h),pt(left+width/2,gy-height),colors[j],.62*a)
                line(c,(left,gy+6),(left+width,gy+6),colors[j],a,3.5)
                shine(c,(left,gy-height),colors[j],a)
        txt(c,'宽 × 2',(1271,382),33,STAR,b.f(6)*compare)
        txt(c,'高 × ¼',(1517,382),33,STAR,b.f(7)*compare)
        eq(c,r"2\times\frac{1}{4}=\frac{1}{2}",(960,809),68,compare,b.f(8,1.44,-.38),{"2":pt(1271,382),"4":pt(1517,382)})
    whole=b.f(9,1.1,-.72)*(1-b.f(12,.8,-.7))
    if whole:
        lam=1+b.f(9,3.7,.21)
        face(c,area(1,end),SKY,whole*.13)
        ref=b.f(10,1.1,.06)
        lift=76*(1-b.f(11,1.12,-.73))
        rim=[pt(x(2),gy-lift)]+[z0-[0,lift] for z0 in curve(2,end)]+[pt(x(end),gy-lift)]
        face(c,rim,LILAC,.22*ref*whole);path(c,rim,LILAC,.96*ref*whole,3.3,True)
        if ref and lift:
            T=2+(end-2)*b.f(10,3.68,.71)
            guide(c,p(T),p(T)-[0,lift],LILAC,.8*whole)
            shine(c,p(T)-[0,lift],LILAC,ref*whole);shine(c,p(T),STAR,ref*whole)
        for j in range(48):
            left=lam*(1+j/10)
            if left>=end:break
            stop=min(end,left+lam/10)
            hot=span(b.t-b.m[11],j*.073,j*.073+.71,.3)
            mesh=area(left,stop,5)
            face(c,mesh,EDGE,.47*whole);path(c,mesh,EDGE,whole*.8,1.6,True)
            if hot:face(c,mesh,STAR,hot*.83)
        for v0 in [1,1.34,1.77]:
            guide(c,p(v0),p(v0*lam),NOTE,.68*whole);shine(c,p(v0*lam),STAR,whole,6)
        eq(c,r"dx\to 2\,dx\quad f(2x)=\frac{1}{4} f(x)",(1337,378),42,whole,color=MILK)
        txt(c,'整片面积一起变换' if b.t<b.m[10] else '从两倍远处开始的面积',(962,713),30,LILAC,whole)
        eq(c,r"A(2r)=\frac{1}{2} A(r)",(960,824),62,whole,b.f(11,1.28,-.16),{"A":p(2),"r":p(1)})
    if b.f(12):
        glow=b.f(12)
        eq(c,r"\rightarrow\infty",(1610,505),48,glow,color=EDGE)
        trace(c,p(2),p(end),SKY,(b.t-b.m[12]-.16)/3.32)
        txt(c,'以第一块为一格',(956,201),31,NOTE,b.f(13))
        meter(c,b,13,x,area,gy,end,colors,False)
def meter(c,b,first,x,area,gy,end,colors,numerical):
    unit=278; bar=pt(376,767)
    ticks=[1,2,4,8,end]
    total=0
    alpha=b.f(first,.87,-.61)
    block(c,bar[0],bar[1],unit*4,40,NOTE,.08*alpha,NOTE)
    for i,(a,d) in enumerate(zip(ticks,ticks[1:])):
        j=first+i
        width=[2,1,.5,.5][i]
        col=colors[i]
        on=b.f(j,.76,-.41)
        group=on*alpha
        center=pt((x(a)+x(d))*.5,gy-[211,139,104,137][i])
        if group:
            face(c,area(a,d),col,.54*group)
            guide(c,center+[0,34],pt(center[0],gy),col,group*.66)
            val=(['2','1',r'\frac{1}{2}',r'\frac{1}{2}'] if numerical else
                 ['1',r'\frac{1}{2}',r'\frac{1}{4}',r'\frac{1}{4}' if b.f(j+1,1.65)>.99 else r'\cdots'])[i]
            eq(c,val,center+[-18,0],43,group,color=col)
            if val!=r'\cdots':txt(c,'份' if numerical else '格',center+[24,0],26,col,group)
            if j==first+3 and not numerical:
                # 指向八以后的尾部，再把连续减半的区间接上。
                trace(c,pt(x(8),gy-5),pt(x(end),gy-5),STAR,b.sweep(j))
            if i<3 or numerical:
                f=b.f(j,1.34,.25)
                anchor=bar+[unit*(total+width/2),-20]
                d0=mix(center,anchor,f)
                length=mix(28,unit*width,f)
                block(c,d0[0]-length/2,d0[1]+20,length,40,col,.79*f*group)
                if f<1:shine(c,d0,col,.78*sin(pi*f),6)
            else:
                for k in range(7):
                    frac=b.f(j+1,.82,k*.44)
                    length=.5*unit/(2**(k+1))*(2 if k==6 else 1)
                    rel=.5*(1-2**(-k))
                    d0=mix(center,bar+[unit*(3.5+rel),0],frac)
                    block(c,d0[0],d0[1],length,40,STAR,.88*frac)
                eq(c,r"\frac{1}{8}+\frac{1}{16}+\cdots=\frac{1}{4}",(1365,310),46,group,b.f(j+1,2.71))
        total+=width
    if numerical:
        txt(c,'份',(1538,745),30,STAR,alpha)
        trace(c,bar+pt(0,10),bar+pt(unit*4,10),EDGE,(b.t-b.m[first+4]+.1)/3.61)
        eq(c,r"2+1+\frac{1}{2}+\frac{1}{2}=4",(960,858),56,1,b.f(first+4,1.75,-.56),{"1":pt(1044,734)})
    else:
        txt(c,'格',(1538,745),30,STAR,alpha)
        trace(c,bar+pt(0,10),bar+pt(unit*4,10),EDGE,(b.t-b.m[first+5]+.15)/3.85)
        eq(c,r"1+\frac{1}{2}+\frac{1}{4}+\frac{1}{4}=2",(960,858),56,1,b.f(first+5,1.75,-.9),{"1":pt(607,734)})


# 共享横轴。上下两把纵尺的单位长度相同，可直接比较切线升高量与函数值。
def dual(c,show=1,low=1,extent=1,tail=0):
    x,p,curve,area=graph(227,246,384,213)
    if tail:
        # 将最后一段长横轴压缩，把无穷远标在视野边界。压缩时纵读数不变。
        def inv(z):return 1/z if z<=4 else mix(1/z,(5.9-z)/7.6,tail)
        def p(z):return pt(x(z),384-213*inv(z)**2)
        def curve(a,d,n=104):return [p(k) for k in np.linspace(a,d,n)]
        def area(a,d,n=104):return [pt(x(a),384),*curve(a,d,n),pt(x(d),384)]
    def G(z):return pt(x(z),492+213*(inv(z) if tail else 1/z))
    board(c,132,124,1656,625,show)
    for y,a,letter,col in [(384,show,"f",E),(492,low,"G",GRAD)]:
        if not a:continue
        arrow(c,(227,y),(1719,y),LILAC,a,2,13)
        arrow(c,(227,y+219*(letter=='G')),(227,y-228*(letter=='f')-25*(letter=='G')),NOTE,a,2.6,13)
        eq(c,letter,(186,y+(-192 if letter=="f" else 138)),43,a,color=col)
        eq(c,"x",(1748,y),36,a,color=LILAC)
        eq(c,"0",(195,y),28,a,color=NOTE)
    for i in [1,2,3,4]:
        line(c,pt(x(i),384),pt(x(i),395),LILAC,show,2)
        eq(c,str(i),pt(x(i),435),35,show,color=LILAC)
        if low:line(c,pt(x(i),480),pt(x(i),492),LILAC,low,2)
    path(c,curve(1,5.9),E,show,3.6)
    eq(c,r'f(x)=\frac{1}{x^2}',(801,199),52,show)
    if low:
        trail=[G(t0) for t0 in np.linspace(1,1+4.9*extent,128)]
        if extent:path(c,trail,GRAD,low,3.5)
        if 0<extent<1:shine(c,trail[-1],GRAD,low)
    if tail:
        txt(c,'右端横轴压缩',(1556,435),25,NOTE,tail)
        for g0,col in [(p,EDGE),(G,GRAD)]:shine(c,g0(5.9),col,tail)
    return x,p,G,area
def bridge(c,f,g,col,a):
    if a:
        guide(c,f,pt(f[0],405),col,a)
        guide(c,pt(f[0],465),g,col,a)
        for z in [f,g]:shine(c,z,col,a,6)

def primitive(s,c,b):
    lift=b.f(0,1.7,-.57)
    low=b.f(1,2.15)
    cand=b.f(6,3.8,.11)
    x,p,G,area=dual(c,lift,low,cand)
    label=b.f(6,1.4,.08)
    eq(c,r'G(x)=-\frac{1}{x}',(1381,641),52,label,color=GRAD)
    shift=b.offset(0,1)
    right=1+3*b.f(0,2.86,shift-.14)
    draw=span(b.t,b.m[0],b.m[0]+shift,.53)
    face(c,area(1,2),JADE,.25*draw)
    txt(c,"1 格",(581,297),28,STAR,draw)
    trace(c,pt(x(1),384),pt(x(2),384),EDGE,(b.t-b.m[0]-.77)/2.56)
    first=1-b.f(2,.81,-.55)
    face(c,area(1,right),JADE,.39*first)
    line(c,p(right),pt(x(right),384),EDGE,lift*first,4.5)
    shine(c,p(right),STAR,lift*first)
    if first:
        eq(c,"R",pt(x(right),307),37,b.f(0,1.37,shift+1.34)*first,color=LILAC)
        trace(c,pt(x(1),384),pt(x(right),384),STAR,b.sweep(1))
    small=b.f(2,1.1,-.19)*(1-b.f(5,1.06,-.68))
    if small:
        h=1-.92*b.f(4,2.43,-.55)
        left=p(2);right=p(2+h)
        trace(c,pt(x(2),384),pt(x(2+h),384),LILAC,b.sweep(2))
        line(c,left,pt(x(2),384),EDGE,small,3)
        line(c,pt(x(2),384),pt(x(2+h),384),LILAC,small,6)
        line(c,right,pt(x(2+h),384),LILAC,small,2)
        shine(c,left,EDGE,small);shine(c,right,STAR,small)
        eq(c,r'\Delta x',pt(x(2+h/2),276),35,small,color=LILAC)
        k=b.f(3,1.28,-.31)
        block(c,x(2),384,246*h,213/4,JADE,k*small*.51,EDGE)
        face(c,[left,pt(x(2+h),left[1]),*[p(q0) for q0 in np.linspace(2+h,2,42)]],Q,k*small*.65)
        eq(c,r'\Delta A\ \approx\ f(x)\,\Delta x',(960,844),63,small,b.f(3,1.6,.58),{'f':left,'x':right})
    guess=b.on(5,6)
    eq(c,r'G^\prime(x)= f(x)\qquad G(x)=\ ?',(960,843),58,guess,b.f(5,1.41,-.19),{'f':p(2)})
    focus=b.f(7,1.08,-.56)
    if guess:trace(c,pt(x(2),384),p(2),E,(b.t-b.m[5]-1.56)/2.04)
    if not focus:return
    generic=b.f(11,1.32,-.64)
    a=2-.61*generic
    h=(1-b.f(8,2.75,-.11))*1.3+generic*(1.02-b.f(13,2.34)*1.02)
    slope=1/(a*(a+h));gap=1-b.f(14,.78,-.48)
    slopeEnd=G(a)+pt(246,-213*slope)
    A=G(a);B=G(a+h)
    line(c,A+pt(-112,112*213/246*slope),A+pt(439,-439*213/246*slope),STAR,.88*focus,3.3)
    shine(c,B,LILAC,focus);shine(c,A,GRAD,focus)
    comp=focus*(1-generic)
    trace(c,A,B,STAR,(b.t-b.m[7]-.34)/2.47)
    if comp:
        j=b.f(9,1.28,-.36);k=b.f(9,1.16,.92)
        elbow=pt(x(3),A[1])
        line(c,A,mix(A,elbow,j),LILAC,comp*j,3.7)
        line(c,elbow,mix(elbow,slopeEnd,k),EDGE,comp*k,4.3)
        eq(c,'1',mix(A,elbow,.53)+[0,28],34,comp*j,color=LILAC)
        eq(c,r'\frac{1}{4}',elbow+[42,-25],44,comp*k,color=EDGE)
        if k:
            fly=b.f(10,1.69,-.63)
            dest=pt(x(2),384)
            vert=mix(elbow,dest,fly)
            line(c,vert,vert-pt(0,213/4),EDGE,k*comp,5)
            bridge(c,p(2),A,EDGE,fly*comp)
            eq(c,r'\frac{1}{4}',p(2)+[-45,-36],48,fly*comp,color=EDGE)
            trace(c,A,p(2),EDGE,(b.t-b.m[10]-1.77)/2.13)
            txt(c,'斜率',(783,843),42,STAR,k*comp)
            eq(c,r'=\frac{1}{4}=f(2)',(1030,843),57,comp,k,{'f':p(2)})
    if generic:
        corner=pt(B[0],A[1])
        line(c,A,corner,LILAC,1,4);line(c,B,corner,EDGE,1,4)
        eq(c,"h",mix(A,corner,.5)+[0,29],37,generic*gap,color=LILAC)
        bridge(c,p(a),A,SKY,generic)
        trace(c,corner,B,EDGE,(b.t-b.m[11]-.95)/1.72)
        trace(c,A,corner,LILAC,(b.t-b.m[11]-2.67)/1.92)
        finish=b.f(14,.5,-.62)
        eq(c,r"\frac{G(x+h)-G(x)}{h}",(562,842),54,generic*(1-finish),generic,{'G':B,'h':corner})
        add=b.f(12,1.31,-.33);cancel=b.f(13,.8,-.37)
        eq(c,r"=\frac{(x+h)-x}{h\,x(x+h)}",(1053,842),54,(1-fade(cancel,.01,.43)),add)
        eq(c,r"=\frac{1}{x(x+h)}",(1053,842),54,fade(cancel,.53,1)*(1-finish))
        if add>.88:trace(c,(963,849),(1146,849),STAR,b.sweep(12))
        eq(c,r"h\to 0",(1456,844),52,cancel*(1-finish),color=LILAC)
        eq(c,r"G^\prime(x)=\frac{1}{x^2}=f(x)\quad(x>0)",(960,847),60,1,b.f(14,1.56,-.12),{'G':A,'f':p(a)})
        trace(c,A,p(a),EDGE,b.sweep(14))

def sumG(s,c,b):
    change=b.f(17,1.82,-1.55)
    limit=b.f(15,2.74,-.19)
    if change<.5:
        c.push_group()
        x,p,G,area=dual(c,tail=limit)
        eq(c,r'G(x)=-\frac{1}{x}',(1407,653),48,color=GRAD)
        y0=384
        first=b.f(1,2.31,-.38)
        v0=b.f(8,4.52,-.16)
        pinch=b.f(5,3.19,-.16)
        point=1+(.056+.49*(1-pinch))*first+2.944*v0
        if limit:point+=1.90*limit
        colors=[EDGE,SKY,LILAC]
        join=b.f(9,2.87,-.37)
        subdivide=b.f(12,1.77,-.53)
        cancel=b.f(11,2.88,-.33)
        integral=b.f(13,1.75,-.44)
        label=1-b.f(14,.75,-.66)
        for j,col in enumerate(colors):
            left=j+1
            if left>=point:break
            end=min(left+1,point)
            for w in range(18):
                a=left+w/18
                if a>=end:break
                z=min(a+1/18,end)
                r=area(a,z,4)
                face(c,r,col,.49);path(c,r,col,.81-.53*integral,1.25,True)
                elbow=pt(x(z),G(a)[1])
                path(c,[G(a),elbow,G(z)],col,1,2.8)
                # 每条曲边窄带都对应原函数图线的一段真实升高量。
                to=b.f(9,1.06,.76*j+.031*w)
                pa=pt(x(z),G(a)[1]);pb=G(z)
                if 0<to<1:
                    pa=mix(pa,pt(379,pa[1]),to);pb=mix(pb,pt(379,pb[1]),to)
                    line(c,pa,pb,col,.92,6);shine(c,pb,col,.8*sin(pi*to),4)
                if to==1:line(c,pt(379,pa[1]),pt(379,pb[1]),col,1,6)
            if point>=left+1:
                bridge(c,p(left+1),G(left+1),col,.63*(1-integral) if j<2 else 1-limit)
        if point>4:
            face(c,area(4,point),LILAC,.48)
            line(c,pt(379,G(4)[1]),pt(379,G(point)[1]),LILAC,1,6)
        if first and b.t<b.m[7]:
            upper=b.f(2,1.11,-.18);lower=b.f(3,1.15,-.24)
            k=1-b.f(6,.82,-.94)
            l=p(1);r2=p(point)
            xtop=pt(r2[0],l[1]);xlow=pt(l[0],r2[1])
            crv=[p(qt0) for qt0 in np.linspace(point,1,38)]
            if k:
                eq(c,'h',pt(.5*(l[0]+r2[0]),145),28,first*k,color=LILAC)
                line(c,l-[0,4],xtop-[0,4],LILAC,first*k,2.64)
                face(c,[l,xtop,*crv],Q,.61*upper*k*(1-.7*lower))
                if b.pulse(2):
                    trace(c,l,xtop,Q,(b.t-b.m[2]-.52)/1.66)
                    trace(c,xtop,r2,Q,(b.t-b.m[2]-2.06)/1.72)
                path(c,[l,xtop,pt(r2[0],384)],Q,k*upper,3.9)
                face(c,[xlow,*crv],LILAC,.61*lower*k)
                line(c,xlow,r2,LILAC,lower*k,4)
                for j,(name,w,col) in enumerate([('左端高度',213,Q),('平均高度',213/point,STAR),('右端高度',213/point**2,LILAC)]):
                    op=[upper,b.f(4,.91,-.44),lower][j]*k
                    o=pt(1158,180+56*j)
                    txt(c,name,o-[81,0],26,col,op)
                    line(c,o,o+pt(2*w,0),col,op,6)
                    shine(c,o+[2*w,0],col,op,5)
                    trace(c,o,o+[2*w,0],col,(b.t-b.m[4]-1.39-.84*j)/1.49)
                eq(c,r"f(x+h)\ \leq\ \frac{\Delta A}{h}\ \leq\ f(x)",(964,839),60,k,b.f(4,2.28,-.05),{'f':l,'h':r2,'A':p((1+point)/2)})
            if pinch and b.t>b.m[6]-.4:
                q0=b.f(6,.85,-.13)*(1-b.f(7,.72,-.75))
                line(c,G(1)+[-9,213/246*9],G(1)+[153,-213/246*153],STAR,q0,3.8)
                trace(c,l,G(1),STAR,b.sweep(6))
                eq(c,r"\frac{dA}{dx}=f(x)=G^\prime(x)",(960,844),59,q0)
        if first:
            bridge(c,p(1),G(1),STAR,1)
            bridge(c,p(point),G(point),STAR,first*(1-limit))
            if b.t<b.m[9]:
                shine(c,G(point),STAR,first)
                eq(c,r'dA=f(x)\,dx=dG',(963,839),61,1-b.f(9,.82,-.68),b.f(7,2.46,-.4),{'A':p(point),'f':p(point),'G':G(point)})
                if b.t<b.m[8]:
                    # 放大单条增量而不伪装成整张图的真实长度。
                    q=b.pulse(7)
                    trace(c,p(point),G(point),EDGE,b.sweep(7))
                    txt(c,"一个窄条对应一段上升",(888,677),28,EDGE,q)
        if not first:
            face(c,area(1,4),JADE,.23*(1-b.f(1,.84,-.86)))
            trace(c,G(1),p(1),STAR,b.sweep(0))
            spotlight(c,G(4),67,GRAD,(b.t-b.m[0]-1.15)/2.79)
        if join:
            cap=join*(1-fade(subdivide,0,.48))
            for j,(x0,z,col) in enumerate([(408,'G(a)-G(r)',EDGE),(956,'G(b)-G(a)',SKY),(1501,'G(R)-G(b)',LILAC)]):
                eq(c,z,(x0,842),46,cap,b.f(9,1.03,j*.74),{'G':pt(379,G(j+1)[1])},col)
            for pos in [677,1235]:eq(c,'+',(pos,842),47,cap)
            for ix,(l,r) in enumerate([(343,1020),(891,1565)]):
                k=b.f(11,1.16,ix*1.29)
                if b.pulse(10) or k:
                    for xx in [l,r]:
                        trace(c,(xx-50,885),(xx+42,885),colors[ix],(b.t-b.m[10]-ix*1.21)/1.44)
                        line(c,pt(xx-52,879),mix(pt(xx-52,879),pt(xx+42,811),k),Q,cap*k,4)
            for j,cap0 in enumerate(['r','a','b','R']):
                eq(c,cap0,pt(x(j+1)-29,[234,285,318,327][j]),36,join*label,color=STAR)
        if subdivide:
            tr=b.f(12,4.68,.06)
            a=fade(subdivide,.5,1)*(1-fade(integral,0,.43))
            for j in range(54):
                for div in range(3):
                    cut=1+j/18+(1+div)/72
                    if tr*3>cut-1:line(c,p(cut),pt(x(cut),384),EDGE,a*.57,1.06)
            eq(c,r"\sum_i f(x_i)\,\Delta x_i\ \longrightarrow\ \int_r^R f(x)\,dx",(960,843),56,a,tr,{'∑':G(1),'x':p(2),'r':p(1),'R':p(4)})
        if integral:
            eq(c,r"\int_r^R f(x)\,dx=G(R)-G(r)",(960,840),60,label,fade(integral,.48,1),{'G':pt(379,574),'r':p(1),'R':p(4),'f':p(2)})
            trace(c,G(4),G(1),GRAD,b.sweep(13))
            sub=b.f(14,1.12,-.58);res=b.f(16,1.52,-.6)
            eq(c,r'\int_r^R\frac{dx}{x^2}=-\frac{1}{R}-\left(-\frac{1}{r}\right)',(961,843),58,sub*(1-fade(res,0,.38)),sub,{'r':G(1),'R':G(4)})
            trace(c,G(4),pt(978,805),GRAD,(b.t-b.m[14]-.09)/1.49)
            trace(c,G(1),pt(1135,805),GRAD,(b.t-b.m[14]-1.32)/1.66)
            if limit:
                eq(c,r'R\rightarrow\infty',(1570,314),44,limit,color=LILAC)
                trace(c,pt(991,894),pt(1116,894),STAR,(b.t-b.m[16]-.96)/1.98)
                eq(c,r'G(R)\to0',(1585,578),39,limit,color=GRAD)
                eq(c,r'\int_r^\infty\frac{dx}{x^2}=0+\frac{1}{r}=\frac{1}{r}',(960,845),58,res,fade(res,.38,1),{'0':pt(1720,492),'r':p(1)})
        c.pop_group_to_source();c.paint_with_alpha(1-2*change)
    if change>=.5:
        change=2*change-1
        up=b.f(18,3.23,-.14)
        gy=589;mag=78+234*up
        x,p,curve,area=graph(255,155,gy,mag);end=1422/155
        board(c,138,135,1640,531,change)
        chart_axes(c,x,p,gy,end,[1,2,4,8],change)
        path(c,curve(1,end),E,change,3.8)
        eq(c,r'\to\infty',(1606,517),46,change,color=EDGE)
        face(c,area(1,2),EDGE,.57*change*(1-b.f(20,.73,-.65)))
        trace(c,pt(x(1),gy),pt(x(2),gy),EDGE,(b.t-b.m[17]-1.04)/2.87)
        alpha=1-b.f(20,.73,-.65)
        if alpha:
            if up:trace(c,pt(x(1),511),p(1),STAR,b.sweep(18))
            lab=pt(1314,245)
            eq(c,r"f(x)=\frac{1}{x^2}",lab,50,change*(1-fade(up,.0,.47)))
            eq(c,r"4f(x)=\frac{4}{x^2}",lab,50,fade(up,.55,1))
            v1=b.f(18,.69,-.67)
            eq(c,r"\int_1^2\frac{dx}{x^2}=1-\frac{1}{2}=\frac{1}{2}",(960,830),61,change*(1-v1),b.f(17,1.48,-.48),{'1':p(1),'2':p(2)})
            eq(c,r"4\times\frac{1}{2}=2",(960,836),66,up*alpha)
        txt(c,"1 格 = 2 份",(938,200),33,STAR,b.f(19,1.1,-.6))
        meter(c,b,20,x,area,gy,end,[JADE,SKY,LILAC,STAR],True)


def spheres(s,alpha=1):
    s.aura(size=3.81,a=.29,n=18)
    s.charge(O,.354,Q)
    s.ray(O,4.17*X,.21)
    for j in (1,2,4):s.shell(O,ONES*j,STEEL,(.91 if j!=2 else 1.15)*alpha)

def scalar(s,c,b):
    # 横轴的单位刻度移到原点和测量位置之间；转过一圈扫出同读数的球壳。
    fly=b.f(0,4.8,-.51)
    shell=b.f(1,4.05,-.8);turn=sin(pi*shell)
    end=b.after(6,1.81,-.11)
    s.cam(255+392*fly+240*end,589-157*fly+38*end,155-77*fly+2*end,
          -.44*turn,.28*turn,1-.78*turn,sweep=shell,openq=b.f(1,2.52,.45))
    spheres(s,fade(shell,0,.13))
    s.rod(O,4*X,.015,LILAC,(1-end)*.84)
    P=2*X
    theta=-1.3*sin(pi*b.f(2,2.88,-.18))
    pilot=2*(cos(theta)*X+sin(theta)*Y)
    s.charge(pilot,.137,Q)
    trial=b.f(4,1.2,-.14)
    inside=b.f(4,1.82,b.offset(4,1)-.65)
    approach=b.f(6,3.39,-.33)
    d=(trial-2*inside)*(1-approach)
    loc=P+d*X
    if abs(d)>.009:
        s.rod(P,loc,.025,EDGE,1)
        s.ball(loc,.1,EDGE)
    for r0 in [1,2,4]:
        s.ball(r0*X,.065,STAR,.81*(1-b.f(3)))
        if 0<shell<1:
            plane=cos(TAU*shell)*X+sin(TAU*shell)*Z
            rim=[r0*(cos(w)*plane+sin(w)*Y) for w in np.linspace(-pi/2,pi/2,39)]
            for p,q in zip(rim,rim[1:]):
                if q[2]<=0 or q[1]>=0:s.rod(p,q,1.48/s.zoom,EDGE,.8*span(shell,0,1,.08))
    s.paint(c)
    if fly<1:
        x,p,curve,area=graph(255,155,589,312)
        path(c,curve(1,9),E,1-fly,3.6)
        face(c,area(1,9),JADE,.38*(1-fly))
        line(c,s.project(4*X),pt(1692,589),LILAC,(1-fly),2.4)
    show=1-b.f(3,.69,-.48)
    for r0 in (1,2,4):
        a=s.project(r0*X)
        eq(c,str(r0),a+[0,43],34,show,color=LILAC)
        k=b.f(1,1.2,.61*r0)*show
        z=s.project(r0*X)+[72+46*r0, -60*r0]
        guide(c,a,z+[-76,0],SKY,.73*k)
        eq(c,f'U={4//r0}',z,41,k,color=SKY)
    tex=b.f(1,1.61,-.21)*(1-end)
    eq(c,r"U(r)=\int_r^\infty\frac{4}{x^2}\,dx=\frac{4}{r}",(1482,209),49,tex,b.f(1,2.35,-.36),{"r":s.project(P),"x":s.project(X)})
    if b.pulse(2):
        bp=s.project(pilot)
        shine(c,bp,STAR,b.pulse(2))
        trace(c,bp,(1320,222),EDGE,b.sweep(2))
    if b.f(3):
        a=b.f(3,1.21,-.27)*(1-end)
        p=s.project(P)
        shine(c,p,STAR,a)
        eq(c,'P',p+[17,-42],33,a)
        txt(c,'固定点',(1316,336),30,NOTE,a)
        eq(c,"U(2)=2",(1512,336),43,a,color=STAR)
        if trial:
            h=s.project(loc)
            guide(c,h,pt(1215,450),EDGE,trial*.52*(1-end))
            txt(c,'探点',(1285,450),31,EDGE,trial*(1-end))
            length=4/(2+d)
            block(c,1384,464,79*length,29,JADE,.78*trial*(1-end))
            line(c,pt(1542,418),pt(1542,480),STAR,trial*(1-end),2.7)
            if d in [-1,1]:
                eq(c,'4' if d<0 else r'\frac{4}{3}',(1765,448),42,trial*(1-end),color=EDGE)
            line(c,p+pt(0,73),h+pt(0,73),LILAC,trial*(1-end),3.9)
            if b.f(5):
                amt=b.f(5,1.25,-.25)*(1-end)
                vals=[(abs(d),LILAC,r'\Delta l'),(length-2,EDGE,r'\Delta U')]
                for i,(value,col,title) in enumerate(vals):
                    left=pt(1150,586+87*i)
                    eq(c,title,left+[-88,0],41,amt,color=col)
                    line(c,left,left+[498,0],col,.17*amt,2)
                    line(c,left,left+[235*value,0],col,amt,9)
                    shine(c,left+[235*value,0],col,amt,6)
                eq(c,r"\frac{\Delta U}{\Delta l}\ \to\ \frac{dU}{dl}",(960,832),56,amt,b.f(5,1.85,1.27),{"U":pt(1283,673),"l":pt(1283,586)})
                if approach:trace(c,pt(1245,635),pt(1044,822),STAR,b.sweep(6))

def dot(s,c,b):
    focus=b.f(0,3.69,-.44)
    if b.t>=b.m[11]-.33:return slope(s,c,b)
    retire=b.f(6,.53,-.79)
    x0=887-292*focus
    zoom=80+6*focus
    active=b.f(6,3.06,-.23)*(1-b.f(11,1.92,-2.25))
    if active:
        coordinates(s,c,b,active)
        return
    s.cam(x0,470-18*focus,zoom,0,0,1,sweep=1,openq=1)
    spheres(s)
    P=2*X;G=P-1.26*X
    phi=pi-pi/3*focus
    u=cos(phi)*X+sin(phi)*Y
    unit=b.f(5,2.31,-.33)
    d=1.92-.66*unit
    tip=P+d*u;foot=P+d*cos(phi)*X
    k=b.f(1,2.11,-.45)
    s.charge(P,.137,Q)
    s.vec(P,G,GRAD,1,4.42)
    s.vec(P,tip,JADE,focus*(1-retire),4.35)
    if k:
        s.rod(P,foot,.063,EDGE,k*(1-retire))
        s.rod(foot,tip,.026,JADE,.79*k*(1-b.f(3)))
    s.paint(c)
    p,g,t,h=map(s.project,[P,G,tip,foot])
    eq(c,'P',p+[20,46],34,1-retire)
    eq(c,r'\nabla U',g+[-9,55],44,color=GRAD)
    pre=1-retire
    if pre:
        eq(c,r'\theta',p+[-83,-38],34,k*pre,color=STAR)
        ang=np.linspace(pi,phi,29)
        path(c,[p+pt(cos(w),-sin(w))*53 for w in ang],STAR,k*pre,2.45)
        guide(c,h,t,EDGE,k*pre)
        path(c,[h+[14,0],h+[14,-14],h+[0,-14]],STAR,k*pre,2.4)
        cap=b.on(2,3)
        line(c,t,t+[0,t[1]-p[1]],EDGE,.18*cap,2.1)
        trace(c,h,t,EDGE,b.sweep(2))
        trace(c,p,h,GRAD,b.sweep(3))
        if focus:
            guide(c,t,pt(1530,506)+pt(-.5,-sqrt(.75))*d*160,EDGE,.49*focus*(1-retire))
        eq(c,r'd\vec l' if not unit else r'\hat l',t+[-17,-44],41,focus*(1-retire),color=EDGE)
    if focus:
        # 放大自 P 出发的同一小步。两张量尺都由屏幕上的投影实际长度驱动。
        a=focus*(1-retire)
        A=mix(p,pt(1530,506),focus);D0=mix(t,pt(1530,506)+pt(-.5,-sqrt(.75))*d*160,focus)
        F=pt(D0[0],A[1])
        arrow(c,A,D0,JADE,a,4.2,17)
        arrow(c,A,A-pt(382,0),GRAD,a*.54,3.4,12)
        guide(c,D0,F,JADE,a*k)
        line(c,F,A,EDGE,k*a,7)
        trace(c,D0,F,EDGE,(b.t-b.m[1]-.8)/2.43)
        trace(c,A,F,STAR,(b.t-b.m[4]-.18)/2.86)
        trace(c,F,pt(1463,587),EDGE,(b.t-b.m[4]-2.99)/2.02)
        trace(c,A,D0,JADE,(b.t-b.m[5]-2.12)/1.92)
        path(c,[F+[17,0],F+[17,-17],F+[0,-17]],STAR,k*a,2)
        path(c,[A+pt(cos(w),-sin(w))*84 for w in np.linspace(phi,pi,34)],STAR,k*a,2.6)
        eq(c,r'\theta',A+[-102,-56],37,k*a,color=STAR)
        txt(c,'切向',(F[0]-67,(F[1]+D0[1])*.5),31,JADE,k*a*(1-b.f(3)))
        txt(c,'有向投影',(1463,567),29,NOTE,k*a)
        eq(c,r'dl\cos\theta',(1463,624),45,a*(1-fade(unit,0,.47)),b.f(3,1.56,-.18),{'l':t},EDGE)
        eq(c,r'\cos\theta',(1463,624),45,a*fade(unit,.52,1),color=EDGE)
        eq(c,r'dU=|\nabla U|\,dl\cos\theta=\nabla U\cdot d\vec l',(955,833),58,1-fade(unit,0,.45),b.f(4,2.92,-.17),{'U':g,'l':t,'θ':F})
        eq(c,r'\frac{dU}{dl}=\nabla U\cdot\hat l',(960,833),60,fade(unit,.45,1)*(1-retire),unit,{'l':t,'U':g})
 

def slope(s,c,b):
    # 由上一段的 G(x)=-1/x 取回曲线斜率。等比例双轴让切线三角形的边长可直接比较。
    t=b.t;P=2*X;G=P-1.26*X
    open_=b.f(11,1.58,-.25)
    s.cam(595-65*open_,452,86+2*open_,0,0,1,openq=1)
    spheres(s)
    s.charge(P,.137,Q)
    s.vec(P,G,GRAD,1,4.75)
    s.paint(c)
    o,p,g=map(s.project,[O,P,G])
    eq(c,'P',p+[31,-39],34)
    eq(c,r'\nabla U',g+[1,66],44,color=GRAD)
    draw=b.f(11,2.74,.39)
    offset=b.offset(12,1)
    go=b.f(12,2.48,offset-.16)
    read=b.f(13,1.62,-.2)
    inside=b.f(14,2.56,-.22)
    length=b.f(14,1.18,b.offset(14,1)-.52)
    guide(c,o,o+[0,127],LILAC,.75*open_)
    guide(c,p,p+[0,127],LILAC,.75*open_)
    line(c,o+[0,123],p+[0,123],LILAC,open_,3.4)
    eq(c,'r=2',mix(o,p,.50)+[0,174],43,open_,color=LILAC)
    trace(c,o+[0,123],p+[0,123],LILAC,(t-b.m[11]-.04)/2.27)
    spotlight(c,g,79,GRAD,(t-b.ends[11]+.4)/2.85)
    orig=pt(1163,655)
    def at(x,y):return orig+pt(100*x,-100*y)
    point=at(2,2)
    arrow(c,orig,at(5.18,0),NOTE,.89*open_,2.35,12)
    arrow(c,orig,at(0,4.52),NOTE,.89*open_,2.35,12)
    eq(c,'U',at(-.41,4.45),41,open_)
    eq(c,'r',at(5.48,0),41,open_,color=LILAC)
    for x in (1,2,4):
        mark=b.f(11,.53,.23+x*.34)
        q=at(x,4/x)
        guide(c,at(x,0),q,LILAC,.52*mark)
        eq(c,str(x),at(x,-.39),35,mark,color=LILAC)
        shine(c,q,STAR,mark,4.8 if x!=2 else 7.1)
    if draw:
        path(c,[at(x,4/x) for x in np.linspace(1,1+3.67*draw,116)],SKY,open_,3.89)
    guide(c,p,point,NOTE,.48*draw)
    eq(c,'P',point+[20,-46],34,draw,color=STAR)
    eq(c,r'U(r)=\frac{4}{r}',(1340,167),51,open_)
    link=b.f(12,1.51,.41)
    eq(c,r'=-4G(r)',(1540,167),50,link,link,{'r':point})
    eq(c,r'G(r)=-\frac{1}{r}',(531,229),50,link*(1-b.f(13)),color=STAR)
    trace(c,pt(613,269),pt(675,269),STAR,(t-b.m[12]-.19)/2.4)
    trace(c,pt(1454,208),pt(1614,208),GRAD,(t-b.m[12]-2.24)/2.27)
    eq(c,r'|\nabla U(P)|=\;?',(530,858),54,open_*(1-b.f(12,.47,-.57)),color=GRAD)
    if go:
        path(c,[at(2-1.26*go,2+1.26*go),at(2+1.65*go,2-1.65*go)],STAR,1,3.43)
        trace(c,point,at(3,1),E,(t-b.m[12]-offset-.46)/2.54)
        trace(c,p,p+[131,0],LILAC,(t-b.m[12]-offset-.31)/2.23)
        eq(c,r"\frac{dU}{dr}=-4G'(r)=-\frac{4}{r^2}",(535,837),51,go,go,{'r':p,'U':point})
    if read:
        # 在切线上量步长与下降量，切线端点不冒充 U(3)。
        stop=at(3,1)
        h=at(3,2)
        guide(c,point,h,EDGE,read)
        line(c,h,mix(h,stop,read),EDGE,read,3.25)
        path(c,[h+[-13,0],h+[-13,13],h+[0,13]],STAR,read,2.2)
        eq(c,'+1',mix(h,point,.5)+[0,-28],32,read,color=EDGE)
        eq(c,'-1',mix(h,stop,.5)+[39,0],34,read,color=EDGE)
        txt(c,'沿切线量',(1611,363),26,NOTE,read)
        eq(c,r'\left.\frac{dU}{dr}\right|_{r=2}=-\frac{4}{2^2}=-1',(1146,837),54,read,read,{'2':p+[0,127],'1':stop})
    if inside:
        trace(c,at(3,1),point,GRAD,(t-b.m[14]-.12)/2.51)
        trace(c,p,g,GRAD,(t-b.m[14]-.18)/2.49)
        txt(c,'向内上升最快',(526,276),32,STAR,inside)
        eq(c,r'|\nabla U(P)|=1',(1615,837),50,length,length,{'U':g,'1':point},GRAD)
        spotlight(c,g,73,GRAD,(t-b.m[14]-b.offset(14,1)-.38)/2.39)


# 在 P 上测方向分量，第三把尺子在 xz 平面，与向内的梯度夹角 60°。
DIRS=(X,Y,-.5*X+sqrt(.75)*Z)
OBSERVED=(-1,0,.5)
def reading_label(x):
    return {-1:'-1',0:'0',.5:r'+\frac{1}{2}'}[x]

def compare(c,b,phase,grad,read,subtract=0):
    # 左起依次为方向、计算投影、另一支矢量的给定测量；相减时才显示最后一栏。
    board(c,1035,490,796,393,phase)
    txt(c,'方向',(1132,546),28,NOTE,phase)
    eq(c,r'\nabla U\cdot\hat l',(1343,546),40,phase,color=GRAD)
    eq(c,r'\vec A\cdot\hat l',(1541,546),40,phase,color=E)
    eq(c,r'\vec D\cdot\hat l',(1733,546),40,subtract,color=STAR)
    line(c,(1071,590),(1791,590),NOTE,.32*phase,1.7)
    for i,d in enumerate(DIRS):
        y=643+i*91
        calc,obs=grad[i],read[i]
        txt(c,['向外','切向','斜向内'][i],(1132,y),29,EDGE,calc)
        eq(c,reading_label(round(float(-X@d),4)),(1343,y),43,calc,color=GRAD)
        eq(c,'=',(1443,y),38,obs*(1-subtract),color=NOTE)
        shown=reading_label(OBSERVED[i])
        if subtract and i!=1:shown=r'\left('+shown+r'\right)'
        eq(c,shown,(1541,y),43,obs,color=E)
        if subtract:
            timing=(b.t-b.m[1]-1.06-i*1.24)
            show=fade(timing,.58,1.18)
            trace(c,pt(1343,y+41),pt(1541,y+41),STAR,timing/1.02)
            eq(c,'-',(1443,y),41,subtract,color=NOTE)
            eq(c,'=0',(1714,y),45,show,color=STAR)
            line(c,(1672,y+39),(1756,y+39),STAR,span(timing,.74,2.12,.45),3.8)

def three(s,c,b):
    projection(s,c,b,False)
def basis(s,c,b):
    projection(s,c,b,True)

def projection(s,c,b,proof):
    t=b.t
    P=2*X;G=P-1.26*X
    if proof:
        intro=outside=tangent=tilt=oblique=orbit=1
        grad=read=[1,1,1]
        sub=b.f(1,1.06,-.13)
        sample=b.f(2,1.66,-.24)*(1-b.f(4,2.45,.96))
        show=b.f(3,1.87,-.22)*(1-b.f(4,1.15,3.68))
        solve=b.f(5,1.42,-.96)
        return_cam=b.f(3,2.12,-2.35)
    else:
        intro=b.f(0,1.32,-.54)
        outside=b.f(2,2.27)
        tangent=b.f(5,2.63)
        tilt=b.f(8,3.85,-.13)
        oblique=b.f(9,2.76,.0)
        orbit=b.f(14,3.38,-.21)
        sub=show=solve=return_cam=0
        sample=b.f(8,1.64,1.07)*(1-b.f(9,1.02,-.27))
        grad=[b.f(i,.62,d) for i,d in [(3,2.21),(6,-.53),(12,1.08)]]
        read=[b.f(i,.52,d) for i,d in [(4,.58),(6,-.45),(13,.58)]]
    side=orbit*(1-return_cam)
    first_tilt=tilt*(1-orbit)+return_cam
    pitch=first_tilt*pi/2+.64*side
    zoom=88+48*fade(tilt,.24,1)+13*side
    s.cam(530-97*tilt,452,zoom,.56*side,pitch,1-.52*side,openq=1)
    s.aura(size=3.81,a=.29,n=18)
    s.charge(O,.354,Q)
    s.ray(O,4.17*X,.21)
    for j in (1,2,4):
        a=1-fade(tilt,0,.21) if j==4 else 1-.68*tilt
        if a:s.shell(O,ONES*j,STEEL,(1.15 if j==2 else .91)*a)
    s.charge(P,.137,Q)
    s.vec(P,G,GRAD,1,5.45)
    # 第一、二把尺子张成一张平面。先看法线方向上的盲区，再把第三把尺子旋出平面。
    d=norm(mix(norm(X+Y),X,outside))
    d=norm(mix(d,Y,tangent))
    d=norm(mix(d,DIRS[2],oblique))
    head=P+1.26*d
    if not proof:
        s.rod(P-1.59*d,P+1.93*d,.015,EDGE,.52*intro*(1-orbit))
        s.vec(P,head,EDGE,intro*(1-orbit),4.4)
    for i,q in enumerate(DIRS):
        amount=(tangent*(1-tilt)*.34 if i==0 else 0)+orbit*(1-return_cam)*(1-sub)
        s.vec(P,P+2.12*q,[SKY,EDGE,LILAC][i],amount*(1-solve),3.22)
    # 虚线候选具有与梯度相同的前两个投影，但多一个垂直平面的分量。
    H=G+1.47*sample*Z
    if sample:
        for j in range(11):
            s.rod(mix(P,H,j/11),mix(P,H,(j+.56)/11),.017,E,.98)
        s.ball(H,.045,E,.96)
        if proof:s.vec(H,G,STAR,.98,3.69)
        else:s.rod(G,H,.011,STAR,.81)
    s.paint(c)
    p,g,h,end=map(s.project,[P,G,H,head])
    plane=max(orbit,fade(tangent,.68,1))*(1-solve)
    if plane:
        pane=panel(s,P-.47*X,1.76,X,Y)
        glass(c,pane,SKY,plane*.92,2.14,.085)
    eq(c,'P',p+[34,45],32)
    eq(c,r'\nabla U',g+[8,-71],40,color=GRAD)
    if sample:
        eq(c,r'\vec A\;?',h+[50,20],37,fade(sample,.56,1),color=E)
        txt(c,'假设有垂直分量',(524,800),30,STAR,fade(sample,.45,1))
    if orbit and not return_cam and sub<1:
        for i,q in enumerate(DIRS):
            point=s.project(P+2.12*q)
            eq(c,r'\hat l_'+str(i+1),point+norm(point-p)*40,36,orbit*(1-sub),color=[SKY,EDGE,LILAC][i])
    compare(c,b,1 if proof else b.f(3,.68,.35),grad,read,sub)
    if proof:
        # D = 梯度 − A。在第二个视角里从候选 A 的尖端回到梯度尖端。
        if sample:
            eq(c,r'\vec D',mix(h,g,.5)+[-44,0],40,fade(sample,.48,1),color=STAR)
        # 零差时两支实体箭头会相互遮挡，按实际端点描出 A 的金色内线和梯度的粉色外缘。
        solid=b.f(4,1.43,1.86)
        if solid:
            arrow(c,p,h,E,solid,4.26,17)
            eq(c,r'\vec A',mix(g,p,.5)+[0,57],41,solid,color=E)
        if show:
            ruler=DIRS[2]
            foot3=H+((G-H)@ruler)*ruler
            f=s.project(foot3)
            guide(c,s.project(H-1.84*ruler),s.project(H+1.26*ruler),EDGE,show)
            guide(c,g,f,STAR,show)
            line(c,h,f,EDGE,show,6.3)
            shine(c,f,EDGE,show,6.5)
            if np.linalg.norm(h-f)>30:
                u=norm(h-f);w=norm(g-f)
                path(c,[f+u*15,f+(u+w)*15,f+w*15],STAR,show,2.41)
            trace(c,h,f,EDGE,(t-b.m[3]-.59)/1.9)
        eq(c,r'\vec D=\nabla U-',(1405,191),53,sub,sub,{'U':g})
        eq(c,r'\vec A',(1551,191),53,sub,sub,{'A':p},E)
        txt(c,'还有可能不同吗？',(1440,309),36,STAR,1-sub)
        for j in range(3):
            trace(c,pt(1299,681+91*j),pt(1585,681+91*j),EDGE,(t-.44-j*1.51)/1.4)
        if b.f(2):
            txt(c,'若差矢量有长度',(1434,298),31,NOTE,b.f(2)*(1-b.f(4)))
            eq(c,r'\vec D\cdot\hat l_3\ne 0',(1434,390),45,b.f(3,1.38,.92)*(1-b.f(4,.68,-.01)),color=EDGE)
            trace(c,pt(1664,865),pt(1764,865),STAR,(t-b.m[4]+.13)/2.42)
            eq(c,r'\vec D=\vec 0',(1434,332),57,b.f(4,1.28,2.53),color=STAR)
        eq(c,r'\nabla U(P)=',(476,820),54,solve,solve,{'U':g})
        eq(c,r'\vec A(P)',(667,820),54,solve,solve,{'A':p},E)
        if solve:
            trace(c,p,g,E,(t-b.m[5]-.67)/1.92)
            spotlight(c,g,84,STAR,(t-b.m[5]-3.92)/2.46)
        return
    # 两条带正负号的尺子共用同一个零点。静止后才显示特殊值。
    txt(c,'计算投影',(1193,162),30,GRAD,intro)
    txt(c,'实测投影',(1632,162),30,E,intro)
    unknown=intro*(1-b.f(3,.56,-.39))
    txt(c,'待测矢量',(1336,684),32,NOTE,unknown)
    eq(c,r'\vec A(P)\;?',(1539,684),51,unknown,color=E)
    spotlight(c,pt(1539,684),114,E,(t-b.m[0]-1.16)/2.59)
    trace(c,p,end,EDGE,(t-b.m[1]+.14)/2.77)
    for j,(color,visibility) in enumerate([(GRAD,grad),(E,read)]):
        yy=260+138*j
        o=pt(1441,yy)
        eq(c,[r'\nabla U\cdot\hat l',r'\vec A\cdot\hat l'][j],(1135,yy),45,intro,color=color)
        line(c,o-[194,0],o+[194,0],SKY,.61*intro,2.53)
        for i in (-1,0,1):
            q=o+pt(174*i,0)
            line(c,q-[0,9],q+[0,9],NOTE,intro,2)
            if j==1:eq(c,['-1','0','+1'][i+1],q+[0,37],29,intro,color=NOTE)
        val=float(-X@d)
        # 方向旋转时计算尺连续变化，实测尺从上次读数退场。
        if not j:
            strength=b.f(3,1.22,.23)*(1-b.f(8,.83,-.19))+b.f(11,1.18,1.24)
        else:
            strength=read[0]*(1-b.f(5,.59))+read[1]*(1-b.f(8,.68))+read[2]
            val=OBSERVED[2 if oblique else 1 if tangent==1 else 0]
        act=0 if tangent==0 else 1 if oblique==0 else 2
        q=o+pt(174*val*(1 if j else strength),0)
        line(c,o,q,color,strength,8.2)
        shine(c,q,color,strength,6)
        label=visibility[act]*(1-fade(tilt,0,.25) if act==1 else 1)
        eq(c,reading_label(OBSERVED[act]),(1758,yy),46,label,color=color)
        if not j and not tilt:
            progress=(t-b.m[3]+.11)/1.62
            shine(c,mix(g,q,fade(progress,0,1)),GRAD,span(progress,0,1,.19),8)
        for i,k in enumerate([3,6,12] if not j else [4,6,13]):
            if visibility[i]:
                phase=(t-b.m[k]-[2.16 if j else 3.61,.19,1.87][i])/1.37
                if 0<phase<1:
                    left=pt(1343+198*j-42,684+91*i)
                    line(c,left,left+pt(84*fade(phase,.04,.85),0),color,span(phase,0,1,.21),3.5)
    if orbit:
        txt(c,'三个方向不共面',(532,857),31,EDGE,orbit)
    else:
        alpha=intro*(1-fade(tilt,.05,.7))+.99*oblique
        if alpha and np.linalg.norm(end-p)>25:
            d2=norm(end-p)
            eq(c,r'\hat l',end+d2*20+pt(d2[1],-d2[0])*42,43,alpha,color=EDGE)
        eq(c,r'|\nabla U(P)|=1',(532,156),43,intro,color=GRAD)
        a=fade(outside,.93,1)*(1-fade(tilt,.05,.64))
        if a:
            foot=p+float(-X@d)*(end-p)
            guide(c,g,foot,GRAD,a)
            if tangent:
                trace(c,p,end,EDGE,(t-b.m[5]-.5)/1.52)
                shine(c,foot,STAR,a,6)
            if tangent==1:
                path(c,[p+[-22,0],p+[-22,-22],p+[0,-22]],STAR,a,2.52)
        ruler=fade(oblique,.78,1)
        if ruler:
            spotlight(c,p+[-67,30],64,STAR,(t-b.ends[10]-.14)/2.61)
            ang=[p+31*pt(-cos(w),sin(w)) for w in np.linspace(0,pi/3,32)]
            path(c,ang,STAR,ruler,2.73)
            trace(c,p,end,EDGE,(t-b.m[10]+.35)/2.37)
            eq(c,r'60^\circ',p+[-67,30],29,ruler,color=STAR)
            k=b.f(11,2.09)
            ft=p+.5*(end-p)
            if k:
                guide(c,g,mix(g,ft,k),GRAD,1)
                shine(c,mix(g,ft,k),STAR,1,5)
                u=norm(g-ft);v=norm(p-ft)
                path(c,[ft+13*u,ft+13*(u+v),ft+13*v],STAR,fade(k,.72,1),2.4)
                line(c,p,ft,GRAD,fade(k,.69,1),6.7)
                trace(c,p,ft,STAR,(t-b.m[11]-1.85)/1.75)
                progress=(t-b.m[11]-2.67)/1.72
                shine(c,mix(ft,pt(1528,260),fade(progress,0,1)),GRAD,span(progress,0,1,.21),8)
            eq(c,r'1\times\cos 60^\circ=+\frac{1}{2}',(527,819),53,1-b.f(14,.49,-.59),b.f(12,1.66,-.22),{'1':g,'6':p},GRAD)
        if sample:guide(c,g,h,STAR,.92)
        spotlight(c,p,89,STAR,(t-b.ends[1])/(b.m[2]-b.ends[1]))
        spotlight(c,p,63,EDGE,(t-b.ends[7])/(b.m[8]-b.ends[7]))

# 用同一个三维流速场检验散度和公共面。x 轴上的流线按 dt=dx/v 积分后推进。
def speed(x):return 2+x-.5*x**3
SX=np.linspace(-1.92,1.92,2049)
ST=np.cumsum(np.r_[0,np.diff(SX)/speed((SX[1:]+SX[:-1])/2)])
def flow(s,t,a,amount=1):
    for i in range(3):
        for j in range(3):
            z=(j-1)*.74
            y=(i-1)*.74
            light=1 if j==2 or i==1 and j==1 else .48
            if amount<1:
                level=fade(amount,(2-j)*.19+.11*abs(i-1),.9)
            else:level=1
            for k in range(3):
                phase=(t*.154+k/3+i*.11+.37*j)%1
                x=np.interp(phase*ST[-1],ST,SX)
                f=a*light*span(phase,0,1,.081)*level
                if f>.02:
                    q=pt3(x,y,z)
                    d=.135*speed(x)
                    if s.zoom>210:f*=span(s.project(q)[1],144,738,52)
                    if f>.02:s.vec(q-.50*d*X,q+.50*d*X,E,f,2.24 if light<1 else 2.86)
def pt3(a,b,c):return np.array([a,b,c],float)
def panel(s,o,h,u,vv):
    A=u*h;B=vv*h
    return [s.project(z) for z in (o-A-B,o+A-B,o+A+B,o-A+B)]
def glass(c,lst,col,a,w=2.0,level=.12):
    face(c,lst,col,a*level);path(c,lst,col,a*.82,w,True)
def square(s,x=0,h=1):return panel(s,x*X,h,Y,Z)
def cube(s,c,o,h,a=1,color=SKY,accent=0,shared=0):
    for i,(n,u,vv) in enumerate([(X,Y,Z),(Z,X,Y),(Y,Z,X)]):
        for sign in [-1,1]:
            q=panel(s,o+h*n*sign,h,u,vv)
            alpha=1-shared if i==0 and sign*o[0]<0 else 1
            glass(c,q,color,a*(.55 if sign==-1 else 1)*alpha,1.97,.058)
            if i==0 and accent:
                glass(c,q,EDGE if sign==1 else LILAC,a*accent,3,.25)
def div(s,c,b):
    enter=b.f(0,4.15,-.58)
    relocate=b.f(3,2.29,-2.52)
    one=b.f(12,3.52,.16);zero=b.f(15,5.25,.15)
    h=(1-.5*one)*(1-zero)
    appear=b.f(2,2.38,-.44)
    zoom=184+25*one
    s.cam(967-285*relocate,447,zoom,-.68+.83*enter+.44*appear,.31+.065*appear,.14+.86*relocate)
    flow(s,b.t,.94-.36*appear+.23*zero,enter)
    s.ball(O,.046,STAR,1)
    if enter<1:s.vec(O,.53*X,E,1-enter,4.13)
    normal=b.f(3,1.3,-.26)*(1-b.f(7,.81,-.65))
    big=b.f(5,1.13,-.75)*(1-b.f(12,1.13,-.97))
    for side,col in [(-1,LILAC),(1,JADE)]:
        q=side*h*X
        s.vec(q,q+side*.55*X,col,normal,4.53)
        at=q-.27*Y+.40*Z
        s.vec(at,at+.25*speed(side)*X,E,big,4.22)
    s.paint(c)
    o=s.project(O)
    shine(c,o,STAR,.86)
    if not appear:
        txt(c,"水流模型   ·   允许沿途补水或排水",(960,824),29,NOTE,b.on(0,2))
        spotlight(c,o,118,STAR,b.sweep(1,2.77))
        return
    size=h*appear
    if h>.003:cube(s,c,O,size,appear,SKY,relocate)
    if b.pulse(4):
        for k,(n,u,tt) in enumerate([(Y,Z,X),(-Y,Z,X),(Z,X,Y),(-Z,X,Y)]):
            a0=span(b.t-b.m[4],k*.57,k*.57+1.25,.36)
            glass(c,panel(s,n,1,u,tt),STAR,a0,2,.19)
    if h>0:
        for j,(side,col) in enumerate([(-1,LILAC),(1,EDGE)]):
            q=side*h*X
            mid=s.project(q)
            for y in [-.74,0,.74]:
                for z in [-.74,.0,.74]:
                    if h<max(abs(y),abs(z)):continue
                    pos=s.project(q+y*Y+z*Z)
                    phase=sin(b.t*3.35+2*j+4*y+5*z)**2
                    shine(c,pos,col,relocate*(.3+.53*phase),4.4)
            if normal:
                end=s.project(q+side*.55*X)
                eq(c,r'\hat n',end+[0,-38],36,normal,color=col)
                txt(c,'流入 −' if j==0 else '流出 ＋',mid+[0,268 if not j else 277],31,col,normal)
            if b.pulse(3):trace(c,mid,s.project(q+.55*X),col,(b.t-b.m[3]-j*1.48)/1.51)
    center=b.f(3,1.28,-.2)*(1-b.f(7,.59,-.59))
    if center:
        txt(c,'沿外法线量速度',(1455,229),32,NOTE,center)
        eq(c,r"\vec v\cdot\hat n<0",(1455,344),50,center,color=LILAC)
        eq(c,r"\vec v\cdot\hat n>0",(1455,450),50,center,b.f(3,1.13,1.05),color=EDGE)
        eq(c,r"\vec v\cdot\hat n=0",(1455,556),48,center,b.f(4,1.12,-.04),color=STAR)
        p=s.project(X-.27*Y+.4*Z)
        if big:
            u=b.f(5,1.35,-.32)
            orig=X-.22*Y+.42*Z
            glass(c,panel(s,orig,.19,Y,Z),JADE,center*u,3,.61)
            trace(c,p,pt(1070,832),EDGE,b.sweep(5))
        eq(c,r'd\Phi=(\vec v\cdot\hat n)\,dS',(960,842),59,center*(1-b.f(6,.45,-.42)),b.f(5,2.02,.92),{'v':p,'n':s.project(1.55*X),'S':p})
        eq(c,r'\Phi=\oiint_{\partial V}\vec v\cdot\hat n\,dS',(960,842),56,center,b.f(6,1.94,.1),{'v':p,'n':s.project(1.55*X),'S':o})
    calc=b.f(7,.95,-.39)
    if not calc:return
    stages=b.f(12,.77,-.72)
    rule=b.f(14,1.24,-.27)
    finish=b.f(17,1.22,-1.21)
    txt(c,"本例给定的流速",(1424,132),26,NOTE,calc*(1-finish))
    eq(c,r"v_x(x)=2+x-\frac{x^3}{2}",(1424,207),45,calc*(1-finish))
    if stages<1:
        show=calc*(1-stages)
        eq(c,r'S=2\times2=4',(1437,318),44,show)
        start=s.project(-X-Y+Z);stop=s.project(X-Y+Z)
        line(c,start,stop,LILAC,show,4.5)
        eq(c,"2",mix(start,stop,.45)+[0,42],41,show,color=LILAC)
        for ii,sign in enumerate([1,-1]):
            col=[EDGE,LILAC][ii];a=b.f(7+ii,1.25,b.offset(7,1)-.42 if not ii else .25)
            txt(c,['右面','左面'][ii],(1182,438+125*ii),29,col,a*show)
            at=s.project(sign*X+.08*Y)
            txt(c,'x = 1' if sign==1 else 'x = −1',at+[0,-94],29,col,show)
            pair=[r'+\frac{5}{2}\times4=10',r'-\frac{3}{2}\times4=-6'][ii]
            eq(c,pair,(1471,438+125*ii),50,show,a,{'4':s.project(sign*X),'2':s.project(sign*X-.27*Y+.40*Z)},col)
            trace(c,s.project(sign*X),pt(1300,438+125*ii),col,(b.t-b.m[7+ii]-.57)/3.21)
        vol=b.f(10,1.89,-.34);result=b.f(11,1.64,-.42)
        eq(c,r'V=2^3=8',(1433,701),48,show,vol,{'2':start})
        eq(c,r'\Phi=10-6=4',(960,840),57,show*(1-fade(result,0,.42)),b.f(9,2.52,-.25),{'1':pt(1620,438),'6':pt(1620,563)})
        eq(c,r'\frac{\Phi}{V}=\frac{4}{8}=\frac{1}{2}',(960,837),61,show,fade(result,.42,1),{'4':o,'8':pt(1514,701)})
    else:
        a=(1-fade(rule,0,.45))
        for i,col in enumerate((NOTE,STAR)):
            y=414+i*127
            if i==1:
                if h<.001:break
                alpha=fade(one,.79,1)*(1-rule)
            else:alpha=a
            for j,word in enumerate(["边长","净流出","体积","比值"]):
                x=1174+181*j
                if i==0:txt(c,word,(x,314),28,NOTE,a)
                val=[['2','4','8',r'\frac{1}{2}'],['1',r'\frac{7}{8}','1',r'\frac{7}{8}']][i][j]
                eq(c,val,(x,y),45,alpha,color=col)
        txt(c,"半边长",(442,698),27,LILAC,1-finish)
        eq(c,'h',(546,698),36,1-finish,color=LILAC)
        line(c,o+[0,217],o+[zoom*h,217],LILAC,1-finish,6)
        eq(c,r"V=(2h)^3\quad\Phi=[v_x(h)-v_x(-h)]\,(2h)^2",(964,841),49,a,b.f(12,2.17,.48),{'h':s.project(h*X)})
        if rule:
            alpha=fade(rule,.5,1)*(1-finish)
            close=b.offset(14,2);put=b.offset(14,3)
            shrink=b.f(14,1.22,close+1.01)
            for ident,sign in enumerate((1,-1)):
                pulse=span(b.t-b.m[14]-b.offset(14,1),.74*ident,.74*ident+1.81,.55)
                if pulse:glass(c,square(s,sign*h,h),[EDGE,LILAC][ident],pulse,3,.34)
            for j,slab in enumerate((r"\frac{\Phi}{V}=\frac{[v_x(h)-v_x(-h)]\,S}{2h\,S}",r"\frac{\Phi}{V}=\frac{v_x(h)-v_x(-h)}{2h}")):
                eq(c,slab,(1446,385),44,alpha*((1-fade(shrink,.02,.47)) if j==0 else fade(shrink,.53,1)))
            for dd in [pt(1584,367),pt(1501,402)]:
                sl=b.f(14,.92,close+.06)
                if sl:line(c,dd+[-14,15],mix(dd+[-14,15],dd+[14,-15],sl),Q,alpha*(1-fade(shrink,.01,.48)),3)
            expand=b.f(14,1.57,put-.42)
            simplify=b.f(14,1.37,put+1.71)
            eq(c,r"=\frac{2h-h^3}{2h}",(1320,545),47,alpha,expand,{'h':s.project(h*X)})
            eq(c,r"=1-\frac{h^2}{2}",(1585,545),47,alpha,simplify,{'h':pt(1368,520)})
            trace(c,pt(1426,237),pt(1509,357),E,(b.t-b.m[14]-put+.75)/1.4)
            trace(c,pt(1267,552),pt(1389,552),STAR,(b.t-b.m[14]-put-1.42)/1.59)
            if zero:
                for i,(power,name,col) in enumerate(((3,'V',SKY),(3,r'\Phi',EDGE))):
                    v0=(1-zero)**power*(1 if i==0 else 1-h*h/2)
                    eq(c,name,(1263,675+75*i),39,alpha,color=col)
                    line(c,(1326,675+75*i),(1326+302*v0,675+75*i),col,alpha,8)
            eq(c,r"\frac{\Phi}{V}\to1",(803,837),56,alpha,b.f(16,1.33,-.7),{'V':o})
    if finish:
        repeat=b.f(18,1.43,-.15)
        if repeat:
            cube(s,c,O,.84*repeat,.83*repeat)
            pairs=[(X,Y,Z),(Z,X,Y),(Y,Z,X)]
            for j,(n,u,vv) in enumerate(pairs):
                k=b.f(19,1.07,.39+j*1.38) if j else repeat
                col=[EDGE,SKY,LILAC][j]
                if not k:continue
                for side in (-1,1):
                    center=n*side*.84*repeat
                    glass(c,panel(s,center,.84*repeat,u,vv),col,k*(.62 if side<0 else 1),2.98,.115)
                    root=s.project(center)
                    end=s.project(center+n*side*.36)
                    arrow(c,root,end,col,k,3.42,14)
                    trace(c,root,end,col,(b.t-b.m[19]-.42-j*1.38-.25*side)/1.62)
                txt(c,['左右','前后','上下'][j],(1280+167*j,605),31,col,k)
            txt(c,'一般情形  ·  六面通量带符号相加',(1444,698),29,NOTE,b.f(19,1.15,3.68))
        for i in [1,.5,.24,.1]:
            a0=span(b.t,b.m[17]-1+(1-i)*2,b.m[17]+3.8+(1-i)*2,.94)
            cube(s,c,O,i,.43*a0)
        txt(c,'中心点的散度',(1444,327),36,NOTE,finish)
        eq(c,r"(\nabla\cdot\vec v)_O=1",(1444,458),58,finish,b.f(17,1.36,1.4),{'v':o})
        eq(c,r"\nabla\cdot\vec v=\lim_{V\to0}\frac{\oiint_{\partial V}\vec v\cdot\hat n\,dS}{V}",(963,833),58,finish,b.f(17,2.28,-.75),{'V':o,'n':o,'S':o,'v':o})


def gauss(s,c,b):
    close=b.f(0,3.46,-.04);seam=.5+.47*(1-close)
    steer=b.f(1,2.2,-.61)
    split=b.f(6,2.49,-.11)
    border=b.f(8,2.67,-.21)
    fine=b.f(9,3.68,-.31)
    last=b.f(11,2.38,-.79)
    s.cam(960-287*steer+249*last,443,221+54*close-29*last,
          .57-.16*close+.19*split,.28+.16*split,.53+.47*steer)
    flow(s,b.t,.66-.26*split+.22*border)
    show=(1-b.f(5,2.18,.44))
    for j,col in enumerate([EDGE,LILAC]):
        k=b.f(1+j,1.5,-.09)
        a=(.21+.79*k)*show
        if k:s.vec(O,(-1)**j*.61*X,col,a,4.7)
    if split:
        for sign in [-1,1]:
            for y in [-.33,0,.33]:
                for z in [-.33,0,.33]:
                    p=sign*X+y*Y+z*Z
                    s.vec(p,p+.13*speed(sign)*X,E,.93*border,3.05)
    s.paint(c)
    if split<1:
        for j,col in enumerate((EDGE,LILAC)):
            u=X*seam*(-1)**(j+1)
            k=b.f(1+j,1.5,-.09)
            panel_op=(.36+.64*k)*show*(1-split)
            cube(s,c,u,.5,1-split,col,shared=1-show)
            surface_x=u[0]+(.5 if not j else -.5)
            glass(c,square(s,surface_x,.5),col,panel_op,3,.19)
            eq(c,'A' if j==0 else 'B',s.project(u)+[0,-227],42,(1-split),color=col)
            tip=s.project((.61 if not j else -.61)*X)
            eq(c,r"\hat n_A" if not j else r"\hat n_B",tip+[0,-44],39,k*show,color=col)
            trace(c,s.project(-.45*X),s.project(.49*X),col,b.sweep(j+1))
        center=s.project(O)
        if show:
            trace(c,center,s.project(.61*X),EDGE,(b.t-b.m[3])/1.48)
            trace(c,center,s.project(-.61*X),LILAC,(b.t-b.m[3]-1.41)/1.65)
            eq(c,r'\hat n_A=-\hat n_B',(1448,204),49,show,b.f(3,1.51),{'A':s.project(X*.61),'B':s.project(-X*.61)})
        collide=b.f(5,1.78,-.48)
        for j,(color,label) in enumerate([(EDGE,r"\Phi_A^{*}=+2"),(LILAC,r"\Phi_B^{*}=-2")]):
            p0=pt(1448,370+155*j)
            q=mix(p0,pt(1448,454),collide)
            a=1-fade(collide,.26,.86)
            eq(c,label,q,49,a,b.f(4,1.35,-.21+1.07*j),{'Φ':center},color)
            if collide:trace(c,p0,pt(1448,454),color,collide)
        txt(c,'公共面  ·  面积为 1',(1448,688),30,STAR,b.on(4,5))
        txt(c,'外表面的总通量',(1415,693),29,SKY,b.f(5,.87,.98)*(1-split))
        eq(c,r'(+2)+(-2)=0',(1437,449),53,(1-split),fade(collide,.76,1))
        eq(c,r"\Phi_A+\Phi_B=\Phi_{\partial V}",(962,840),56,1-split,b.f(5,1.74,.89),{'A':s.project(-.5*X),'B':s.project(.5*X),'Φ':center})
    if not split:return
    # 填一对相邻小格，再填满体积，内面依次淡出，只保留外边界。
    inside=split*(1-border)
    dims=[X,.5*Y,.5*Z]
    for j,d in enumerate(dims):
        u,w=dims[(j+1)%3],dims[(j+2)%3]
        for sign in (-1,1):
            f=d*sign
            rim=panel(s,f,1,u,w)
            glass(c,rim,SKY,split*(.46+.54*border),2.6,.13)
            for k in range(1,8):
                alpha=(.49 if k%4==0 else .24 if k%2==0 else .17*fine)*split
                if not alpha:continue
                lam=k/4-1
                for axis,other in [(u,w),(w,u)]:
                    line(c,s.project(f+lam*axis-other),s.project(f+lam*axis+other),EDGE,alpha,1.42)
            if j==1 and sign==1:
                phase=(b.t-b.m[10])/3.47
                for k0 in range(4):
                    trace(c,rim[k0],rim[(k0+1)%4],STAR,4*phase-k0)
    if inside:
        j0=0
        for k1 in range(4):
            for k2 in range(2):
                for k3 in range(2):
                    cell=(k1-1.5)*.5*X+(k2-.5)*.5*Y+(k3-.5)*.5*Z
                    hot=span(b.t-b.m[7],.15*j0,.15*j0+1.02,.44)
                    if j0==6:hot=max(hot,b.pulse(6))
                    cube(s,c,cell,.25,inside*(.32+.56*hot),STAR if hot else EDGE,hot)
                    if hot:
                        shine(c,s.project(cell),STAR,hot,6)
                        trace(c,s.project(cell),pt(1316,398),JADE,(b.t-b.m[7]-.15*j0)/.89)
                    j0+=1
    if last<1:
        glow=split*(1-last)
        txt(c,'一小格的净流出',(1452,252),30,NOTE,glow)
        eq(c,r"(\nabla\cdot\vec v)_i\,\Delta V_i",(1452,391),53,glow,b.f(6,1.96,b.offset(6,1)-.78),{'v':s.project(O),'V':s.project(-.25*X)})
        eq(c,r"\approx\Delta\Phi_i",(1452,509),51,glow,b.f(6,1.13,b.offset(6,1)+1.54))
        txt(c,"内部两两抵消",(1452,642),31,EDGE,b.f(8)*glow)
        eq(c,r'\sum_i(\nabla\cdot\vec v)_i\,\Delta V_i\ \approx\ \Phi_{\partial V}',(960,834),57,1-fade(fine,.04,.45),b.f(7,2.48,-.24),{'V':s.project(O),'∑':pt(1354,438)})
    intro=b.f(9,1.71,1.59)
    right=b.f(10,2.13,-.25)
    if intro:
        eq(c,r'\iiint_V\nabla\cdot\vec v\,dV',(653,836),59,1,intro,{'V':s.project(O),'∫':s.project(-.5*X)})
        eq(c,'=',(960,836),59,right)
        eq(c,r'\oiint_{\partial V}\vec v\cdot\hat n\,dS',(1268,836),59,1,right,{'S':s.project(X),'n':s.project(.5*Y)})
        txt(c,'场连续可微，外法线取正',(1512,292),28,NOTE,last)
        trace(c,s.project(O),pt(676,809),EDGE,(b.t-b.m[11])/2.4)
        trace(c,s.project(X),pt(1281,809),SKY,(b.t-b.m[11]-2.55)/2.68)


def radial(t,u=X,w=Y):return u*cos(t)+w*sin(t)
def whirl(s,t,level=.8):
    # 三维柱状流，涡轴沿 +z。水平截面上的切速为 ρ(1−ρ²/2)。
    for index,(rho,count,alt) in enumerate(((.41,6,0),(.73,9,0),(1.02,12,0),(1.29,14,0),(.89,9,-.37))):
        omega=1-rho*rho/2
        for j in range(count):
            theta=TAU*j/count+t*omega+.52*index
            o=rho*radial(theta)+alt*Z
            v0=rho*omega*radial(theta+pi/2)
            a=level*(.38 if alt else .95)
            if s.zoom>=276:a*=span(s.project(o)[1],137,784,65)
            if a>.02:s.vec(o-.145*v0,o+.183*v0,E,a,2.44 if alt else 3.34)
def wheel(s,t,level):
    for j in range(6):
        h=radial(t+pi*j/3)
        s.rod(.019*h,.245*h,.022,STAR if not j else SKY,level)
        s.rod(.192*h-.063*Z,.192*h+.063*Z,.043,Q if not j else JADE,level)
    s.ball(O,.068,STAR,level)
    s.rod(-.13*Z,.13*Z,.019,STAR,level)
def curl(s,c,b):
    move=max(0,b.t-b.m[1]+.35)
    shift=b.f(1,3.22,-.53)
    circle=b.f(1,2.72,1.78)
    planar=b.f(3,2.44,-.76)
    shrink=b.f(10,3.58,-.16)
    zero=b.f(12,3.56,-.19)
    rot1=b.f(15,1.66,-.43);rot2=b.f(15,1.83,1.21)
    end=b.f(16,1.62,1.13);flat=b.f(16,2.25,3.29)
    radius=(1-shrink/2)*(1-.964*zero)+.52*rot1
    angA=(1-end)*pi/2*rot1;angB=(1-end)*pi/2*rot2
    U=cos(angA)*radial(angB)-sin(angA)*Z;V=radial(angB+pi/2)
    N=np.cross(U,V)
    s.cam(952-319*shift+128*flat,440+25*shift,234+13*planar,
          -.21+.21*planar+.49*rot1-.49*flat,-.89+.8*planar-.53*zero-.03*flat,.21+.79*planar-.31*rot1)
    whirl(s,b.t,.94-.41*shift+.18*zero)
    wheel(s,move,(1-.85*shrink)*(1-zero))
    normA=b.f(2,1.5,-.38)*(1-planar)+zero
    pos=N*1.28
    s.vec(O,pos,SKY,normA,4.43)
    def point(theta):return radius*radial(theta,U,V)
    def loop(theta):return s.project(point(theta))
    along=TAU*(b.f(2,3.26,1.53)+b.f(5,3.94,-.26)+b.f(7,2.83,-.22))
    az=.42+along
    tip=point(az)
    step=radial(az+pi/2,U,V)
    vel=radius*(1-radius**2/2)
    show=b.f(3,1.52,-.25)*(1-zero)
    s.vec(tip,tip+1.08*vel*step,E,show,4.5)
    if circle:s.ball(tip,.038,STAR,circle)
    s.paint(c)
    center=s.project(O)
    if normA:
        eq(c,r'\hat n',s.project(pos)+[12,-37],43,normA,color=SKY)
    if not circle:
        spotlight(c,center,92,STAR,b.sweep(0,2.57))
        return
    ring=[loop(.42+u) for u in np.linspace(0,TAU*circle,130)]
    if circle==1:face(c,ring,JADE,.116)
    path(c,ring,EDGE,.94,3.1)
    if radius>.13:
        for a0 in [.46,2.61,4.57]:
            arrow(c,loop(a0-.136),loop(a0),EDGE,circle,2.9,14)
    shine(c,loop(az),STAR,circle,7)
    f0=1-b.f(6,.63,-.6)
    if f0:
        txt(c,'右手定向',(1412,282),36,STAR,b.on(2,3))
        txt(c,'拇指指向法线',(1412,387),31,SKY,b.on(2,3))
        txt(c,'四指沿正向绕行',(1412,477),31,JADE,b.on(2,3)*b.f(2,1.61,1.31))
        act=b.f(4,1.36,-.32)
        start=loop(.42)
        eq(c,r'\vec v',s.project(tip+1.08*vel*step)+[36,-25],41,f0*show,color=E)
        if act:
            path(c,[loop(t) for t in np.linspace(.42,.42+.25*act,17)],STAR,f0,7)
            guide(c,start,pt(1186,467),JADE,act*.71*f0)
        txt(c,'沿路的分量',(1331,225),30,E,show*f0)
        arrow(c,(1161,316),(1161+328*show,316),E,show*f0,4.8,16)
        arrow(c,(1161,421),(1161+162*act,421),EDGE,act*f0,5.8,16)
        eq(c,r'dl',(1387,421),39,act*f0,color=EDGE)
        eq(c,r'd\Gamma=v_t\,dl',(1421,590),53,f0,b.f(4,1.32,.61),{'l':start,'v':loop(.42)})
        sweep=b.f(5,3.94,-.26)
        if sweep:
            track=pt(1152,704)
            for i in range(24):
                k0=fade(sweep*24-i,-.01,1)
                if not k0:break
                blk=mix(loop(.42+i*TAU/24),track+pt(23*i,0),k0)
                block(c,blk[0],blk[1],21,38,PHI if i%2 else JADE,f0*.89)
            eq(c,r'\Gamma=\oint_C\vec v\cdot d\vec l',(960,843),58,f0,b.f(5,2.09,1.54),{'Γ':track,'l':start,'v':loop(az)})
    # 三个动作依次量切速、走周长、将同样的切向速度提出积分。
    read=b.f(6,1.22,-.37)*(1-b.f(10,.65,-.52))
    if read:
        txt(c,'本例给定的切向速度',(1447,133),26,NOTE,read)
        eq(c,r'v_t(\rho)=\rho(1-\frac{\rho^2}{2})',(1447,214),51,read)
        eq(c,r'v_t(1)=\frac{1}{2}',(1447,354),52,read,b.f(6,1.74,.71),{'v':loop(az)})
        k=b.f(7,.97,-.21)
        line(c,center,loop(pi),LILAC,read*k,3.7)
        eq(c,r'\rho=1',mix(center,loop(pi),.54)+[0,-42],38,read*k,color=LILAC)
        eq(c,r'C=2\pi\rho=2\pi',(1447,490),48,read,b.f(7,1.82,.38),{'ρ':loop(pi)})
        eq(c,r'\Gamma=\frac{1}{2}\times 2\pi=\pi',(1447,646),51,read,b.f(8,1.84,-.51),{'Γ':loop(.42),'π':pt(1597,490)})
        area=b.f(9,1.36,-.57)
        face(c,ring,SKY,area*read*.18)
        eq(c,r'\frac{\Gamma}{S}=\frac{\pi}{\pi\cdot 1^2}=1',(962,847),58,read,b.f(9,2.16,-.39),{'Γ':pt(1515,646),'S':center})
    ratio=b.f(10,.88,.21)*(1-b.f(13,.77,-.54))
    if ratio:
        line(c,center,loop(pi),LILAC,ratio,3.6)
        for rad in [1,.5]:
            if radius<=rad:path(c,[s.project(rad*radial(theta)) for theta in np.linspace(0,TAU,91)],JADE,ratio*.4,1.79)
        eq(c,r'\Gamma=2\pi\rho\cdot\rho(1-\frac{\rho^2}{2})',(1430,220),46,ratio)
        eq(c,r'\frac{\Gamma}{\pi\rho^2}=2-\rho^2',(1430,371),57,ratio,b.f(10,1.94,.44),{'ρ':loop(pi)})
        for j,(rho,answer) in enumerate([("1","1"),(r"\frac{1}{2}",r"\frac{7}{4}"),(r"\to0",r"\to 2")]):
            f=ratio*[1,b.f(11,.94,-.41),b.f(12,1.1,1.57)][j]
            eq(c,r'\rho'+('=' if j<2 else '')+rho,(1239,513+102*j),42,f,color=LILAC)
            eq(c,r'\frac{\Gamma}{S}'+('=' if j<2 else '')+answer,(1580,513+102*j),45,f,color=STAR)
        line(c,(397,841),(871,841),NOTE,ratio*.42,2.5)
        line(c,(397,841),(397+237*(2-radius**2),841),EDGE,ratio,6)
        shine(c,(397+237*(2-radius**2),841),EDGE,ratio,7)
        for j in (0,1,2):eq(c,str(j),(397+j*237,889),34,ratio,color=NOTE)


    if b.f(13):
        act=b.f(13,1.27,-.21)
        eq(c,r'(\nabla\times\vec v)\cdot\hat n=\lim_{S\to0}\frac{\oint_C\vec v\cdot d\vec l}{S}',(960,836),57,1,b.f(13,2.02,-.53),{'n':s.project(pos),'v':center,'S':center})
        before=act*(1-fade(rot1,0,.63))
        eq(c,r'\hat n=\hat z',(1427,244),51,before,color=SKY)
        eq(c,r"(\nabla\times\vec v)_z=2",(1427,397),52,before)
        eq(c,r"\omega=\lim_{\rho\to0}\frac{v_t}{\rho}=1",(1427,538),50,before,b.f(14,1.61,-.41),{'ω':center})
        eq(c,r"2\,\omega=2\times1=2",(1427,694),45,before,b.f(14,1.58,1.26),{'ω':center})
        if b.f(14) and before:
            # 同一只微型桨轮的中心细节。每秒转一弧度，外圈的粒子转速按半径降低。
            for j in range(6):
                q=s.project(.21*radial(move+pi*j/3))
                line(c,center,q,Q if not j else EDGE,.85*before,5)
        after=fade(rot1,.65,1)
        if after:
            for j,(label,value,trigger) in enumerate([('z','2',1),('x','0',rot1),('y','0',rot2)]):
                eq(c,rf"(\nabla\times\vec v)_{label}={value}",(1437,208+121*j),46,after*trigger,color=[SKY,LILAC,JADE][j])
                if j==1:trace(c,s.project(pos),pt(1279,329),LILAC,(b.t-b.m[15]-.83)/1.37)
                if j==2:trace(c,s.project(pos),pt(1279,450),JADE,(b.t-b.m[15]-2.73)/1.12)
            eq(c,r"\nabla\times\vec v=2\,\hat z",(1428,629),55,1,b.f(16,2.21,.58),{'2':pt(1583,208),'v':center})


def stokes(s,c,b):
    # v·dy 在公共边 x=1/4 非零；取 x=0 会把两次行进都误画成零贡献。
    t=b.t
    shape=b.f(0,2.43,-.48);part=b.f(0,1.47,2.04)
    flat=b.f(2,2.16,-.9)*(1-b.f(6,2.4,-.37))
    shift=b.f(1,2.02,-.61)
    cancel=b.f(5,2.36,-.23)
    fill=b.f(6,2.43,-.44)
    fine=b.f(8,2.61,-.11)
    bow=b.f(9,4.07,-.22)
    circle=b.f(10,4.83,-.52)
    normal=b.f(1,1.8,-.3)
    collapse=b.f(11,2.36,-.18)
    center=.25
    s.cam(761+175*shape-327*shift+274*collapse,465+29*shift,247+79*shape,
          .19*shape-.42*bow-.19*flat,-.65+.55*flat-.17*bow,.69+.31*shape-.45*bow)
    whirl(s,t+82.37,.68-.34*shape-.13*fill)
    def zsurf(x,y):return .335*bow*(1-x*x)*(1-(y/.61)**2)
    def world(x,y):return pt3(x,y,zsurf(x,y))
    def point(x,y):return s.project(world(x,y))
    def nv(x,y):return norm(pt3(.67*bow*x*(1-(y/.61)**2),.67*bow*y*(1-x*x)/.61**2,1))
    def rim(x1,x2,y1=-.61,y2=.61):
        return [point(x1,y1),point(x2,y1),point(x2,y2),point(x1,y2)]
    for xx in (-.41,.62):
        u0=world(xx,.05)
        s.vec(u0,u0+.65*nv(xx,.05),SKY,normal*(1-.79*flat),3.63)
    if fill:
        for x1 in [-.75,-.25,.25,.75]:
            for y1 in [-.305,.305]:
                u0=world(x1,y1)
                s.vec(u0,u0+.39*nv(x1,y1),SKY,.68*bow*(1-circle),2.38)
    vel_at=pt3(0,center*(1-center**2/2),0)
    meas=b.f(4,1.19,-.44)*(1-cancel)
    if meas:s.vec(center*X,center*X+vel_at*2,E,meas,5.8)
    s.vec(O,1.28*Z,SKY,1-shape,3.71)
    s.paint(c)
    # 由上一段的同一小回路变形为一块矩形区域，最后再画公共边。
    if shape<1:
        points=[]
        for polar in np.linspace(0,TAU,97):
            u,vv=cos(polar),sin(polar)
            radius=mix(.538,1/max(abs(u),abs(vv)/.61),shape)
            points.append(point(radius*u,radius*vv))
        glass(c,points,EDGE,1,3,.14)
        shine(c,points[round((len(points)-1)*shape)],STAR,1,6)
        return
    left,right=rim(-1,center),rim(center,1)
    outer=rim(-1,1)
    inside=(1-cancel)*(1-fill)
    if normal:
        for j,x0 in enumerate((-.41,.62)):
            eq(c,r"\hat n",s.project(world(x0,.05)+.65*nv(x0,.05))+[0,-39],37,normal*(1-flat)*(1-fill),color=SKY)
    def travel(vertices,progress,col,a=1):
        f=max(0,min(1,progress))*len(vertices)
        for j in range(len(vertices)):
            if f<=j:break
            p1=vertices[j];p2=vertices[(j+1)%len(vertices)]
            tip=mix(p1,p2,min(f-j,1))
            line(c,p1,tip,col,a,4.5)
            if j<=f<=j+1:shine(c,tip,STAR,a,7.8)
            if f>j+.57:arrow(c,mix(p1,p2,.41),mix(p1,p2,.58),col,a,4,14)
    if fill<1:
        glass(c,outer,EDGE,1-fill,2.7,.12)
        if part:
            for area0,col in [(left,JADE),(right,LILAC)]:
                face(c,area0,col,part*inside*.21)
            line(c,left[1],mix(left[1],left[2],part),STAR,inside,3.1)
        travel(left,b.f(2,2.51,-.06),EDGE,inside)
        # 右边界同为逆时针，从右上角开始，第二步就沿公共边向下。
        travel(right[2:]+right[:2],b.f(3,2.58,-.02),LILAC,inside)
        shift2=b.f(4,1.15,-.63)
        for j,col in enumerate([EDGE,LILAC]):
            a=b.f(2+j,.69,.64)*inside
            off=(-1+2*j)*(.035+.09*shift2)*(1-cancel)
            d=.42*(-1)**j
            l0=point(center+off,-d);l1=point(center+off,d)
            arrow(c,l0,l1,col,a,5.6,17)
            if shift2 and cancel<1:guide(c,l0,point(center,-d),col,a*.7)
        if shift:
            txt(c,"同侧法线 · 各绕一圈",(1432,223),33,SKY,shift*(1-fade(fill,.0,.44)))
            for j,col in enumerate([EDGE,LILAC]):
                y=379+141*j
                val=[r'+\int_e\vec v\cdot d\vec l',r'-\int_e\vec v\cdot d\vec l'][j]
                p=mix(pt(1459,y),pt(1459,451),cancel)
                eq(c,val,p,49,1-fade(cancel,.19,.69),b.f(2+j,1.5,.58),{'v':point(center,0),'l':point(center,.49*(-1)**j)},col)
                txt(c,'向上' if not j else '向下',(1180,y),30,col,b.f(2+j)*inside)
            eq(c,r'\vec v',(point(center,.45)+[84,50]),41,meas,color=E)
            txt(c,'速度相同，路径相反',(1434,684),30,STAR,meas)
            eq(c,r'\Gamma_e+\Gamma_{-e}=0',(1424,449),55,(1-fill),fade(cancel,.64,1))
    if fill:
        # 共享同一组曲面顶点，扭曲内部而保持外边界不动。
        for gridlevel,ny,a in [(0,2,fill*(1-.76*fine)),(1,4,fine*(1-.67*circle))]:
            if not a:continue
            nx=2*ny
            for j in range(nx):
                for k in range(ny):
                    x0=-1+2*j/nx;y0=-.61+1.22*k/ny
                    ring=rim(x0,x0+2/nx,y0,y0+1.22/ny)
                    select=span(t-b.m[7],(j*ny+k)*.49,(j*ny+k)*.49+1.51,.56) if not gridlevel else 0
                    col=STAR if select else JADE
                    glass(c,ring,col,a*(.69+.3*select),1.7 if gridlevel else 2,.16+.4*select)
                    if select:
                        travel(ring,(t-b.m[7]-(j*ny+k)*.49)/1.18,col,select)
                        trace(c,np.mean(ring,axis=0),pt(1283,410),EDGE,(t-b.m[7]-(j*ny+k)*.49)/1.25)
        if not fine:
            for j in range(3):
                phase=span(t-b.m[6],j*.61,j*.61+1.85,.51)
                x0=-.5+.5*j
                for side,color in [(-1,EDGE),(1,LILAC)]:
                    from0=point(x0+.043*side,.35*side)
                    to=point(x0+.043*side,-.35*side)
                    arrow(c,from0,to,color,phase,4,12)
        if bow:
            a0=bow*(1-circle)
            xfix=.25
            for k in range(8):
                for side,color in [(-1,STAR),(1,LILAC)]:
                    x0=xfix+.015*side
                    a1=point(x0,-.61+.1525*k);a2=point(x0,-.61+.1525*(k+1))
                    line(c,a1,a2,color,a0,3)
                    if k in [1,5]:
                        if side>0:a1,a2=a2,a1
                        arrow(c,a1,a2,color,a0,3.2,13)
        path(c,outer,EDGE,fill*.89,3.2,True)
        travel(outer,circle,E)
        if circle:
            eq(c,"C",point(-.82,-.61)+[-34,45],39,circle,color=E)
            eq(c,"S",point(-.24,-.24)+[5,5],44,circle,color=EDGE)
        if collapse<1:
            glow=fade(fill,.54,1)*(1-fade(collapse,0,.44))
            txt(c,'每个小格',(1448,209),32,NOTE,glow)
            eq(c,r"(\nabla\times\vec v)\cdot\hat n",(1436,335),53,glow,b.f(7,1.22,-.36),{'v':point(-.45,.25)})
            eq(c,r"\times\ \Delta S_i",(1442,457),48,glow,b.f(7,1.13,.86),{'S':point(-.45,.25)})
            eq(c,r"\approx\Delta\Gamma_i",(1442,576),50,glow,b.f(7,1.1,2.06),{'Γ':point(-.45,.25)})
            txt(c,'内部成对抵消',(1440,689),30,STAR,glow*b.f(8))
        eq(c,r'\iint_S(\nabla\times\vec v)\cdot\hat n\,dS',(661,844),56,1,b.f(8,2.34,-.41),{'S':point(-.45,.25),'v':point(.25,.25)})
        eq(c,'=',(1004,844),55,fade(circle,.32,.59))
        eq(c,r'\oint_C\vec v\cdot d\vec l',(1286,844),58,1,b.f(10,2.37,1.41),{'C':outer[0],'l':outer[2]})
        txt(c,'连续可微 · 曲面定向一致',(1496,220),29,NOTE,fade(collapse,.57,1))
        txt(c,'法线和绕向遵守右手定则',(1509,332),30,STAR,fade(collapse,.57,1))
        if collapse:
            for j in range(4):trace(c,outer[j],outer[(j+1)%4],STAR,4*b.sweep(11)-j)


def end(s,c,b):
    if b.t<b.m[10]-.5:return practice(s,c,b)
    p=b.f(11,1.12,-.56)
    q=b.f(12,1.13,-.6)
    a=b.f(13,1.31,-.72)
    h=b.f(14,1.14,-.56)
    out=b.f(15,1.4,-.72)
    scal=1-p;box=p-q+a-h; loop=q-a+h-out
    s.cam(692+230*out,438,213,.52-.38*loop,.33-.95*loop,.51,openq=.8)
    if scal:
        for k in [.51,.99,1.32]:s.shell(O,ONES*k,STEEL,scal)
        theta=pi*b.f(10,3.15,.51)
        s.ball(X,.067,STAR,scal)
        s.vec(X,X+.77*radial(theta),EDGE,scal,3.65)
        s.vec(X,.3*X,GRAD,scal,4.58)
    if box:flow(s,b.t,box)
    if loop:
        whirl(s,b.t,loop*.69)
        wheel(s,b.t,loop*(1-h))
    if out:
        for j in range(38):
            y=1-2*(j+.5)/38
            angle=2.39996*j
            u=pt3(sqrt(1-y*y)*cos(angle),y,sqrt(1-y*y)*sin(angle))
            alpha=out*(.32 if u[2]<0 else .93)
            s.ray(.16*u,1.66*u,alpha)
            k=.23+1.29*((b.t*.38+j*.41)%1)
            s.vec(k*u,(k+.15)*u,E,alpha,2.38)
        s.aura(size=1.54,a=.47*out,n=20)
        s.ball(O,.21*out,Q,1)
    s.paint(c)
    center=s.project(O)
    if scal:
        pt0=s.project(X)
        tip=s.project(X+.77*radial(theta))
        foot=s.project(X+.77*cos(theta)*X)
        guide(c,tip,foot,EDGE,scal)
        line(c,pt0,foot,JADE,scal,5)
        eq(c,r"\frac{dU}{dl}=\nabla U\cdot\hat l",(1412,455),56,fade(scal,.55,.95),b.f(10,1.02,-.31),{'U':pt0,'l':tip})
    if box:
        size=.91-.63*b.f(11,2.99,-.05)*(1-a)
        cube(s,c,O,size,box,SKY,.53*(1-a))
        if a:
            dissolve=b.f(13,2.33,-.03)
            for j in [-1,0,1]:
                glass(c,square(s,j*.43,.91),EDGE,box*(1-dissolve),2,.19)
                for u in [-1,1]:arrow(c,s.project(j*.43*X),s.project((j*.43+.26*u)*X),LILAC if u<0 else JADE,box*(1-dissolve),3,12)
            eq(c,r"\iiint_V\nabla\cdot\vec v\,dV",(1425,361),54,fade(box,.55,.95))
            eq(c,r"=\oiint_{\partial V}\vec v\cdot\hat n\,dS",(1417,509),52,fade(box,.55,.95),dissolve,{'S':s.project(Y*.91)})
        else:eq(c,r"\nabla\cdot\vec v=\lim_{V\to0}\frac{\Phi}{V}",(1423,458),55,fade(box,.55,.95),b.f(11,1.13,-.27),{'V':center})
    if loop:
        if not h:
            radius=1.02-.81*b.f(12,3.15,-.05)
            ring=[s.project(radius*radial(k)) for k in np.linspace(0,TAU,98)]
            path(c,ring,EDGE,loop,3)
            shine(c,ring[int(97*(b.t*.33%1))],STAR,loop)
            eq(c,r"(\nabla\times\vec v)\cdot\hat n=\lim_{S\to0}\frac{\Gamma}{S}",(1439,460),52,fade(loop,.55,.95),b.f(12,1.21,-.26),{'Γ':center})
        else:
            d=b.f(14,1.67,.06)
            glass(c,panel(s,O,1,X,Y),JADE,loop,3,.18)
            guide(c,s.project(Y),s.project(-Y),JADE,loop*(1-d))
            for sign in [-1,1]:
                arrow(c,s.project(.07*sign*X+.39*sign*Y),s.project(.07*sign*X-.39*sign*Y),STAR,loop*(1-d),4,13)
            rim=panel(s,O,1,X,Y)
            for j in range(4):trace(c,rim[j],rim[(j+1)%4],E,4*d-j)
            eq(c,r"\iint_S(\nabla\times\vec v)\cdot d\vec S",(1449,360),52,fade(loop,.55,.95))
            eq(c,r"=\oint_C\vec v\cdot d\vec l",(1438,509),54,fade(loop,.55,.95),d,{'C':rim[3]})
    if out:
        eq(c,"+",center,51,out,color=STAR)
        txt(c,"02    静电场",(942,871),38,MILK,out)


def coordinates(s,c,b,active):
    # 在同一个 P 点转入三把正交量尺。第一行给出三个基向量的 x 分量。
    axes=np.array([[1/3,2/3,2/3],[2*sqrt(2)/3,-sqrt(2)/6,-sqrt(2)/6],[0,sqrt(.5),-sqrt(.5)]]).T
    P=2*X;G=P-1.26*X
    col=(JADE,LILAC,SKY)
    s.cam(595-54*active,452-22*fade(active,.25,1),86+64*fade(active,.25,1),.37*active,.49*active,1,openq=1)
    s.aura(size=2.19,a=.2*active,n=13)
    s.charge(O,.354,Q)
    s.charge(P,.137,Q)
    for j in [1,2,4]:
        s.shell(O,ONES*j,STEEL,(.91 if j!=2 else 1.15)*(1-.72*active if j!=4 else 1-fade(active,0,.24)))
    s.vec(P,G,GRAD,1,4)
    along=b.f(7,1.89,-.32)
    second=b.f(9,1.23,-.33)
    third=b.f(9,1.32,1.59)
    measurements=[along,second,third]
    join=b.f(10,3.18,-.23)
    progress=np.zeros(3)
    labels=[]
    for j,(basis,col0) in enumerate(zip(axes,col)):
        proj=(G-P)@basis*basis
        end=P+1.53*basis
        s.vec(P,end,col0,active*.95,3.2)
        labels.append((end,col0))
        k=measurements[j]*active
        if k:
            s.rod(P,P+proj,.017,col0,k)
            new=P+fade(join,j*.23,.42+j*.23)*progress
            s.vec(new,new+proj,col0,k,4.35)
            s.ball(new+proj,.027,col0,k)
        progress+=proj
    direction=radial(2*pi/3)
    v=norm(mix(direction,axes[0],along))
    v=norm(mix(v,axes[1],second));v=norm(mix(v,axes[2],third))
    s.vec(P,P+1.28*v,STAR,active*(1-join),4.67)
    s.paint(c)
    pp=s.project(P);gg=s.project(G)
    eq(c,r"\nabla U",gg+[1,66],42,active,color=GRAD)
    eq(c,'P',pp+[31,-36],31,active)
    for j,(tip,co) in enumerate(labels):
        label="xyz"[j]
        axis=axes[j]; proj=(G-P)@axis*axis
        head=s.project(P+proj)
        sp=s.project(tip)
        eq(c,label,sp+norm(sp-pp)*35,40,active,color=co)
        op=measurements[j]*active
        guide(c,gg,head,co,op*(1-join)*(.91 if j==2 or not measurements[j+1] else .36))
        eq(c,r"\nabla U\cdot\hat "+label+r"=\frac{\partial U}{\partial "+label+"}",(1455,264+j*174),53,op,
           b.f(8 if j==0 else 9,1.64,.14 if j==0 else -.11+1.86*(j-1)),{'U':gg,label:sp},co)
        if j==0:
            trace(c,pp,sp,co,b.sweep(7))
            trace(c,head,pt(1240,264),co,b.sweep(8))
        else:trace(c,pp,sp,co,(b.t-b.m[9]-(j-1)*1.85)/1.63)
    eq(c,r"\nabla U=\frac{\partial U}{\partial x}\hat x+\frac{\partial U}{\partial y}\hat y+\frac{\partial U}{\partial z}\hat z",
       (960,839),56,active,b.f(10,2.92,-.08),{ch:s.project(labels[i][0]) for i,ch in enumerate("xyz")})
    if join:spotlight(c,gg,75,GRAD,(b.t-b.m[10]-2.44)/2.32)



# 纬带证明。球上点以经度 lambda、竖直坐标 y 参数化。
# P 的切线放大图与半径三角形由同一组顶点经刚体旋转、相似变换得到。
def bands(s,c,b):
    turn=b.f(3,4.43,-.38)
    side=b.f(9,3.12,-.19)*(1-b.f(17,2.29,-.62))
    flat=b.f(20,3.65,-.35)
    roll=b.f(23,2.63,b.offset(23,1)-.26)
    back=b.after(27,1.43,.09)
    cyl=turn*(1-side)*(1-flat)
    zoom=207+turn*49+side*24-back*49
    cx=550;cy=426+turn*32-back*32
    s.cam(cx,cy,zoom,-.24*cyl-pi*.5*side,.49*cyl,1)
    s.shell(O,ONES,STEEL,(1-.61*side)*(1-roll+back))
    s.ball(O,.026,STAR,1-roll+back)
    s.paint(c)
    A=s.center;pr=s.project
    colors=(EDGE,SKY,LILAC,STAR)
    # 对齐旧镜头中的四条等高色带。
    def lat(y,angles,unit=1):
        yy=np.asarray(y)
        xy=np.sqrt(np.maximum(0,1-yy**2))*unit
        raw=np.stack(np.broadcast_arrays(xy*np.sin(angles),yy,xy*np.cos(angles)),axis=-1)
        view=raw@s.view.T
        return A+view[:,:,:2]*np.array([1,-1])*m.space.F/s.dist
    lng=np.linspace(-pi/4,pi/4,49)[None,:]
    def strip(lo,hi):
        return lat(np.linspace(hi,lo,21)[:,None],lng)
    def rim(net):
        return np.concatenate([net[0],net[1:,-1],net[-1,-2::-1],net[-2:0:-1,0]])
    show=b.f(4,1.44,-.31)
    away=b.f(9,1.17,-.37)
    hand=b.f(17,1.81,-.48)
    unfold=b.f(19,2.8,.38)
    plate=1-away+hand
    if plate:
        for j,col in enumerate(colors):
            band=strip(.5-.5*j,1-.5*j)
            alpha=(.93-.62*show+.55*unfold)*(1-roll+back)*plate
            form=rim(band)
            face(c,form,col,.27*alpha);path(c,form,col,alpha,2,True)
            for i in range(6,48,6):path(c,band[:,i],EDGE,.48*alpha,1.38)
            if b.t<b.m[4]:
                trace(c,band[10,0],band[10,-1],col,(b.t-b.m[3]-1.09*j)/2.35)
            if back:shine(c,band[10,27],col,back,5)
        if not show or back:
            r=A+zoom*pt(-.83,-sqrt(1-.83**2))
            a=back+(1-show)*(1-turn)
            line(c,A,r,LILAC,a,3.6)
            eq(c,"r",mix(A,r,.70)+[-13,25],43,a,color=LILAC)
        txt(c,"球面的四分之一",(550,705+turn*83*(1-back)),29,EDGE,(1-roll+back)*(1-side))
    lat_y=.6*b.f(6,3.37,-.13)
    dr=.067*(1-.91*b.f(12,1.6,.04))
    rho=sqrt(1-lat_y**2)
    P=pr(lat_y*Y+rho*Z);M=pr(lat_y*Y)
    if show and not flat:
        strip_vis=show*(1-side)*(1-unfold)
        net=strip(lat_y-dr,lat_y+dr)
        face(c,rim(net),JADE,.43*strip_vis)
        path(c,rim(net),EDGE,strip_vis,2.77,True)
        circle=lat(np.array([[lat_y]]),np.linspace(-pi,pi,141)[None,:])[0]
        eq0=b.f(5,.87,-.54)
        path(c,circle,SKY,strip_vis*eq0*.53,2)
        arc=net[10]
        path(c,arc,E,strip_vis,4.7)
        line(c,M,P,E,strip_vis*eq0,2.7)
        if hand:
            path(c,net[:,-1],EDGE,strip_vis,5.1)
            trace(c,net[0,-1],net[-1,-1],STAR,(b.t-b.m[17]-2.12)/1.5)
        shine(c,P,STAR,strip_vis,6)
        if 0<b.sweep(5)<1:shine(c,arc[int(b.sweep(5)*48)],STAR,strip_vis,8)
        a=strip_vis*(1-away)
        txt(c,"竖直高度不变",(1305,157),31,EDGE,a*b.f(4,1.1,.91))
        # 两处用同一量尺展开弧长与斜宽，宽方向只作等倍放大。
        x0=1060;y0=304
        dx=480*rho;dh=75/rho
        ref=b.f(6,1,-1)
        if ref:
            c.set_dash([6,7]);path(c,[(x0,y0),(x0+480,y0),(x0+480,y0+75),(x0,y0+75)],NOTE,.79*a,2,True);c.set_dash([])
        box=[pt(x0,y0),pt(x0+dx,y0),pt(x0+dx,y0+dh),pt(x0,y0+dh)]
        if a:
            face(c,box,EDGE,.14*a*eq0)
            path(c,box,JADE,a*eq0,2.5,True)
            line(c,box[0],box[1],E,a*eq0,5)
            line(c,box[1],box[2],EDGE,a*eq0,5)
            guide(c,net[10,-1],box[0],E,a*eq0*.68)
            txt(c,'弧长',(x0+dx/2,y0-39),30,E,a*eq0)
            txt(c,'斜宽',(x0+dx+68,y0+dh/2),30,EDGE,a*eq0)
            txt(c,'宽度方向放大观察',(1300,456),25,NOTE,a*eq0)
            eq(c,r"L=\frac{1}{4}\times 2\pi\rho=\frac{\pi\rho}{2}",(1300,578),53,a,b.f(5,2.42,-.32),{"ρ":mix(M,P,.64),"L":arc[-1]},E)
            txt(c,'ρ   纬线半径',(1300,699),31,E,a*eq0)
            trace(c,box[1],box[0],STAR,(b.t-b.m[7])/2.11)
            trace(c,box[1],box[2],STAR,(b.t-b.m[7]-2.13)/2.12)
            if b.pulse(8):
                trace(c,box[0],box[1],STAR,(b.t-b.m[8]-.16)/2.17)
                trace(c,box[1],box[2],STAR,(b.t-b.m[8]-2.5)/2.32)
                spotlight(c,P,73,STAR,(b.t-b.m[8]-3.62)/1.73)
    if away and hand<1:
        cut=away*(1-hand)
        ctr=pr(Z)
        glass(c,panel(s,O,1.08,Z,Y),SKY,cut*(1-.86*side),1.4,.12)
        arc=[pr(radial(k,Z,Y)) for k in np.linspace(0,TAU,119)]
        path(c,arc,SKY,cut,2.9)
        path(c,[pr(sqrt(1-k*k)*Z+k*Y) for k in np.linspace(lat_y-dr,lat_y+dr,11)],EDGE,cut,7)
        shine(c,P,STAR,cut)
        guide(c,pr(-Y),pr(Y),SKY,.83*cut)
        guide(c,pr(-Z),ctr,SKY,.53*cut)
        start=b.f(10,2.26,-.04)
        rr=b.f(11,2.06,-.22)
        co=A+pt(0,-zoom*.6)
        tr=[A,co,P]
        if rr:face(c,tr,SKY,.125*rr*cut)
        line(c,A,mix(A,P,start),LILAC,cut,4.7)
        line(c,M,mix(M,P,rr),E,cut,4.7)
        line(c,A,M,NOTE,rr*cut,2.4)
        path(c,[M+[16,0],M+[16,16],M+[0,16]],NOTE,rr*cut,2.4)
        eq(c,"r",mix(P,A,.46)+[18,32],43,start*cut,color=LILAC)
        eq(c,r"\rho",mix(P,M,.52)+[0,-37],41,rr*cut,color=E)
        trace(c,A,P,LILAC,b.sweep(10));trace(c,M,P,E,b.sweep(11))
        txt(c,'经过球心的剖面',(550,815),29,SKY,cut*side)
        magnify=b.f(12,1.89,1.29)
        tg=b.f(13,1.39,-.01)
        # OP=(4/5,-3/5)r，顺时针旋转九十度给出切向 (3/5,4/5)。
        u=pt(.6,.8);w=pt(.8,-.6)
        T=mix(P,pt(1137,247),magnify)
        scale=mix(zoom*dr/.8,222,magnify)
        R0=T+scale*u;H=pt(R0[0],T[1])
        if magnify:
            a=cut*magnify
            path(c,[P-73*u,P+158*u],EDGE,a,3.6)
            path(c,[P-21*w,P-21*w+21*u,P+21*u],STAR,a*tg,2.9)
            guide(c,P,T,SKY,.72*a);guide(c,P+12*u,R0,SKY,.48*a)
            face(c,[T,H,R0],JADE,.14*a)
            line(c,T,H,NOTE,a,2.4)
            line(c,H,R0,E,a,4.1)
            line(c,T,R0,EDGE,a,4.6)
            path(c,[H-[13,0],H+[-13,13],H+[0,13]],NOTE,a,2.3)
            eq(c,r'd\ell',mix(T,R0,.55)+[-55,22],44,a,color=EDGE)
            eq(c,r'dh',mix(H,R0,.5)+[64,0],43,a,color=E)
            txt(c,'切线处放大',(1210,166),29,EDGE,a)
            trace(c,T,R0,STAR,b.sweep(13))
            rot=b.f(14,3.4,-.14)
            if 0<rot<1:
                theta=rot*pi/2
                mat=np.array([[cos(theta),-sin(theta)],[sin(theta),cos(theta)]])
                tri=mix(A,T,rot)+(np.array(tr)-A)@mat.T*mix(1.,222/zoom,rot)
                face(c,tri,STAR,.38*span(rot,0,1,.14))
                for i,col in enumerate((NOTE,E,LILAC)):line(c,tri[i],tri[(i+1)%3],col,span(rot,0,1,.14),5.2)
            for p,q,off in [(H,R0,.36),(M,P,2.18),(T,R0,1.61),(A,P,3.23)]:
                trace(c,p,q,STAR,(b.t-b.m[15]-off)/1.68)
            eq(c,r"\frac{dh}{d\ell}=\frac{\rho}{r}",(1275,586),59,a,b.f(15,3.1,-.23),{'ρ':M,'r':A,'h':H,'ℓ':R0},STAR)
            eq(c,r"\rho\,d\ell=r\,dh",(1280,782),60,a,b.f(16,3.1,-.05),{'ρ':M,'r':A,'h':H,'ℓ':R0},EDGE)
            trace(c,pt(1170,780),pt(1223,780),STAR,(b.t-b.m[16]-3.12)/1.62)
            trace(c,pt(1303,780),pt(1382,780),STAR,(b.t-b.m[16]-4.5)/1.8)
    if hand:layers(c,b,strip,rim,colors,hand,flat,roll,back)


def layers(c,b,strip,rim,colors,hand,flat,roll,back):
    # 球面参数域 [-π/4,π/4]×[-1,1] 与长方形逐块配对。
    if flat<1:
        a=fade(hand,.59,1)*(1-fade(flat,0,.18))
        convert=b.f(18,2.07,.16)
        reset=b.f(19,2.05,.14)
        eq(c,r"\rho\,d\ell=r\,dh",(1280,211),54,a,color=EDGE)
        at=a*(1-fade(convert,.0,.47))
        eq(c,r"dS=\frac{\pi}{2}\,\rho\,d\ell",(1280,419),62,at,b.f(17,2.47,.46),{'ρ':pt(621,411),'ℓ':pt(715,391)})
        eq(c,r"dS=\frac{\pi}{2}\,r\,dh",(1280,419),62,a,convert,{'r':pt(1350,211),'h':pt(1390,211)},STAR)
        trace(c,pt(1354,229),pt(1389,427),STAR,(b.t-b.m[18]-.31)/1.93)
        trace(c,pt(1308,465),pt(1414,465),STAR,(b.t-b.m[18]-2.16)/1.85)
        txt(c,'相同竖直高度，相同面积',(1280,602),32,EDGE,reset*a)
        for i in range(4):
            t=b.f(19,.73,.85*i)
            y=660+35*i
            block(c,1081,y+24,398*t,26,colors[i],.42*a*t,colors[i])
            if t:shine(c,(1081+398*t,y+11),colors[i],a*span(t,0,1,.27),5)
            mid=.75-.5*i
            path(c,rim(strip(mid-.064,mid+.064)),colors[i],t*a,2.55,True)
    loc=mix(pt(1321,424),pt(532,424),roll)
    z=237;H=2*z;W=z*pi/2
    left=loc[0]-W*.5;top=loc[1]-H*.5
    x0=left;y0=top
    if flat:
        for i in range(16):
            j=i//4
            col=colors[j]
            move=fade(flat,i*.027,i*.027+.592)
            net=strip(1-(i+1)/8,1-i/8)
            rect=np.stack(np.meshgrid(np.linspace(left,left+W,49),np.linspace(top+H*i/16,top+H*(i+1)/16,21)),axis=2)
            src=mix(net,rect,move)
            if 0<move<1:src[:,:,1]-=56*sin(pi*move)
            form=rim(src)
            opacity=fade(flat,0,.17)*(1-back)
            face(c,form,col,(.26-.17*roll)*opacity)
            path(c,form,col,(.77-.45*roll)*opacity,1.74,True)
            if 0<move<1:shine(c,src[10,23],col,.89*span(move,0,1,.18),5)
        measure=b.f(21,2.89,-.17)
        ready=fade(flat,.74,1)*(1-back)
        eq(c,r"\frac{\pi r}{2}",(loc[0],133),46,ready,color=E)
        line(c,pt(left,top),pt(left+W,top),E,ready,4)
        if measure:
            edge=pt(left-18,top)
            line(c,edge,edge+[0,H*measure],LILAC,ready,3.85)
            for tick in (0,H/2,H):
                if measure*H>=tick:line(c,edge+[-9,tick],edge+[9,tick],LILAC,ready,3)
            eq(c,"2r",edge+[-53,H/2],40,ready*measure,color=LILAC)
            if measure<1:
                shine(c,edge+[0,H*measure],STAR,1)
                shine(c,pt(550,202+512*measure),STAR,1)
                guide(c,pt(550,202+512*measure),edge+[0,H*measure],LILAC,.78)
        eq(c,r"\frac{\pi r}{2}\times 2r",(1213,809),58,ready*(1-roll),b.f(22,1.65,-.41),{"r":loc-[42,29],"π":loc-[0,246]})
        cancel=b.f(22,.88,1.23)
        for _,ch,x,y,_,bbox in v.typeset(r"\frac{\pi r}{2}\times 2r",58)[1]:
            if ch!="2":continue
            pos=pt(1213+x+(bbox[0]+bbox[2])/2,809+y+(bbox[1]+bbox[3])/2)
            line(c,pos+[-15,18],pos+[-15,18]+pt(33,-38)*cancel,Q,ready*(1-roll)*cancel,4)
        eq(c,r"=\pi r^2",(1503,809),62,ready*(1-roll),b.f(22,1.5,2.27),{'r':loc,'π':loc-[0,246]},STAR)
    if b.t>=b.m[23]-.33:
        note=b.f(23,.62,-.32)*(1-back)
        txt(c,'面积已经算出',(550,864),32,EDGE,note*(1-roll))
        trace(c,pt(1424,874),pt(1580,874),STAR,(b.t-b.m[23]+.12)/2.75)
    if roll:
        dc=pt(1370,424)
        caption=fade(roll,.68,1)*(1-back)
        txt(c,'等面积换形  ·  对照球的大圆',(1370,132),30,EDGE,caption)
        txt(c,'已算出的面积',(855,133),26,NOTE,caption)
        eq(c,r"\pi r^2",(1002,133),45,caption,color=STAR)
        op=roll*(1-back)
        # h 从北极向下累计，圆盘半径 a=√(rh/2)。相同角度占比保持子带的面积。
        progress=(.25*b.f(24,3.1,-.16)+.25*b.f(25,3.04,.72)
                 +.25*b.f(26,3.29,-.05)+.25*b.f(27,1.77,-.38))
        c.save();c.set_dash([6,7]);c.arc(*dc,z,0,TAU)
        ink(c,SKY,op*.58);c.set_line_width(2);c.stroke();c.restore()
        if not progress:
            off=(b.t-b.ends[23]+.68)/2.64
            trace(c,dc-[0,z],dc,EDGE,off-.08)
            spotlight(c,dc,74,EDGE,off-.34)
        for j,col in enumerate(colors):
            ds=min(progress,(j+1)/4)
            if ds<=j/4:continue
            ya=y0+j/4*H;yb=y0+ds*H
            block(c,x0,yb,W,yb-ya,col,.38*op,col)
            u=z*sqrt(j/4);v0=z*sqrt(ds)
            c.new_path();c.arc(*dc,v0,0,TAU);c.arc_negative(*dc,u,TAU,0)
            ink(c,col,.31*op);c.fill_preserve();ink(c,col,.96*op);c.set_line_width(2.51);c.stroke()
            for angle in np.linspace(0,TAU,9)[:-1]:
                u0=pt(sin(angle),cos(angle))
                line(c,dc+u*u0,dc+v0*u0,col,.56*op,1.6)
            shine(c,dc+pt(.22,.9755)*(u+v0)*.5,col,op,4)
        if progress:
            col=colors[min(3,int(4*progress-.00001))]
            y=y0+progress*H;tip=dc+pt(z*sqrt(progress),0)
            line(c,(x0,y),(x0+W,y),col,op,4.3)
            arc=dc-pt(z*sqrt(progress),0)
            guide(c,pt(x0+W,y),arc,col,op*.79)
            shine(c,pt(x0+W,y),col,op);shine(c,arc,col,op)
            trace(c,pt(x0+W,y),arc,col,(b.t-b.m[24]-2.8)/2.52)
            line(c,(x0+W+24,top),(x0+W+24,y),col,op,3.84)
            eq(c,"h" if progress<1 else "2r",(x0+W+72,(top+y)/2),41,op,color=col)
            line(c,dc,tip,LILAC,op,4.55);shine(c,tip,STAR,op)
            eq(c,"a" if progress<1 else "r",mix(tip,dc,.54)+[0,-38],46,op*fade(progress,0,.12),color=LILAC)
            old=1-b.f(27,.89,1.41)
            eq(c,r"\frac{\pi r}{2}\,h=\pi a^2",(959,815),63,op*old,b.f(25,2.16,-.58),{'h':pt(x0+W,y),'a':tip,'π':dc})
            eq(c,r"h=2r\quad\Longrightarrow\quad \pi r^2=\pi a^2\quad\Longrightarrow\quad a=r",(960,812),53,op,b.f(27,1.45,2.13),{'r':tip,'h':pt(x0+W,y)},STAR)
            trace(c,pt(x0+W,y),arc,STAR,(b.t-b.m[26]-1.16)/2.28)



def practice(s,c,b):
    # 每题先出量测条件，等提问和静默结束后再转动或收缩，最后显示结论。
    t=b.t
    u=b.f(3,1.25,-.76)
    w=b.f(6,1.21,-.73)
    a=1-fade(u,0,.50);box=fade(u,.5,1)*(1-fade(w,0,.5));loop=fade(w,.5,1)*(1-b.after(9,1.71,.29))
    if a:
        start=b.f(0,1.81,-.63)
        walk=b.f(1,1.85)
        replay=b.f(2,2.79,b.offset(2,1)-.44)
        theta=-.74+.74*walk+.93*replay
        U=radial(theta);T=radial(theta+pi/2)
        s.cam(582,471,228,.41*(1-start),.53*(1-start),start,openq=1)
        for rr in (.5,1,1.39):s.shell(O,ONES*rr,STEEL,(.42 if rr!=1 else 1)*a)
        s.ball(O,.039,STAR,a)
        s.ball(U,.066,STAR,a)
        s.vec(U,.33*U,GRAD,a,4.8)
        s.vec(U,U+.62*T,JADE,a*b.f(1,1.03,-.07),4)
        s.paint(c)
        p=s.project(U);g=s.project(.33*U);d=s.project(U+.62*T)
        ring=[s.project(radial(phi)) for phi in np.linspace(-.74,theta,61)]
        path(c,ring,STAR,a,3.74)
        shine(c,p,STAR,a)
        eq(c,r"\nabla U",g+[-100,-46],42,a,color=GRAD)
        eq(c,r"d\vec l",d+[56,0],44,a*b.f(1),color=EDGE)
        eq(c,r"dU=\nabla U\cdot d\vec l",(1384,318),60,a,b.f(0,2.61,.12),{'U':p,'l':d})
        txt(c,"等值面上的一步",(1379,184),32,SKY,a)
        project=b.f(2,.38)
        l=norm(g-p);r0=norm(d-p)
        trace(c,p,d,EDGE,b.sweep(1))
        spotlight(c,p,69,STAR,b.sweep(0,2.1))
        if project:
            path(c,[p+l*22,p+(l+r0)*22,p+r0*22],STAR,project*a,3.3)
            shine(c,mix(d,p,project),STAR,a*span(project,0,1,.17),7)
        eq(c,r"\cos 90^\circ=0",(1385,480),51,a,b.f(2,.72),{'0':p},EDGE)
        eq(c,r"dU=0",(1386,631),58,a,b.f(2,1.21,.52),{'U':p},STAR)
        if replay:
            guide(c,p,pt(1054,743),STAR,a*replay)
            txt(c,'读数',(1146,745),30,SKY,a*replay)
            line(c,(1222,745),(1558,745),EDGE,a*replay,5)
            eq(c,"2",(1617,745),43,a*replay,color=EDGE)
            shine(c,(1558,745),STAR,a*replay)
    if box:
        s.cam(578,448,243,.54,.32,.72)
        h=1-.77*b.after(4,3.1,.1)
        cells=b.f(4,1.75)
        for j in [-1,0,1]:
            for k in [-1,0,1]:
                for i in range(6):
                    x=-1.94+(i*.66+t*1.32+.14*k)%3.96
                    at=x*X+.58*(j*Y+k*Z)
                    alpha=box*span(x,-1.94,2.02,.35)*(.43 if k<0 else .91)
                    s.vec(at-.18*X,at+.19*X,E,alpha,3.25)
        for side,col in [(-1,LILAC),(1,EDGE)]:
            p0=X*h*side
            s.vec(p0,p0+side*X*.48,col,box,4.25)
        s.ball(O,.034,STAR,box);s.paint(c)
        cube(s,c,O,h,box,SKY,.28)
        txt(c,'处处相同的速度箭头',(1394,189),32,E,box*b.f(3,1.51,.29))
        for j,side in enumerate((-1,1)):
            col=(LILAC,EDGE)[j]
            glass(c,square(s,side*h,h),col,cells*box,3,.16)
            y=338+122*j
            p=s.project(side*h*X)
            dest=pt(1374,y)
            eq(c,(r"-vS",r"+vS")[j],(1155,y),51,box,b.f(4,1.22,.74*j),{'S':p},col)
            line(c,dest,dest+[300*cells*h*h,0],col,box*cells,13)
            shine(c,dest+[300*cells*h*h,0],col,cells*box)
            trace(c,p,dest,col,(t-b.m[4]-.91*j)/1.83)
        eq(c,r"\Phi=-vS+vS=0",(1389,633),55,box,b.f(4,1.91,2.52),{'Φ':s.project(O),'S':s.project(X*h)},STAR)
        eq(c,r"\nabla\cdot\vec v=\lim_{V\to 0}\frac{0}{V}=0",(960,844),56,box,b.f(5,1.78,b.offset(5,1)-1.66),{'V':s.project(Y*h),'v':s.project(O)})
        for j in [-1,1]:spotlight(c,s.project(j*h*X),73,EDGE if j==1 else LILAC, (t-b.m[3]-3.91-j*.83)/1.97)
    if loop:
        s.cam(578,458,240,.41,-.61,.91)
        whirl(s,t,loop*.76);wheel(s,t,loop*.93)
        rot=b.after(6,2.17,3.04)
        phi=pi*rot
        # 真实水流固定，转动的是取向。出发点始终在 +y 上。
        first=X*cos(phi)-Z*sin(phi)
        axis=Z*cos(phi)+X*sin(phi)
        s.vec(O,1.56*axis,SKY,loop,4.65)
        s.vec(O,1.09*Z,GRAD,loop*fade(rot,.94,1),5.54)
        s.paint(c)
        r0=1.
        def at(angle):return s.project(r0*radial(angle,first,Y))
        pts=[at(k) for k in np.linspace(0,TAU,96)]
        glass(c,pts,JADE,loop,3,.08)
        zeta=pi*.5+TAU*(t-b.m[6])*.207
        for off in [0,pi]:
            rr=zeta+off;arrow(c,at(rr-.17),at(rr+.07),EDGE,loop,4.46,14)
            shine(c,at(rr+.07),STAR,.84*loop,4)
        normal=s.project(1.56*axis)
        eq(c,r"\hat n",normal+[35,-35 if rot<.6 else 48],45,loop,color=SKY)
        txt(c,'只改变圆面的定向',(1390,162),31,SKY,loop)
        eq(c,r"(\nabla\times\vec v)\cdot\hat n=\lim_{S\to0}\frac{\Gamma}{S}",(1390,301),54,loop,w,{'n':normal,'Γ':pts[0]})
        switch=b.f(8,1.43,-.37)
        for j,val in enumerate(("+","-")):
            alpha=loop*(1 if not j else switch)
            col=EDGE if not j else LILAC
            eq(c,r"\hat n="+val+r"\hat z",(1161,461+129*j),44,alpha,color=col)
            eq(c,r"\Gamma="+val+r"\pi",(1454,461+129*j),42,alpha,color=col)
            eq(c,val+"2",(1693,461+129*j),48,alpha,color=col)
        txt(c,'半径为 1 时的环量',(1454,383),25,NOTE,loop)
        txt(c,'缩到中心的极限',(1693,383),25,NOTE,loop)
        for i in [0,1]:
            shrink=fade(t,b.m[6+2*i]+.16,b.m[6+2*i]+2.96)
            if 0<shrink<1:
                small=[s.project(O)+(pos-s.project(O))*(1-shrink) for pos in pts]
                path(c,small,STAR,span(shrink,0,1,.18)*loop,2.92,True)
        eq(c,r"\nabla\times\vec v=2\,\hat z",(1386,744),60,loop,b.f(9,1.86,.29),{'2':s.project(Z),'v':s.project(O)},GRAD)
        if switch:
            trace(c,pt(1454,483),pt(1454,559),STAR,(t-b.m[8]-.04)/1.9)
            trace(c,pt(1693,483),pt(1693,559),STAR,(t-b.m[8]-1.49)/1.9)
            spotlight(c,s.project(Z),66,GRAD,(t-b.m[9]-1.04)/2.83)




