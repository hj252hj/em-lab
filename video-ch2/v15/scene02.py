"""切割后保留 v14 的物理模型。所有新动作按新旁白的起止帧定时。"""
from studio15 import *
from cuts import old
from fractions import Fraction

# 由第一段端点产生读数和算式，面板与公式共用同一精确分数。
DX=Fraction(1,4)
UPPER=1+DX
END_TERM=4/UPPER
EXACT=4-END_TERM
EXCESS=4*DX-EXACT
def ratio(x):
    return rf'\frac{{{x.numerator}}}{{{x.denominator}}}'

def take(b,i,first,order=None):
    """v14 的动作键按物理对象编号，播放顺序由它的 ORDER 给出。"""
    order=order if order is not None else m.ORDER.get(i,range(len(b.m)))
    marks=[b.dur+20]*len(m.LESSONS[i][2])
    stops=marks.copy()
    for key,a,z in zip(order,b.m,b.ends):
        marks[key]=a;stops[key]=z
    start=b.ends[m.WATCH.get(i,0)]+2.48
    data=dict(i=i,dur=b.dur,start=b.start,begin=start,end=start+m.LESSONS[i][1],m=marks,ends=stops)
    obj=m.Cue(data,b.t)
    # 原片的引导光以整片时间表示。用每句起止点线性重定时，不移动已闭环的空间锚点。
    src=old[first-1:first-1+len(b.m)]
    origin=np.array([[a,z-.09] for a,z,_ in src]).ravel()
    pos=np.column_stack((b.m,b.ends)).ravel()
    obj.start=float(np.interp(b.t,pos,origin))-b.t
    return obj

def coulomb(s,c,b):
    a=take(b,0,1)
    m.force(s,c,a)
    a.start=old[5][0]-b.m[5]
    m.reading(c,a)
    trace(c,pt(816,419),pt(1152,419),STAR,(b.t-b.rows[1][0]+.23)/4)
    for i,center in enumerate([pt(550,419),pt(814,419)]):
        spotlight(c,center,85,Q,(b.t-b.m[1]-.52-1.8*i)/3)

def field(s,c,b):
    a=take(b,1,17)
    a.out=b.f(8,.82,-.86)
    # 只有代数式切换，约分、换算共用原位的距离尺。
    ruler=m.scale_r
    m.scale_r=lambda ctx,x,y,z,opacity,label:ruler(ctx,x,y,z,1,label)
    try:m.force(s,c,a)
    finally:m.scale_r=ruler
    m.reading(c,a)
    if not a.out:return
    p=s.project(2*X);q=s.project(O)
    h=s.project(2.32*X);r=pt(814,715)
    ref={"E":h,"2":r,"Q":q,"1":pt(1410,238)}
    show=b.f(8,2.54,.52)
    eq(c,r"E(2)=\frac{kQ}{2^2}=1",(683,828),58,1-b.out,show,ref)
    trace(c,q,p,R,(b.t-b.m[8]-.72)/2.46)
    spotlight(c,h,63,E,(b.t-b.m[8]-2.07)/2.03)
    for i in range(2):
        trace(c,pt(550,679),pt(1078,679),R,(b.t-b.m[9]+.16-i*.88)/1.12)
    eq(c,r"\Longrightarrow\quad kQ=1\times2^2",(1158,827),54,1-b.out,b.f(9,2.14),ref)
    eq(c,r"=4",(1400,827),60,1-b.out,b.f(9,.68,2.42),color=STAR)
    spotlight(c,q,109,Q,(b.t-b.m[9]-2.13)/2.5)

def addition(s,c,b):
    a=take(b,2,25)
    a.m[9]+=b.offset(9,1)-.41
    m.vectors(s,c,a)
    m.reading(c,a)
    if b.t<b.m[8]:return
    p,h,z=map(s.project,(2*X,3.23*X,3.23*X+1.64*Y))
    # 三条边共用场强的单位长度；斜边上的刻痕在猜测后才落下。
    for j,(v0,v1,num) in enumerate([(p,h,3),(h,z,4),(p,z,5)]):
        trace(c,v0,v1,STAR,(b.t-b.m[8]-j*1.26)/1.92)
        n=norm(pt(v0[1]-v1[1],v1[0]-v0[0]))*7.4
        for k in range(1,num):
            pos=mix(v0,v1,k/num)
            alpha=b.f(9,.45,(.5+1.41*j if j<2 else b.offset(9,1)+.35)+k*.22)
            line(c,pos-n,pos+n,STAR,alpha*(1-b.out),2.8)
    spotlight(c,h,72,STAR,(b.t-b.m[9]+.1)/2.4)
    trace(c,p,z,E,(b.t-a.m[9]-.7)/2.14)

def flux(s,c,b):
    a=take(b,4,48)
    c.save()
    c.translate(0,23*span(b.t,.01,1.3,.26)+28*span(b.t,b.m[10]+2.64,b.dur-.01,.86))
    m.projection(s,c,a)
    m.reading(c,a)
    c.restore()
    t=b.t
    d=.5*X+sqrt(.75)*Y
    trace(c,s.project(X),s.project(X+.45*d),JADE,(t-b.m[7]-.83)/2.55)
    trace(c,pt(1586,736),pt(1586,608.5),SKY,(t-b.m[8]-1.03)/2.69)
    for j,p in enumerate([s.project(X+.77*X),s.project(X+.45*d)]):
        spotlight(c,p,70,[E,JADE][j],(t-b.m[9]-1.27*j)/2.7)

def section(s,c,b):
    a=take(b,7,85)
    a.m[6]=b.ends[5]+.52
    m.cut(s,c,a)
    m.reading(c,a)

def external(s,c,b):
    a=take(b,8,92)
    m.outside(s,c,a)
    m.reading(c,a)

def gauss(s,c,b):
    a=take(b,9,102)
    c.save()
    c.translate(0,32*span(b.t,a.m[6]-1.15,a.m[7]+1.21,1.18))
    # 箭头与帽号是组合字形。整条投影式在法向标尺展开后显现，避免帽号单独飞行。
    original=a.math
    def draw(ctx,key,tex,*args,**kwargs):
        if key!=12:
            return original(ctx,key,tex,*args,**kwargs)
        alpha=a.f(12,.67,.81)*(1-a.f(7,.4,-.48))
        eq(ctx,tex,(960,841),55,alpha)
    a.math=draw
    # 分场放大窗先完全退场，下一拍再显示闭合面求和。
    phase=a.f
    def timed(key,d=1.1,delay=0):
        u=phase(key,d,delay)
        if key==6 and delay==-.42:
            u*=1-phase(7,.72,-.86)
        return u
    a.f=timed
    m.net(s,c,a)
    lit=a.f(6,.86,.59)*(1-a.f(7,.72,-.86))
    if lit:
        normal=norm(.76*X+.86*Y+.24*Z)
        anchor=s.project(1.19*normal)
        aim=norm(s.project(1.48*normal)-anchor)
        for origin,radius in [(anchor,79),(pt(1431,477),153)]:
            tip=origin+radius*aim
            c.set_dash([8,6])
            line(c,origin,tip-10*aim,JADE,lit*.95,2.6)
            c.set_dash([])
            arrow(c,tip-19*aim,tip,EDGE,lit,2.6,14)
        eq(c,r"\hat n",tip+[18,-17],35,lit,color=EDGE)
        trace(c,pt(1431,477),tip,EDGE,(b.t-a.m[12]+.36)/1.7)
    m.reading(c,a)
    c.restore()

def work(s,c,b):
    a=take(b,10,116)
    a.m[12]=b.dur
    m.work(s,c,a)
    m.reading(c,a)
    trace(c,pt(781,517),pt(1130,517),LILAC,(b.t-b.m[7]-.31)/2.67)
    spotlight(c,pt(1130,376),71,STAR,(b.t-b.m[7]-2.31)/2.01)
    u=a.f(12,1.12,-1.26)
    if u:
        for j,col in enumerate((JADE,SKY,STAR,LILAC)):
            p=1+j/4
            block(c,1267,424-80*(4-4/p),82,80*(4/p-4/(p+.25)),col,.68*u,col)

def shells(s,c,b):
    a=take(b,13,201)
    # 相机向左让出读数尺时，P 的电位标记随球面走，到位再亮字。
    def moving_label(ctx,src,p,*args,**kw):
        if src=="U=2" and a.m[11]<a.t<a.m[12]+.41:
            if a.t<a.m[12]:return
            size,alpha=args
            args=(size,alpha*a.f(12,.41))
        eq(ctx,src,p,*args,**kw)
    m.eq=moving_label
    try:m.equipotential(s,c,a)
    finally:m.eq=eq
    m.reading(c,a)


def sphere(s,c,b):
    # 从投影镜头所用的面元拉远。四个样本取自球体实际经纬网，面积随纬度变化。
    t=b.t
    enter=fade(t,0,2.55)
    move=fade(t,b.ends[0]+2.48,b.m[1]-2.1)
    s.cam(368+592*enter,424,584-336*enter,-.55+.69*enter,.125+.015*enter,1-.77*enter)
    s.shell(O,ONES,STEEL,fade(t,.9,2.9))
    s.charge(O,.18*enter,Q);s.aura(size=1.18,a=.66*enter**3)
    cells=g.facets()
    picks=[1*12+7,8*12+9,9*12+4,3*12+2]
    pts=[]
    for j,num in enumerate(picks):
        n,poly,_=cells[num]
        d=norm(mix(X,n,enter));h=norm(np.cross(d,Z))
        u=1 if j==0 else fade(move,(j-1)*.27+.02,j*.27+.11)
        tip=(1.77-.35*enter)*d
        s.vec(d,tip,E,u,3.5)
        s.vec(d+.09*h,1.32*d+.09*h,JADE,u*b.f(3,.74,.21*j),2.42)
        pts.append((d,tip,poly,u))
    s.paint(c)
    A=s.center
    cover=b.f(5,3.4,.1);gather=b.f(4,4.15)
    factor=b.f(7,2.17,2.09)
    collect=b.f(8,1.95,.37);replace=b.f(9,1.64,1.58)
    left=1-b.f(10,.52,-.55)
    if cover:
        for i,(n0,quad,dist) in enumerate(cells):
            if n0@s.view[2]<.06:continue
            f=fade(cover,.83*dist,.83*dist+.17)
            glow=sin(pi*fade(collect,.68*dist,.68*dist+.32))
            bright=sin(pi*fade(replace,.72*dist,.72*dist+.28))
            if f:
                poly=[s.project(q) for q in quad]
                face(c,poly,JADE,f*(.10+.32*glow+.14*bright))
                path(c,poly,EDGE,f*(.51+.35*glow),1.43,True)
    K=s.project(pts[0][1]);B=s.project(pts[0][0])
    eq(c,"Q",A+[-61,48],42,enter)
    eq(c,r"\vec E",K+[45,6],44,enter)
    eq(c,"dS",B+[28,47],37,enter*(1-b.f(1)))
    txt(c,"等距 · 场强大小相同",(413,291),29,E,b.f(2,.72)*(1-b.out))
    txt(c,"外法线与电场同向",(1527,353),29,JADE,b.f(3)*(1-b.out))
    eq(c,r"\theta=0^\circ",(1527,434),50,b.f(3)*(1-b.out))
    for j,(d,k,poly,u) in enumerate(pts):
        p=s.project(d);h=s.project(k)
        q0=g.corners(lambda i,x:s.project(X+.355*(i*(sqrt(.75)*X-.5*Y)+x*Z)))
        patch=[mix(a,s.project(vv),enter) for a,vv in zip(q0,poly)]
        lead=span(gather,j*.22,j*.22+.33,.10)
        extra=sin(pi*fade(t,b.m[5]+.44+.74*j,b.m[5]+1.69+.74*j))
        face(c,patch,JADE,u*(.30+.39*lead+.25*extra))
        path(c,patch,EDGE,u,2.62,True)
        shine(c,p,STAR,u,5.4)
        f=b.f(1,.72,.36*j)
        guide(c,A,p,LILAC,.72*f)
        eq(c,"r",mix(A,p,.65)+[19,0],36,f*(1-b.f(4,.56,-.51)),color=LILAC)
        trace(c,A,p,LILAC,(t-b.m[1]-.36*j)/1.37)
        spotlight(c,p,73,EDGE,(t-b.m[0]-.87)/4.1 if j==0 else -1)
        # 各自旋到同一把读数尺上，排除透视缩短造成的错觉。
        a=b.f(2,1.12,.26*j)
        tail=pt(328,365+47*j)
        end=tail+pt(168,0)
        dim=1-b.out
        if a:
            arrow(c,mix(p,tail,a),mix(h,end,a),E,dim*a*.91,3.4,15)
            guide(c,end,pt(496,510),NOTE,.45*a*dim)
            trace(c,tail,end,E,(t-b.m[7]-.36*j)/1.4)
        # 分配律：场强副本从各自项中脱离；各块 ΔS 的下标保留。
        dest=pt(505+253*j,807)
        flight=fade(gather,.219*j,.219*j+.30)
        if flight and left:
            raise_e=fade(factor,0,.22)
            cross=fade(factor,.22,.83)
            shrink=fade(factor,.25,.84)
            lit=fade(flight,.08,.44)
            flying=mix(h,dest,lit)
            em=mix(flying,pt(555,807),cross)
            em[1]+=59*raise_e
            area=mix(mix(p,dest+[83,0],fade(flight,.45,1))+pt(32*sin(pi*fade(flight,.45,1)),0),pt(726+177*j,807),shrink)
            if cross<1:
                eq(c,"E",em,49,lit*(1-fade(cross,.35 if j else .9,.91 if j else 1)),color=E)
            eq(c,fr"\Delta S_{{{j+1}}}",area,47,fade(flight,.8,.99)*(1-fade(collect,0,.40)))
            if j:eq(c,"+",mix(dest+[-67,0],pt(641+177*j,807),shrink),42,flight*(1-fade(collect,0,.40)))
            spotlight(c,dest,48,E,(t-b.m[6]-.49*j)/1.32)
            if lead:halo(c,p,82,STAR,.42*lead)
    if gather and left:
        slide=fade(collect,.39,1)
        eq(c,r"\Phi=",pt(396+46*fade(factor,.31,.86)+183*slide,807),58,fade(gather,0,.34)*left)
        eq(c,r"+\cdots",(1485-85*fade(factor,.25,.84),807),45,fade(gather,.88,1)*(1-fade(collect,0,.4)))
        eq(c,"E",pt(555+163*slide,807+59*(1-fade(factor,.83,1))),55,fade(factor,.78,.86)*left,color=E)
        for x,src in [(636,"("),(1494,")")]:eq(c,src,(x,805),62,fade(factor,.87,1)*(1-fade(collect,0,.4)))
        links={"S":B,"∑":pt(1065,807),"r":mix(A,B,.5)}
        eq(c,r"\sum_i\Delta S_i",(861,807),55,left,fade(collect,.36,.99),links)
        eq(c,r"=E\,4\pi r^2",(1165,807),57,left,replace,links)
        if replace:
            txt(c,"数学基础 01 · 球面积",(1165,893),26,EDGE,left*replace)
    form=r"\Phi=\frac{Q}{4\pi\varepsilon_0 r^2}\times4\pi r^2"
    link={"E":K,"S":B,"Q":A,"Φ":pt(610,807),"r":mix(A,B,.5)}
    cancel=b.f(11,2.64,.3)
    done=b.f(12,1.33,-.85)
    if b.f(10):
        eq(c,form,(960,824),66,1-done,b.f(10,1.46),link)
        if cancel and done<1:
            for key,L,x,y,_,(l0,u0,r0,d0) in v.typeset(form,66)[1]:
                if key not in ['4','π','r','2']:continue
                pos=pt(960+x+(l0+r0)/2,824+y+(u0+d0)/2)
                f=fade(cancel,0,.50) if key in ['4','π'] else fade(cancel,.46,.96)
                halo(c,pos,35,STAR,.21*f*(1-done))
                line(c,pos+[-13,14],pos+[-13+27*f,14-28*f],Q,f*(1-done),2.5)
    eq(c,r"\Phi=\frac{Q}{\varepsilon_0}",(960,817),70,1-b.out,done,{"Φ":pt(701,827),"Q":pt(873,777)})
    spotlight(c,A,99,Q,(t-b.m[13]+.14)/2.47)
    spotlight(c,pt(882,822),84,PHI,(t-b.m[13]-1.35)/2.32)
    m.value(c,(415,626),"总通量","1",PHI,b.f(13,.85,-.5)*(1-b.out))


def estimate(s,c,b):
    hide=b.f(20,.67,-.67)*(1-fade(b.t,b.dur-.76,b.dur-.06))
    if hide==1:
        routes(s,c,b)
        return
    # 与 work 末帧共用 q、A、B、相机和四段能量的有向刻度；转入函数图才允许读面积。
    down=b.f(0,2.06);y=376-137*down;gy=517+128*down
    s.cam(432,y,349)
    s.charge(O,.145,Q);s.aura(size=.7,a=.35);s.ray(O,(2.26+.64*down)*X,1,1.4)
    s.charge(2*X,.064,Q)
    spin=b.f(5,2.7,.23)
    s.paint(c)
    if hide:c.push_group()
    eq(c,"Q",(432,y-84),46);eq(c,"q",(1130,y-59),42)
    tint=(JADE,SKY,STAR,LILAC)
    def shift(x):return 432+349*x
    def xy(x):return pt(shift(x),gy-256/x**2)
    def region(x1,x2):
        return [(shift(x1),gy)]+[xy(x) for x in np.linspace(x1,x2,65)]+[(shift(x2),gy)]
    rise=b.f(1,1.3,.56)
    board(c,425,326,1070,404,down)
    line(c,(781-172*down,gy),(1130+212*down,gy),R,1,3)
    eq(c,'x',(1377,gy+4),40,down,color=LILAC)
    for j,p in enumerate((781,1130)):
        guide(c,pt(p,gy),pt(p,y+46),LILAC,.73*down)
        line(c,(p,gy-11),(p,gy+11),LILAC,1,3)
        eq(c,"AB"[j],(p,y+196-131*down),42,1 if j else 1-span(spin,.58,.98,.10))
        eq(c,str(j+1),(p,gy+47),39,down,color=LILAC)
        spotlight(c,(p,gy+47),50,LILAC,(b.t-b.m[0]-1.28-j*.91)/1.72)
    arrow(c,(609,gy),(609,gy-275*down),NOTE,down,2.1,14)
    eq(c,"E",(551,gy-244*down),42,down)
    line(c,(599,gy-256),(619,gy-256),NOTE,rise,2)
    eq(c,"4",(641,gy-256),34,rise,color=E)
    guide(c,(665,gy-256),xy(1),E,.5*rise)
    eq(c,r"kQ=4",(257,y+12),37,rise*(1-b.out),b.f(1,1.11),{"Q":pt(432,y)},color=STAR)
    eq(c,r"E(x)=\frac{4}{x^2}",(1295,518),43,rise*(1-b.f(5)),b.f(1,1.31,.81),{"E":pt(781,y),"x":pt(781,gy)})
    # 场强测量副本的长度 256 像素，对应纵轴的 4。与第一步底边使用同一个原点。
    pos=pt(781,mix(y,gy,spin))
    tip=pos+pt(cos(pi*spin/2),-sin(pi*spin/2))*256
    present=rise*(1-b.f(6))
    arrow(c,pos,tip,E,present,4.4,18)
    eq(c,r"\vec E",tip+[15-73*spin,-52+40*spin],39,present*(1-fade(spin,.03,.22)+fade(spin,.96,1)))
    for j in range(4):
        a=b.f(2,.55,.35*j)
        u=pt(781+87.25*j,gy)
        line(c,u,u+[87.25*a,0],tint[j],a*(1-b.f(15)),6)
        line(c,u+[0,-10],u+[0,10],tint[j],a*(1-b.f(15)),2.8)
        spotlight(c,u+[44,0],53,tint[j],(b.t-b.ends[2]-.39*j)/1.26)
    end=pt(868.25,gy)
    span0=b.f(4,1.22,.21)*(1-b.f(15))
    eq(c,r"\frac{5}{4}",end+[0,43],37,span0,color=LILAC)
    guide(c,end,end-[0,251],LILAC,span0*.61)
    shine(c,end,LILAC,span0,4)
    trace(c,pt(781,gy),end,STAR,(b.t-b.m[4])/2.25)
    start=0
    draw=b.f(5,1.91,1.22)
    if draw:path(c,[xy(x) for x in np.linspace(1,1+draw,131)],E,draw,3.6)
    n=4
    for i,N in [(15,8),(16,32),(17,128)]:
        if b.f(i,.61)>0:n=N;start=i
    show=1-b.f(15,.63)
    panel=1-b.f(15,.47,-.53)
    for j,col in enumerate(tint):
        a=1+j/4;z=a+1/4
        val=4/a-4/z
        fly=b.f(6,1.45,.64*j)
        settle=b.f(6,1.02,1.27+.64*j)
        if show:
            center=mix(pt(1267,424-80*(4-4/a)),pt(shift(a),gy),fly)
            block(c,*center,mix(82,87.25,fly),val*mix(80,256,fly),col,.68*show*(1-settle),col)
            if settle:
                pts=[pt(shift(d),mix(gy-val*256,xy(d)[1],settle)) for d in np.linspace(a,z,42)]
                face(c,[(shift(a),gy)]+pts+[(shift(z),gy)],col,.60*show*settle)
                path(c,pts,col,show*settle,3)
                trace(c,pt(shift(a),gy),pt(shift(z),gy),col,(b.t-b.m[6]-1.18-.64*j)/1.66)
    foot=pt(781,gy);top=xy(1)
    trace(c,foot,top,E,(b.t-b.m[7])/2.45)
    trace(c,foot,end,STAR,(b.t-b.ends[7]-.07)/2.32)
    extend=b.f(8,1.44,-1.73);extra=b.f(9,1.18,-1.39)
    exact=b.f(18,2.21,.45)
    count=extend+3*b.f(14,2.52,-.41) if n==4 else n
    if n>4:
        eq(c,str(n),(1281,490),49,1-exact,color=EDGE)
        txt(c,'段',(1357,490),28,EDGE,1-exact)
        txt(c,"红色是多算的面积",(1331,417),26,Q,1-exact)
    for j in range(n):
        a=1+j/n;z=a+1/n
        f=fade(count-j,0,1)*(1-exact)
        if not f:continue
        mark=xy(a);w=349/n
        if n>4:
            prev={8:4,32:8,128:32}[n]
            high=xy(1+(j*prev//n)/prev)
            mark[1]=mix(high[1],mark[1],b.f(start,1.64,.12))
            block(c,mark[0],gy,w,gy-mark[1],JADE,.44*f)
        poly=[(mark[0],gy),mark,mark+[w,0],(mark[0]+w,gy)]
        path(c,poly,EDGE,.85*f,min(2.5,18/n))
        face(c,[mark,mark+[w,0]]+[xy(u) for u in np.linspace(z,a,16)],Q,.86*extra*f)
    if exact:
        face(c,region(1,2),JADE,.46*exact)
        path(c,[xy(x) for x in np.linspace(1,2,154)],E,exact,3.4)
        shine(c,xy(1+b.f(18,3.46)),STAR,b.pulse(18),6)
    values=[('左端估计',4*DX,STAR,8),('实际面积',EXACT,EDGE,12),('多算',EXCESS,Q,13)]
    for j,(lab,num,col,i) in enumerate(values):
        hit=b.f(i,.62,-.58)*panel;h=395+88*j
        txt(c,lab,(1268,h),28,col,hit)
        txt(c,str(num).replace('/', ' / '),(1406,h),42,col,hit)
        if j==2:guide(c,(1218,h),pt(842,416),Q,.81*hit)
    # 先从曲线取出第一块，再按 01 的原函数做端点差。最后一个等号只在计算已完成时出现。
    link={"x":end,"E":top,"U":foot,"W":pt(1308,385),"∫":pt(829,511),"4":pt(642,389)}
    def stage(src,j,k,size=53):
        a=1-b.f(k,.37,-.42)
        if a:eq(c,src,(960,829),size,a,b.f(j,1.37,-.31),link)
    eq(c,r"\sum_i\frac{\Delta W_i}{q}=U_A-U_B",(960,826),56,1-b.f(2,.39,-.52))
    eq(c,r"\Delta x=\;?",(960,828),56,b.f(2,.86)*(1-b.f(3,.54,-1.77)))
    eq(c,r"\Delta x=\frac{2-1}{4}=\frac{1}{4}",(960,828),53,1-b.f(4,.32,-.35),b.f(3,1.11,-1.23),link)
    stage(r"1+\frac{1}{4}=\frac{5}{4}",4,5)
    stage(r"E(1)=4\qquad\Delta x=\frac{1}{4}",5,6)
    stage(r"U_A-U_B=\sum_i\frac{\Delta W_i}{q}",6,8)
    stage(r"E(1)\Delta x=4\times\frac{1}{4}=1",8,10)
    area=r"\int_1^{5/4}\frac{4}{x^2}\,dx"
    stage(area+r"=\left[-\frac{4}{x}\right]_1^{5/4}",10,11)
    # 端点、减负数与倒数依次对应高亮，不让三种变换同一拍跳过。
    if b.m[11]-.3<=b.t<b.m[12]:
        t=b.t-b.m[11]
        plus,recip,divide=(b.offset(11,z) for z in (1,2,3))
        xtra=b.m[12]-b.m[11]
        active=fade(t,-.23,.15)*(1-fade(t,xtra-.86,xtra-.59))
        bracket=r"\left[-\frac{4}{x}\right]_1^{5/4}"
        rhs=r"4-\frac{4}{5/4}"
        k0=active*(1-fade(t,recip-.46,recip-.19))
        if k0:
            eq(c,bracket+"=",(562,829),55,k0)
            eq(c,r"\left(-\frac{4}{5/4}\right)",(784,829),59,k0,color=EDGE)
            eq(c,r"-\left(-\frac{4}{1}\right)",(1002,829),55,k0*(.56+.44*fade(t,.99,1.41)),color=STAR)
            eq(c,'='+rhs,(1310,829),57,k0*fade(t,plus+.17,plus+.68))
            trace(c,pt(890,901),pt(1104,901),STAR,(t-plus+.31)/1.32)
            trace(c,pt(1180,901),pt(1260,901),STAR,(t-plus-.71)/1.24)
        k1=active*fade(t,recip-.12,recip+.21)
        if k1:
            eq(c,rhs,(584,829),60,k1)
            eq(c,r"=4-4\times\frac{4}{5}",(956,829),57,k1*fade(t,recip+1.08,recip+1.62))
            eq(c,"=4-"+ratio(END_TERM),(1325,829),57,k1*fade(t,divide-.61,divide-.15),color=STAR)
            trace(c,pt(613,892),pt(716,892),LILAC,(t-recip+.21)/1.9)
            trace(c,pt(1047,892),pt(1120,892),LILAC,(t-recip-1.42)/1.77)
    eq(c,area+"=4-"+ratio(END_TERM)+"="+ratio(EXACT),(960,829),57,b.f(12,.44,-.54)*(1-b.f(13,.37,-.98)))
    eq(c,"1-"+ratio(EXACT)+"="+ratio(EXCESS),(960,829),60,b.f(13,.47,-.59)*(1-b.f(14,.41,-.5)))
    stage(r"U_A-U_B=\frac{W_{AB}}{q}\approx\sum_i E(x_i)\Delta x",14,18)
    if b.f(10) and not b.f(12):
        seq=span(b.t,b.m[10]+.51,b.m[12],1.02)
        path(c,region(1,1.25),STAR,.98*seq,3.32,True)
        for j,pos in enumerate([end,foot]):
            spotlight(c,pos+[0,44],53,EDGE if j==0 else STAR,(b.t-b.m[11]+.28-1.18*j)/1.72)
    eq(c,r"U_A-U_B=\frac{W_{AB}}{q}=\int_A^B\vec E\cdot d\vec l",(960,830),58,1,b.f(18,1.79),link)
    trace(c,foot,pt(1130,gy),JADE,(b.t-b.m[19])/3.14)
    if hide:
        c.pop_group_to_source()
        c.paint_with_alpha(1-hide)


def potential(s,c,b):
    # 以 v14 的横轴为唯一距离刻度。红点、下限、场强和电位在每一帧都取同一个横坐标。
    t=b.t;split=b.f(8,1.87,-.58)
    gone=fade(t,b.dur-2.38,b.dur-.13)
    top=258-54*split+54*gone
    gy=614-104*split+104*gone
    unit=50-11*split;low=774
    def x(u):return 343+218*u
    def ep(u):return pt(x(u),gy-unit*4/(u*u))
    def up(u):return pt(x(u),low-44*4/u)
    def area(l,r):return [(x(l),gy)]+[ep(u) for u in np.linspace(l,r,121)]+[(x(r),gy)]
    right=(1655-343)/218
    back=b.f(10,2.47,-2.68)
    base=1+b.f(6,1.97,-2.38)+2*b.f(7,1.95,-2.28)-3*back+3*gone
    small=b.f(11,1.59,-.14);close=b.f(13,3.1,.13)
    dx=.5*small*(1-close)
    r=base+dx
    s.cam(343,top,218)
    s.charge(O,.19,Q);s.aura(size=.7,a=.35);s.ray(O,(right+.15)*X,.82,1.4)
    s.charge(X*r,.077,Q)
    s.vec(X*(r+.082),X*(r+.082+unit*4/218/r**2),E,1-gone,3.6)
    s.paint(c)
    P=pt(x(r),top);foot=pt(x(r),gy)
    eq(c,"Q",(343,top-74),45)
    eq(c,"q",P+[0,-54],37,1-gone)
    eq(c,r"\vec E",P+[46+unit*4/r**2,-44],41,1-gone)
    board(c,212,349-48*split+48*gone,1496,345-101*split+101*gone,1)
    guide(c,P+[0,17],foot,LILAC,1)
    line(c,(343,gy),(1655,gy),R,1,2.6)
    arrow(c,(343,gy),(343,gy-231+46*split),NOTE,1-gone,2.4,14)
    eq(c,'E',(277,gy-211+50*split),40,1-gone)
    eq(c,'x',(1678,gy+11),33,1-gone,color=LILAC)
    path(c,[ep(q0) for q0 in np.linspace(1,right,180)],E,1-gone,3.6)
    face(c,area(r,right),JADE,.42*(1-gone))
    line(c,ep(r),foot,EDGE,1-gone,3.2)
    shine(c,ep(r),E,1-gone,5)
    txt(c,"→ ∞",(1584,gy-53),30,EDGE,(1-split))
    known=b.f(3,1.08,-.28)
    eq(c,r"E(x)=\frac{kQ}{x^2}",(1268,413),50,1-fade(known,0,.48))
    eq(c,r"E(x)=\frac{4}{x^2}",(1268+180*split,413-23*split),47,fade(known,.48,1)*(1-gone))
    for j in (1,2,4):
        guide(c,(x(j),top+25),(x(j),gy),LILAC,.29*(1-gone))
        eq(c,str(j),(x(j),top+70),35,1,color=LILAC)
        shine(c,(x(j),top),LILAC,.67,4)
        eq(c,str(j),(x(j),gy+42),35,1-split,color=LILAC)
    # 01 只作引用。先给出不含物理常量的积分，再把电荷和比例常数乘回去。
    link={"Q":pt(343,top),"∫":ep(1.6),"r":foot,"x":ep(1.4),"U":ep(r)}
    def term(tex,j,k):
        if not b.f(k,.48,-.5):eq(c,tex,(960,820),57,1-b.f(k,.48,-.5),b.f(j,1.72),link)
    term(r"U(r)=kQ\int_r^\infty\frac{1}{x^2}\,dx",0,1)
    if b.m[1]-.36<t<b.m[2]:
        read=b.f(1,.55,-.23)*(1-b.f(2,.48,-.5))
        eq(c,r"\int_r^\infty\frac{dx}{x^2}=\left[-\frac{1}{x}\right]_r^\infty",(706,820),59,read)
        endpoints=read*b.f(1,.57,1.21)
        eq(c,r"=0",(961,820),59,endpoints,color=EDGE)
        hop=b.offset(1,1)
        eq(c,r"-\left(-\frac{1}{r}\right)",(1099,820),60,endpoints*(.56+.44*b.f(1,.58,hop-.08)))
        eq(c,r"=\frac{1}{r}",(1258,820),61,read*b.f(1,.58,hop+1.6),color=STAR)
        spotlight(c,pt(1584,gy-53),74,EDGE,(t-b.m[1]) / 2.93)
        trace(c,foot,ep(r),LILAC,(t-b.m[1]-hop+.1)/2.17)
    term(r"U(r)=kQ\times\frac{1}{r}=\frac{kQ}{r}",2,3)
    eq(c,r"kQ=4\qquad U(r)=\frac{4}{r}",(960,831),55,1-b.f(8,.58,-1.16),b.f(3,1.7),link)
    trace(c,pt(x(1),gy),pt(1655,gy),JADE,b.sweep(0))
    trace(c,ep(1),foot,E,b.sweep(1))
    spotlight(c,pt(343,top),86,Q,b.sweep(2))
    spotlight(c,pt(x(2),top),74,LILAC,b.sweep(5,1.15))
    spotlight(c,pt(x(4),top),74,LILAC,(t-b.m[6]-b.offset(6,1))/2.11)
    both=split*(1-gone)
    if both:
        board(c,212,564,1496,254,both)
        arrow(c,(343,low),(343,585),NOTE,both,2.4,14)
        eq(c,"U",(277,615),42,both,color=EDGE)
        eq(c,"x",(1678,low+10),33,both,color=LILAC)
        line(c,(343,low),(1655,low),LILAC,.91*both,2.4)
        for j in (1,2,4):
            guide(c,pt(x(j),gy),pt(x(j),low),LILAC,.37*both)
            eq(c,str(j),(x(j),low+28),28,both,color=LILAC)
        draw=b.f(9,2.79,.23)
        if draw:
            path(c,[up(u) for u in np.linspace(1,1+(right-1)*draw,164)],EDGE,both,3.6)
            shine(c,up(1+(right-1)*draw),EDGE,both*(1-draw),6)
            eq(c,r"U(x)=\frac{4}{x}",(1448,642),46,draw*both)
    for j,(q0,i) in enumerate([(1,4),(2,6),(4,7)]):
        f=b.f(i,.67,-.70 if j==0 else -.56)
        if not f:continue
        # 从面积里收起一条读数，落在相同横坐标的电位图上。
        flight=b.f(8,1.61,.65*j)
        origin=pt(x(q0),722)
        pc=mix(origin,up(q0),flight)
        if not flight:
            trace(c,ep(q0),origin-pt(0,28),JADE,f)
            line(c,(x(q0),gy+65),origin-pt(0,27),JADE,f*.67,2.1)
        shine(c,pc,EDGE,flight*(1-gone),6)
        eq(c,f"U={4//q0}",pc+[0,-37*flight],40,f*(1-b.f(10,.72,-.64)),color=STAR)
    if b.f(10):
        short=1-fade(t,b.dur-2.99,b.dur-2.39);left=pt(x(1),gy)
        avg=4/(1+dx)
        spotlight(c,ep(1),56,E,(t-b.m[10])/2.53)
        trace(c,ep(1),up(1),LILAC,(t-b.m[10]-1.22)/3.10)
        q1=ep(1);q2=up(1)
        shine(c,up(r),EDGE,short,6)
        guide(c,foot,up(r),LILAC,short)
        if dx>0:
            face(c,area(1,r),Q,.70)
            guide(c,q2,pt(x(r),q2[1]),STAR,small)
            arrow(c,(x(r),q2[1]),up(r),Q,small,3.2,12)
            line(c,left,foot,STAR,1,6)
        mean=b.f(12,1.75,.44)
        take=pt(x(1),gy-unit*avg)
        if mean:
            ring=[left,take,(x(r),take[1]),foot]
            path(c,ring,STAR,mean*short,2.6,True)
            shine(c,take,STAR,mean*short,5)
            guide(c,take,(376,take[1]),STAR,.77*mean*short)
            trace(c,foot,left,STAR,b.sweep(12))
            # 相同宽度下用等面积矩形的高度给出平均值；下方割线同步趋向切线。
            line(c,q2,pt(x(1.74),q2[1]+.74*avg*44),STAR,mean*short,3)
            guide(c,q1,q2,STAR,.53*mean*short)
            line(c,pt(x(1),q2[1]),pt(x(1.74),q2[1]),STAR,.76*mean*short,2)
            guide(c,pt(x(1.74),q2[1]),pt(x(1.74),q2[1]+.74*avg*44),STAR,.72*mean*short)
        note=b.f(11,.94)*(1-b.f(14,.45))*short
        eq(c,r"\Delta r",pt(x(1+dx*.5),gy+29),30,note*(1-close),color=STAR)
        eq(c,r"\Delta U",pt(x(r)+66,q2[1]+30),33,small*note*(1-close),color=Q)
        eq(c,r"r",pt(x(1)-23,gy+22),31,short*b.f(10),color=LILAC)
        txt(c,"少掉的面积",(921,368),27,Q,note*(1-close))
        guide(c,(830,377),mix(q1,ep(r),.5)+[0,23],Q,note*.85*(1-close))
        txt(c,"等面积矩形的高",(934,445),26,STAR,mean*note)
        guide(c,(824,441),take+[109*dx,0],STAR,mean*note*.83)
        txt(c,"切线斜率",(930,674),27,STAR,close*short)
        guide(c,pt(863,674),pt(x(1.67),q2[1]+.67*avg*44),STAR,.57*close*short)
        trace(c,q1,q2,STAR,b.sweep(14))
        for i,k,tex in [(11,12,r"\Delta U=-\int_r^{r+\Delta r}E(x)\,dx"),
                        (12,13,r"-\frac{\Delta U}{\Delta r}=\frac{\int_r^{r+\Delta r} E(x)\,dx}{\Delta r}"),
                        (13,14,r"-\frac{\Delta U}{\Delta r}\longrightarrow E(r)")]:
            eq(c,tex,(960,885),45,1-b.f(k,.43,-.45),b.f(i,1.68),{"U":up(r),"r":foot,"E":take})
        eq(c,r"\frac{dU}{dr}=-E_r",(960,879),53,short,b.f(14,1.77),{"U":q2,"E":q1})


def direction(s,c,b):
    # 承接 P 点的局部场。先量电位差的符号，再用任意方向的投影证明矢量式。
    t=b.t;unfold=fade(t,0,1.84)
    walk=b.f(1,2.15,.04);toward=b.f(5,1.86,-.2)
    initial=1-b.f(6,.85,-.95)
    flip=(b.f(9,1.74,.72)+b.f(10,1.12,-1.17)+2*b.f(11,1.46,.13))/4
    test=b.f(6,1.57,.2)*(1-b.f(9,1.17,-1.30))
    phi=pi*.25+pi*.5*b.f(7,2.42)+.75*pi*b.f(7,2.83,2.67)+.5*pi*b.f(8,1.81,.55)
    s.cam(674-96*unfold,365+118*unfold,59+26*unfold,openq=1)
    s.aura(size=3.81,a=.29,n=18)
    s.charge(O,.354,Q)
    for j in [1,2,4]:s.shell(O,ONES*j,STEEL,1.15 if j==2 else .91)
    P=2*X;H=P+1.26*X;G=P-1.26*X
    def unit(a):return cos(a)*X+sin(a)*Y
    # 浅色虚点量的是步长。做正功的红色试探电荷只向外移动，绝不反向复位。
    step=walk*(1-toward)
    s.charge(P+walk*X,.137*(1-b.f(5,.53,-.73)),Q)
    s.ball(P,.058,STAR,.94*walk)
    if step:s.ball(P+step*X,.062,SKY,.85*b.f(5,.53,-.73))
    s.vec(P,H,E,1-.68*b.f(9),3.96)
    s.vec(P,G,GRAD,b.f(6,1.42,.38),4.18)
    if step:s.vec(P+.55*Y,P+.55*Y+step*X,JADE,1,4)
    if test:s.vec(P,P+1.92*unit(phi),JADE,test,4.24)
    if flip:s.vec(P,P+1.26*unit(pi*flip),E,1,5.36)
    s.paint(c)
    p,h,g=map(s.project,(P,H,G))
    a=unfold*(1-b.f(1,.51,-.87))
    eq(c,r"\vec E_A" if initial>.01 else r"\vec E",h+[48,-20],40,1-.61*flip)
    eq(c,r"\nabla U",g+[-7,62],42,b.f(6,1.17,.91),color=GRAD)
    txt(c,'固定测量点 P',(756,248),29,NOTE,a)
    guide(c,(741,270),p-[0,17],NOTE,.55*a)
    eq(c,r"U=\frac{4}{r}",(1325,441),64,a)
    for j in range(3):spotlight(c,s.project((4-j*1.45)*X),58,EDGE,(t-b.m[0]-j*1.14)/2.25)
    show=b.f(1,.62,-.48)*initial
    if show:
        eq(c,"A",p+[-22,51],33,show)
        eq(c,"B",p+[85*step+24,51],33,step*show)
        eq(c,r"+q",p+[85*walk+6,97],31,show*(1-b.f(5,.5,-.64)))
        board(c,1042,151,686,425,show)
        txt(c,'同一步的两端',(1387,201),28,NOTE,show)
        ya=266;yb=562-592/(2+step)
        for j,(col,y) in enumerate([(LILAC,ya),(SKY,yb)]):
            block(c,1155+364*j,562,102,562-y,col,.59*show,col)
            eq(c,["U_A","U_B"][j],(1206+364*j,y+49),44,show,color=MILK)
            guide(c,(1258,y),(1519,y),col,show*.78)
        sign=b.f(3,1.18,.75)
        col=STAR if sign<.5 else GRAD
        arrow(c,(1390,mix(yb,ya,sign)),(1390,mix(ya,yb,sign)),col,show,4.7,15)
        txt(c,"起点减终点" if sign<.5 else "终点减起点",(1390,478),29,col,show*b.f(2)*abs(2*sign-1))
        eq(c,r"W_{AB}>0",(597,768),55,show*(1-toward),b.f(1,1.3,1.10),{"W":h})
        eq(c,r"dW=q\,\vec E\cdot d\vec l",(569,768),51,show*toward,b.f(5,1.52),{"E":h,"l":p-[0,43]})
        link={"U":pt(1206,ya),"W":pt(567,768),"E":h,"l":p-[0,43]}
        eq(c,r"U_A-U_B=\frac{W_{AB}}{q}",(1388,696),54,1-b.f(3,.52,-.57),b.f(2,1.13),link)
        if b.f(3) and sign<1:
            k=b.f(3,1.37)
            for j,src in enumerate(("U_A","U_B")):
                eq(c,src,(1197+142*(k if not j else 1-k),696+56*(1-2*j)*sin(pi*k)),52,show,color=[LILAC,SKY][j])
            eq(c,"-",(1268,696),53,show)
        eq(c,r"\Delta U=U_B-U_A",(1388,691),51,1-b.f(4,.54,-.57),b.f(3,.94,1.94),link)
        eq(c,r"\Delta U=-\frac{W_{AB}}{q}",(1388,698),55,1-b.f(5,.56,-.58),b.f(4,1.58),link)
        eq(c,r"dU=-\vec E\cdot d\vec l",(1388,665),50,show,b.f(5,1.24),link)
        eq(c,r"\frac{dU}{dl}=-\vec E\cdot\hat l",(1388,805),56,show,b.f(5,1.44,1.86),link)
        trace(c,(1390,ya),(1390,yb),GRAD,(t-b.m[4]-1.3)/2.9)
    if test:
        vec=unit(phi)
        origin=s.project(P+1.92*vec)
        guide(c,s.project(P-1.85*vec),origin,EDGE,test*.6)
        shine(c,p,STAR,test,5)
        for row,(v0,col,src) in enumerate([(G-P,GRAD,r"\frac{dU}{dl}=\nabla U\cdot\hat l"),
                                             (H-P,E,r"\frac{dU}{dl}=-\vec E\cdot\hat l")]):
            y=240+233*row
            comp=float(v0@vec)
            foot=s.project(P+comp*vec);tip=s.project(P+v0)
            scale=comp/1.26*(-1 if row else 1)
            drop=b.f(6,1.52,1.89+.81*row)
            guide(c,tip,mix(tip,foot,drop),col,test*drop*.93)
            line(c,p,foot,col,test*drop,.2+4.7*drop)
            shine(c,foot,col,test*drop,4)
            start=pt(1397,y+95)
            link={"∇":g,"E":h,"l":origin,"U":p}
            eq(c,src,(1397,y),52,test,b.f(6,1.5,1.03) if not row else 1,link)
            line(c,start-[209,0],start+[209,0],NOTE,test*.66,2.6)
            for k in [-1,0,1]:line(c,start+[k*209,-8],start+[k*209,8],NOTE,test*.69,2)
            dest=start+[209*scale*drop,0]
            line(c,start,dest,col,test*drop,8)
            shine(c,dest,col,test*drop,6)
            for k,word in [(-1,"下降 −"),(1,"上升 +")]:
                txt(c,word,start+[k*289,0],27,NOTE,test)
            if 0<drop<1:shine(c,mix(foot,dest,drop),col,test*span(drop,0,1,.25),7)
        txt(c,"绿色箭头可取任意方向",(552,875),28,EDGE,test)
        eq(c,r"\nabla U\cdot\hat l=(-\vec E)\cdot\hat l",(1397,737),49,test,b.f(8,1.83),{"∇":g,"E":h,"l":origin})
        txt(c,"数学基础 01 · 各方向投影确定矢量",(1397,835),27,NOTE,test*b.f(8,.86,1.61))
    if b.f(9):
        live=1-b.f(12,.78,-.76)
        txt(c,"只转测量副本",(572,877),29,STAR,live*b.f(9))
        tip=s.project(P+1.26*unit(pi*flip))
        if flip:
            arc=[s.project(P+1.26*unit(z)) for z in np.linspace(0,pi*flip,83)]
            path(c,arc,STAR,.74*live,2.5);shine(c,tip,STAR,live,6)
        hold=fade(flip,.46,.5)*(1-fade(flip,.5,.54))
        if hold:
            eq(c,"90°",s.project(P+1.26*Y)+[0,-39],36,hold,color=STAR)
            path(c,[s.project(P+.66*unit(z)) for z in np.linspace(pi*.5,pi,37)],GRAD,.84*hold,2.4)
            txt(c,"还差 90°",(709,644),30,GRAD,hold)
        done=fade(flip,.92,1)
        halo(c,g,90,GRAD,.23*done*live)
        eq(c,r"-\vec E",g+[0,-59],42,done*live,color=E)
        eq(c,r"\nabla U=-\vec E",(1374,377),68,live*done)
        eq(c,r"\vec E=-\nabla U",(1374,397),82,b.f(12,1.53),1)
        trace(c,p,h,E,(b.t-b.m[12])/1.77)
        trace(c,p,g,GRAD,(b.t-b.m[12]-.99)/1.84)
        txt(c,"垂直等位面，指向电位降低最快的方向",(1374,532),30,STAR,b.f(13,1.08))
        if b.f(13):
            top=s.project(P+1.13*Y)
            arrow(c,p,top,JADE,b.f(13,1.02),3.35,14)
            path(c,[p+[17,0],p+[17,-17],p+[0,-17]],STAR,b.f(13),2.8)
            trace(c,p,h,E,(t-b.m[13]-1.5)/3.82)

def review(s,c,b):
    enter=fade(b.t,0,1.62);surface=b.f(1,2.13);walk=b.f(2,2.66);grad=b.f(3,2.12)
    r=2-.56*surface+.52*walk
    zoom=fade(b.t,.63,2.92)
    s.cam(578-21*enter,483-4*enter,85+108*zoom,-.3*sin(pi*enter),.13*sin(pi*enter),1-.57*sin(pi*enter))
    s.charge(O,.21,Q)
    s.aura(size=1.57,a=.74,n=30)
    for i in [1,2,4]:s.shell(O,ONES*i,STEEL,(1-fade(b.t,.0,.74))*.86)
    s.shell(O,1.44*ONES,STEEL,surface)
    s.shell(O,1.96*ONES,STEEL,walk*.69)
    s.charge(X*r,.077*(1-surface),Q)
    s.ball(X*r,.045,STAR,surface)
    s.vec(X*r,X*(r+1.62/r**2),E,1,4)
    s.vec(X*r,X*(r-1.62/r**2),GRAD,grad,4)
    if surface:
        for j in range(12):
            d=X*cos(j*pi/6)+Y*sin(j*pi/6)
            s.vec(d*1.44,d*1.83,E,b.f(1,1.20,.12*j)*(1-b.f(2)),2.26)
    s.paint(c)
    p=s.project(r*X);a=s.project(1.44*X)
    guide(c,p,p+[0,115],LILAC,walk)
    line(c,a+[0,115],p+[0,115],LILAC,walk,4.5)
    shine(c,p+[0,115],LILAC,walk,5.5)
    trace(c,p,s.project((r-1.62/r**2)*X),GRAD,(b.t-b.m[3]-.59)/2.08)
    trace(c,p,s.project((r+1.62/r**2)*X),E,(b.t-b.m[3]-2.51)/2.09)
    # 同一测量点转向面通量、路径功和反向梯度，保留 v14 的四行回顾。
    for j,(src,label,col) in enumerate([(r"\vec E=\frac{\vec F}{q}","单位电荷受力",E),
             (r"\oiint_S\vec E\cdot d\vec S=\frac{Q_{\rm in}}{\varepsilon_0}","穿出减穿入",PHI),
             (r"U_A-U_B=\int_A^B\vec E\cdot d\vec l","沿途累加电位降",EDGE),
             (r"\vec E=-\nabla U","电位下降最快的方向",GRAD)]):
        y=170+206*j
        a0=b.f(j,1.21,.52)
        txt(c,label,(1325,y),28,NOTE,a0)
        eq(c,src,(1325,y+89),52,a0,a0,{"E":p,"Q":s.center,"U":p+[0,115]})
        if a0>.92:halo(c,(1325,y+86),162,col,.14*b.pulse(j))



def reverse(s,c,b):
    # 迁移题沿用原来的测量点与同一把距离尺。Q 表示正的电荷量，负场源记作 -Q。
    t=b.t;enter=fade(t,0,1.4)
    swap=b.f(1,1.13,-.15)
    neg=swap>.5
    pull=b.f(1,1.29,1.34)
    field=b.f(2,1.29,-.42)
    shell=b.f(3,1.18,-.57)
    meter=b.f(5,1.19,-1.24)
    away,dot_start,combine,read=(b.offset(5,n) for n in range(1,5))
    show=b.f(5,.78,away)
    scan=b.f(5,2.67,away+1.21)
    depart=b.f(5,.53,read-2.02)
    proof=show*(1-depart)
    sgn=b.f(5,.61,dot_start-.32)
    total=b.f(5,.58,combine-.31)
    walk=b.f(6,2.33,.23)
    done=fade(t,b.dur-1.47,b.dur-.1)
    r=2-walk
    zoom=85+60*enter-60*done
    s.cam(578,483,zoom,-.24*sin(pi*enter),.16*sin(pi*enter),1-.64*sin(pi*enter),openq=1-shell+meter)
    for j in [1,2,4]:
        a=.91*((1-fade(enter,0,.115))+fade(done,.885,1)) if j==4 else (1-enter+done)*.91
        if j==1:a+=.83*meter*(1-done)
        if j==2:a+=(enter-done)*(.81+.25*(shell-meter))
        s.shell(O,ONES*j,STEEL,a)
    life=1-done
    size=.354-.14*enter
    s.charge(O,size*abs(2*swap-1)*(1-fade(done,.22,.53)),'71B5F4' if neg else Q)
    s.charge(O,.21*fade(done,.53,.94),Q)
    P=X*r
    lamp=enter*(1-field)
    s.charge(P,.09*lamp,Q)
    s.ball(P,.045,STAR,field*life)
    s.vec(P,P+X*(1.26-.57*enter),E,1-fade(swap,.02,.45),4.16)
    s.vec(P,P-.69*X,STAR,pull*(1-field),5.8)
    s.vec(P,P-.69*X,E,field*(1-meter),4.16)
    marker=P+1.68*X*scan
    field_end=marker-X*(.87*(2/(2+1.68*scan))**2)
    if proof:
        s.ray(P,4.2*X,.22*proof,1.07)
        s.vec(marker,field_end,E,proof,4.36)
        s.vec(marker,marker+.62*X,EDGE,proof,5.1)
        s.ball(marker,.044,STAR,proof)
    see_field=b.f(5,.66,read-.88)*life
    if meter:s.vec(P,P-.79*X/r**2,E,see_field,4.26)
    s.vec(2*X,2.84*X,JADE,shell*(1-meter),3.59)
    # 相同球面沿不同方向取样。所有场强箭头都由球面指向负电荷。
    dirs=[norm(X*cos(k*pi/6)+Y*sin(k*pi/6)+Z*.64*sin(k*pi/3)) for k in range(1,12)]
    for j,d in enumerate(dirs):
        u=b.f(4,.61,-.32+j*.136)*(1-meter)
        if u:
            s.vec(2*d,1.31*d,E,u*(1 if d[2]>=0 else .46),3.45)
            s.ball(2*d,.031,STAR,u)
    s.paint(c)
    o=s.project(O);p=s.project(P);g=s.project(2.84*X);h=s.project(P-.69*X)
    eq(c,"-Q" if neg else "+Q",o+[0,-72],41,abs(2*swap-1)*enter*life,color=SKY if neg else Q)
    eq(c,"+q",p+[0,-50],34,lamp)
    eq(c,"P",p+[0,50],36,field*life)
    eq(c,r"\vec E",s.project(P+.69*X)+[36,-33],38,enter*(1-swap))
    eq(c,r"\vec F",h+[4,-48],41,pull*(1-fade(field,.08,.45)),color=STAR)
    eq(c,r"\vec E",h+[7,-48],41,fade(field,.49,.96)*(1-meter))
    eq(c,r"\hat n",g+[-4,-44],42,shell*(1-meter),color=JADE)
    ref={"E":h,"F":h,"Q":o,"q":p,"r":p+[0,110],"Φ":p}
    spotlight(c,o,100,Q,(t-b.m[0]-.87)/2.91)
    spotlight(c,p,76,STAR,(t-b.m[0]-2.65)/2.57)
    trace(c,p,h,STAR,(t-b.m[1]-1.21)/2.29)
    eq(c,r"\vec E=\frac{\vec F}{q}",(1407,360),63,(1-shell),b.f(1,1.92,1.36),ref)
    eq(c,r"|\vec E(2)|=\frac{4}{2^2}=1",(1407,562),57,1-shell,b.f(2,1.94),ref)
    txt(c,"正试探电荷",(1407,234),29,NOTE,b.f(1)*(1-shell))
    trace(c,p,g,JADE,(t-b.m[3]-.19)/2.12)
    trace(c,p,h,E,(t-b.m[3]-1.87)/1.94)
    screen=shell*(1-fade(meter,0,.72))
    for k,txt0 in enumerate(['外法线朝外','电场朝内']):
        txt(c,txt0,(1388,257+74*k),32,[JADE,E][k],screen*b.f(3,.86,k*.92))
    eq(c,r"\vec E\cdot\hat n<0",(1388,453),53,screen,b.f(4,1.16,-.34),ref)
    eq(c,r"\Phi=\frac{-Q}{\varepsilon_0}",(1388,595),56,screen,b.f(4,1.54,.39),ref)
    m.value(c,(1388,759),"总通量","−1",PHI,screen*b.f(4,.69,1.44))
    if meter:
        a=meter*(1-fade(done,0,.33))
        y=834
        line(c,(o[0],y),(o[0]+zoom*2.27,y),R,a,3.2)
        for i in [0,1,2]:
            xy=pt(o[0]+zoom*i,y)
            line(c,xy-[0,9],xy+[0,9],LILAC,a,2.6)
            if i:eq(c,str(i),xy+[0,43],40,a,color=LILAC)
        guide(c,p+[0,79],(p[0],y),LILAC,a)
        shine(c,(p[0],y),STAR,a,6)
        eq(c,r"U(\infty)=0",(1414,178),42,fade(a,.74,1))
        asking=fade(a,.74,1)*(1-fade(show,0,.65))
        eq(c,r"U(P)\;?",(1414,398),61,asking,color=STAR)
        spotlight(c,pt(1414,398),128,STAR,(t-b.rows[6][1])/3.35)
        trace(c,pt(o[0]+zoom*2,y),pt(o[0]+zoom,y),LILAC,(t-b.m[5]-2.18)/2.34)
        if proof:
            mark=s.project(marker)
            eq(c,r"\vec E",mix(mark,s.project(field_end),.5)+[-11,-54],41,proof)
            eq(c,r"d\vec l",mark+[52,-54],42,proof,color=EDGE)
            eq(c,r"\infty",s.project(4.58*X)+[16,-1],45,proof)
            txt(c,'朝外走，电场朝里',(1440,329),32,NOTE,proof)
            eq(c,r"\vec E\cdot d\vec l<0",(1440,473),63,proof*sgn)
            eq(c,r"U(P)=\int_P^\infty\vec E\cdot d\vec l<0",(1440,647),54,proof*total)
            trace(c,pt(1315,529),pt(1565,529),STAR,(t-b.m[5]-dot_start)/1.82)
            trace(c,pt(1321,722),pt(1670,722),EDGE,(t-b.m[5]-combine)/2.05)
        eq(c,r"U(r)=-\frac{4}{r}",(1414,300),53,a*b.f(5,.55,read-1.46))
        # 柱高取同一零点以下的带符号电位，随半径连续变化，不给小数读数。
        top=427;bot=top+348/r
        u=b.f(5,.83,read-.94)*a
        line(c,(1125,top),(1687,top),NOTE,u,2.59)
        eq(c,"0",(1080,top),36,u,color=NOTE)
        x0=1510-266*walk
        block(c,1440,top+174,140,174,SKY,.22*u*walk,SKY)
        block(c,x0-70,bot,140,bot-top,JADE,.56*u,EDGE)
        for j in [0,1]:
            f=(u if j==0 else u*fade(walk,.9,1))
            eq(c,["r=2","r=1"][j],(1510-266*j,top-38),35,f,color=LILAC)
            eq(c,["-2","-4"][j],(1510-266*j,top+226+174*j),43,f,color=STAR)
        guide(c,(1317,top+174),(1440,top+174),NOTE,u*walk)
        arrow(c,(1380,top+174),(1380,bot),GRAD,u*walk,3.32,16)
        trace(c,(1380,top+174),(1380,bot),GRAD,(t-b.m[6]-b.offset(6,1))/2.17)
        spotlight(c,pt(1510,top+226),68,LILAC,(t-b.m[5]-read-.11)/2.39)
        k=s.project(P-.79*X/r**2)
        eq(c,r"\vec E",mix(k,p,.5)+[0,-45],38,see_field)
        trace(c,p,k,E,(t-b.m[7]-.35)/2.68)
        eq(c,r"\vec E=-\nabla U",(542,145),50,a,b.f(7,1.43),{"E":p,"U":pt(1244,bot)})



def routes(s,c,b):
    # 同一条半径从面积图回到球心，直、弯两条路径在距离相同时同步取样。
    t=b.t
    enter=b.f(20,1.87)
    leave=fade(t,b.dur-2.92,b.dur-.76)
    u=enter-leave
    s.cam(432+86*u,239+284*u,349-90*u,-.39*sin(pi*u),.17*sin(pi*u),1-.84*sin(pi*u))
    s.charge(O,.145,Q);s.aura(size=.7,a=.35)
    s.ray(O,(2.90-.66*u)*X,1-.69*u,1.4)
    s.charge(2*X,.064*(1-u),Q)
    def radial(a):return X*cos(a)+Y*sin(a)
    def bend(r):return .74*sin(pi*(r-1))
    def place(r):return radial(bend(r))*r
    A=X;B=2*X
    reach=b.f(21,2.76,.12)
    match=b.f(25,1.84,.29)
    finish=b.f(26,3.01,-.46)
    inside=b.f(28,1.94,.05)
    outside=b.f(28,2.12,b.offset(28,1)+.08)
    line_r=1+.25*reach+.75*finish
    r=line_r-2/3*(inside-outside)
    P=place(r) if not inside else r*X
    n=P/r
    spot=reach*(1-b.f(26,.66,-1.57))
    lifted=b.f(23,.92,-.37)
    glass=b.f(23,1.05,.21)
    on=b.f(20,1.59,.68)*(1-leave)
    # 由同一根线弯出第二条路径，而后才放出测量副本。
    spine=[z*radial(bend(z)*on) for z in np.linspace(1,2,79)]
    s.rod(A,B,2/s.zoom,SKY,.91*u)
    for x,y in zip(spine,spine[1:]):s.rod(x,y,2/s.zoom,EDGE,.95*on)
    s.ball(A,.031,SKY,u);s.ball(B,.033,SKY,u)
    s.shell(O,ONES*1.25,STEEL,(.86-.62*lifted)*spot)
    s.shell(O,ONES*1.44,STEEL,.31*spot*b.f(25,.76,-.86))
    # 径向分量取自弯路的真实切向量 n + r·β′(r) t。
    scale=.19
    foot=P+scale*n
    unit=radial(bend(r)+pi/2)
    tip=foot+scale*r*.74*pi*cos(pi*(r-1))*unit
    for h,col in [(line_r*X,SKY),(P,EDGE)]:
        s.ball(h,.045,col,b.f(21,.64,-.35)*(1-leave))
        l=np.linalg.norm(h)
        s.vec(h,h+.86*h/l**3,E,b.f(22,1.38,-.69)*(1-b.f(26,.76,-.88)),3.58)
    drop=b.f(23,1.33,1.01)
    if spot and lifted:
        s.vec(P,mix(P,tip,lifted),EDGE,lifted*spot,3.7)
    if inside:
        s.vec(P,P+.84*X/r**2,E,b.f(28,.66,-.53)*(1-b.f(29,.65,-.67)),3.63)
    s.paint(c)
    o,a,z,p,h,f,k=map(s.project,(O,A,B,P,line_r*X,foot,tip))
    eq(c,"Q",o+[0,-83],44,u)
    eq(c,"A",a+[-17,54],37,u)
    eq(c,"B",z+[6,54],37,u)
    eq(c,r"kQ=4",o+[-168,10],36,u,color=STAR)
    lbl=b.f(20,.92,1.75)*(1-b.f(21,.62,-.62))
    txt(c,"同一对端点",(1427,389),37,NOTE,lbl)
    txt(c,"直路",(1325,511),34,SKY,lbl)
    txt(c,"弯路",(1529,511),34,EDGE,lbl)
    for j,v0 in enumerate([a,z]):spotlight(c,v0,72,STAR,(t-b.m[20]-1.75-j*1.72)/2.31)
    sweep=(b.f(21,.43)*(1-b.f(22,1.23))+b.f(26,.62,-.44)*(1-finish))
    if sweep:
        arc=[s.project(r*radial(q)) for q in np.linspace(0,bend(r),35)]
        path(c,arc,LILAC,.84*sweep,2.14)
        guide(c,o,h,LILAC,.69*sweep)
        guide(c,o,p,LILAC,.69*sweep)
    if spot:
        guide(c,o,p,LILAC,.79*spot);guide(c,o,h,LILAC,.79*spot)
        light=spot*b.f(22,.73)
        for j,q0 in enumerate([h,p]):
            end=o+(q0-o)*(1+.86/1.25**3)
            trace(c,q0,end,E,(t-b.m[22]-.85*j)/1.93)
            eq(c,"r",mix(o,q0,.59)+[0,35 if not j else -32],34,spot,color=LILAC)
        eq(c,r"E=\frac{4}{r^2}",(1425,283-116*lifted),54,light,b.f(22,1.23),{"r":mix(o,p,.6),"E":p})
        if lifted:
            # 放大窗沿真实微元的两端移入。以同一个放大倍数复制位移和两个分量。
            center=mix((p+k)/2,pt(1425,428),glass)
            zoom=1+1.45*glass
            m0,m1,m2=[center+zoom*(v0-(p+k)/2) for v0 in (p,f,k)]
            alpha=spot*glass
            glow=fade(glass,.72,1)*spot
            guide(c,(p+k)/2,center,EDGE,.52*alpha)
            c.arc(*center,80+118*glass,0,TAU)
            ink(c,'101C31',.94*alpha);c.fill_preserve()
            ink(c,SKY,.74*alpha);c.set_line_width(2.3);c.stroke()
            face(c,[m0,m1,m2],JADE,alpha*drop*.11)
            arrow(c,m0,m2,EDGE,alpha,5,18)
            arrow(c,m0,mix(m0,m1,drop),STAR,alpha*drop,6,16)
            arrow(c,m1,mix(m1,m2,drop),LILAC,alpha*drop,4.8,17)
            u1=norm(m0-m1)*19;u2=norm(m2-m1)*19
            path(c,[m1+u1,m1+u1+u2,m1+u2],MILK,glow*drop,3.1)
            eq(c,r"d\vec l",mix(m0,m2,.53)+[-54,0],43,glow,color=EDGE)
            eq(c,r"dr",mix(m0,m1,.46)+[36,30],42,glow*drop,color=STAR)
            txt(c,'切向',mix(m1,m2,.56)+[40,-31],28,LILAC,glow*drop)
            txt(c,'同一小步 · 等比放大',(1425,668),27,NOTE,glow)
            trace(c,m1,m2,LILAC,(t-b.m[24]+.13)/2.24)
            trace(c,m0,m1,STAR,(t-b.m[25]-.11)/2.31)
            eq(c,r"d\vec l",mix(p,k,.63)+[-43,0],38,spot*lifted,color=EDGE)
            guide(c,k,mix(k,f,drop),NOTE,spot*drop)
            line(c,p,mix(p,f,drop),STAR,drop*spot,6.4)
            shine(c,f,STAR,drop*spot,4.9)
            dn=norm(p-f)*13;dt=norm(k-f)*13
            path(c,[f+dn,f+dn+dt,f+dt],STAR,drop*spot,2.1)
            eq(c,"dr",mix(p,f,.45)+[22,29],37,spot*drop,color=STAR)
            trace(c,k,f,EDGE,(t-b.m[24]-.06)/2.57)
            spotlight(c,f,65,STAR,(t-b.m[24]-1.93)/2.1)
            # 在同一球面上滑动，不平移到一个脱离模型的参考图上。
            q=1.25*radial(bend(1.25)*(1-match))
            q0,q1=map(s.project,(q,q*1.44/1.25))
            line(c,q0,q1,STAR,spot*match,6.4)
            shine(c,q0,STAR,spot*match,4.7)
            eq(c,"dr",mix(q0,q1,.5)+[3,45],36,spot*fade(match,.88,1),color=STAR)
            eq(c,r"\vec E\cdot d\vec l=E\,dr",(1425,757),55,spot*b.f(24,.65,1.52))
            txt(c,"切向分量与场垂直，做功为零",(1425,847),27,LILAC,spot*b.f(24,.45,.67)*(1-b.f(25,.4,-.54)))
            txt(c,"相同场强 × 相同径向厚度",(1425,847),28,STAR,match*spot)
    first=b.f(26,.73,-.81)*(1-leave)
    if first:
        board(c,1190,171,528,497,first)
        txt(c,"沿途累积的电位降",(1454,228),29,NOTE,first)
        yy=551
        for j,(x0,rad,col,word) in enumerate([(1327,line_r,SKY,'直路'),(1579,r,EDGE,'弯路')]):
            top=yy-120*(4-4/rad)
            block(c,x0-67,yy,134,yy-top,col,first*.59,col)
            line(c,(x0-72,top),(x0+72,top),col,first,3.13)
            txt(c,word,(x0,608),29,col,first)
        guide(c,(1395,yy-120*(4-4/line_r)),(1656,yy-120*(4-4/line_r)),STAR,first*.64)
        eq(c,"=",(1454,423),59,first*(1-fade(inside,0,.08)+b.f(29,.78,-.19)),color=STAR)
        trace(c,z,a,STAR,(t-b.m[27]-.6)/2.62)
        if inside:
            back=(4/3)*X
            start=s.project(B);end=s.project(back)
            # 这里故意把负功展示出来。反向走同一段，投影的符号变，大小不变。
            for j,(x0,x1,col,d) in enumerate([(start,end,Q,inside),(end,start,EDGE,outside)]):
                off=pt(0,94+49*j)
                arrow(c,x0+off,mix(x0,x1,d)+off,col,first*d,4.26,16)
                eq(c,["-","+"][j],start+off+[45,0],40,first*d,color=col)
            stock=first*(1-b.f(29,.46,-.59))
            arrow(c,(1460,311),(1460,311+120*inside),Q,stock*inside,3.1,14)
            arrow(c,(1491,431),(1491,431-120*outside),EDGE,stock*outside,3.1,14)
            eq(c,r"-\frac{W}{q}+\frac{W}{q}=0",(1454,765),54,stock,b.f(28,1.51,b.offset(28,1)+.93),{"W":end})
        aa=b.f(29,1.71)*first
        eq(c,r"U_A-U_B=\int_A^B\vec E\cdot d\vec l",(953,843),60,first,b.f(29,1.89),{"A":a,"B":z,"E":p,"l":z})
        if aa:
            times=(t-b.m[29]-1.33)/2.7
            if 0<times<1:
                for q,col in [(X*(1+times),SKY),(place(1+times),EDGE)]:
                    shine(c,s.project(q),col,aa,5.6)

