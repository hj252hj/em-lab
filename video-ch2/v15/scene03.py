"""03 电介质。板间统一取向为上正下负。矢量与测量副本均从真实位置投影。"""
from studio15 import *

POL=GRAD
DISP=EDGE
NEG='62B7F2'
v.CODES.update({'P':POL,'p':POL,'D':DISP,'σ':LILAC,'χ':POL,'C':SKY,'ℓ':LILAC,'d':LILAC})
def focus(c,b,i,p,r,col,delay=0):
    spotlight(c,p,r,col,(b.t-b.ends[i]-delay)/max(.2,b.m[i+1]-b.ends[i]-delay))

def scale_mark(c,p,q,col,a=1,w=2.5):
    if a<.001:return
    vec=q-p
    tick=pt(-vec[1],vec[0])*9/max(1,np.linalg.norm(vec))
    line(c,p,q,col,a,w)
    for xy in [p,q]:line(c,xy-tick,xy+tick,col,a,w)

def rim(c,p,r,col=SKY,a=1,w=2):
    if a<=0:return
    c.arc(*p,r,0,TAU);ink(c,col,a);c.set_line_width(w);c.stroke()

def slab(s,c,center,x,y,z,a=1,col=SKY,solid=False,axes=(X,Y,Z)):
    # 三个半轴随模型转动。背面的边先画，金属板用不透明的拉丝高光。
    if a<=.001:return
    d=[x*axes[0],y*axes[1],z*axes[2]]
    for front in (False,True):
        if not front and solid:continue
        for j in range(3):
            u=d[(j+1)%3];v0=d[(j+2)%3]
            sg=1 if axes[j]@s.view[2]>=0 else -1
            k=sg if front else -sg
            p=center+d[j]*k
            poly=[s.project(p+f*u+g0*v0) for f,g0 in ((-1,-1),(1,-1),(1,1),(-1,1))]
            if solid:
                lo=np.min(poly,axis=0);hi=np.max(poly,axis=0)
                grad=cairo.LinearGradient(*lo,*hi)
                for x0,val in [(0,.38),(.28,.70),(.36,.87),(.65,.48),(1,.30)]:
                    l=val*(.69,1,.81)[j]
                    grad.add_color_stop_rgba(x0,l,l*.9,l*.77,a)
                c.move_to(*poly[0])
                for pp in poly[1:]:c.line_to(*pp)
                c.close_path();c.set_source(grad);c.fill()
                path(c,poly,col,.78*a,1.6,True)
            else:
                if front:
                    face(c,poly,STEEL if col==SKY else col,(.16,.15,.09)[j]*a)
                    path(c,poly,col,.69*a,2,True)
                else:path(c,poly,col,.20*a,1.4,True)
    top=center+d[1]+d[2]
    line(c,s.project(top-d[0]),s.project(top+d[0]),MILK,.55*a,2.3)

def poles(s,count=7,h=2,w=2.55,depth=1.25,r=.117,gain=1):
    if gain<=0:return
    for k in (-1,1):
        for i in range(count):
            p=(i-(count-1)/2)*1.7*w/max(count-1,1)*X+k*(h-.185)*Y+depth*.94*k*Z
            s.charge(p,gain*r,Q if k>0 else NEG)

def plates(s,c,h=2,w=2.55,depth=1.25,a=1,thick=.17):
    for k in (1,-1):
        slab(s,c,k*(h+.5*thick)*Y,w,.5*thick,depth,a,'B5CCE3',True)

def source_wire(s,c,openness,flow=0,h=2,w=2.55,a=1,shift=0):
    # 上端接长极。开关的动触点从下向左转，断开时亮点绝不越过缺口。
    p=s.project(-(w-.08)*X+(h+.08)*Y)
    q=s.project(-(w-.08)*X-(h+.08)*Y)
    x=min(p[0],q[0])-157+shift;y=(p[1]+q[1])/2+44
    top=pt(x,y-192);bottom=pt(x,y-108)
    end=bottom-84*pt(sin(openness*1.02),cos(openness*1.02))
    for seq in ([p,pt(x,p[1]),top],[bottom,pt(x,y-10)],[pt(x,y+10),pt(x,q[1]),q]):
        path(c,seq,NOTE,.68*a,3)
    line(c,bottom,end,STAR,a,5)
    for at in [top,bottom,end]:dot(c,at,5.8,STAR,a)
    for side,d0 in ((-1,35),(1,18)):
        line(c,(x-d0,y+side*10),(x+d0,y+side*10),Q if side<0 else SKY,a,5)
    eq(c,'+',(x+35,y-36),32,a,color=Q)
    eq(c,'-',(x+35,y+32),32,a,color=SKY)
    if 0<flow<1 and openness<.02:
        # 约定电流，离开正极并经下支路回到电源。
        for j in range(3):
            t=(flow*2+j/3)%1
            col=STAR
            for begin,finish,corner in [(pt(x,y-13),p,pt(x,p[1])),(q,pt(x,y+13),pt(x,q[1]))]:
                m0=np.linalg.norm(corner-begin)/(np.linalg.norm(corner-begin)+np.linalg.norm(finish-corner))
                pos=mix(begin,corner,t/m0) if t<m0 else mix(corner,finish,(t-m0)/(1-m0))
                shine(c,pos,col,a*span(flow,.01,.99,.14),5)
    return mix(bottom,top,.5)

def pair_at(s,center,r,dy,unit=-Y,a=1):
    # 两个电荷中心仍属于同一分子，用同一透明范围包住。
    if a<.001:return
    s.charge(center+unit*dy,r*a,Q)
    s.charge(center-unit*dy,r*a,NEG)

def switch(s,c,b):
    turn=b.f(0,4.9,-.43)
    op=b.f(1,1.88,.12)
    ask=b.f(2,1.2,-.4)
    put=b.f(4,3.35,-.27)
    settle=b.f(5,1.16,-1.48)
    zoom=b.f(9,3.6,-.34)
    scene=1-fade(zoom,.02,.68)
    s.cam(815+145*zoom+223*(1-b.f(2,1.45,-1.37)),476-31*zoom,119+22*zoom,.48-.21*turn+.03*put,.24-.098*turn,.44+.34*turn)
    meter=s.project(O)
    poles(s,gain=scene)
    for i in range(-2,3):
        origin=.91*i*X
        length=1.46*(1-.75*settle)
        s.vec(origin,origin-length*Y,E,scene*(1-.88*span(put,0,1,.16))*(1 if i==0 else .47),5.0 if i==0 else 2.8)
    s.shell(O,ONES*1.57,STEEL,zoom)
    s.paint(c)
    loc=5.46*(1-put)*X
    slab(s,c,loc,2.55,2,1.25,ask*scene)
    plates(s,c,a=scene)
    hinge=source_wire(s,c,op,b.f(0,2.98,-.61),a=scene)
    txt(c,'断开后，极板电量不变',hinge+[0,439],27,NOTE,b.f(1,1.1,1.1)*(1-b.f(2,.72)))
    label=ask*(1-b.f(4,.6,-.44))
    txt(c,'绝缘板',s.project(loc)+[0,-318],32,SKY,label)
    focus(c,b,2,s.project(loc),159,SKY)
    anchor=meter
    eye=b.f(3,.7)*scene
    rim(c,anchor,12,STAR,eye,2.6)
    spotlight(c,anchor,91,STAR,b.sweep(3))
    line(c,anchor-[0,8],anchor-[0,44],STAR,eye*.72,1.6)
    txt(c,'测量点',anchor-[0,66],26,STAR,eye)
    dot(c,anchor,4.5,STAR,eye)
    if put==1:
        end=s.project(-1.46*Y)
        guide(c,anchor,end,E,.59*scene)
        scale_mark(c,end-pt(25,0),end+pt(25,0),E,.56*scene)
        trace(c,end,anchor+(end-anchor)/4,E,b.sweep(5))
    loc2=meter+[539,2]
    key=b.f(5,1.2,-.34)*(1-b.f(7,.6))
    for j,(d0,word) in enumerate([(1,'放入前'),(.25,'放稳后')]):
        u=b.f(5,1.03,-.29+j*.43)
        p=mix(anchor,loc2+[159*j,-91],u)
        guide(c,p,anchor,E,.23*key*(1-j))
        arrow(c,p,p+[0,(172+38*u)*d0],E,key*u,5,22)
        txt(c,word,loc2+[159*j,-130],29,NOTE,key*u)
    txt(c,'只看中央，忽略边缘场',(815,861),30,NOTE,b.f(6)*scene)
    spotlight(c,meter,203,SKY,b.sweep(6))
    focus(c,b,7,hinge,113,STAR)
    spotlight(c,hinge,108,STAR,b.sweep(8))
    txt(c,'仍然填满，改为接通',(1456,436),33,STAR,b.on(7,9))
    eq(c,r'E\ \mathrm{?}',(1456,544),64,b.on(7,9))
    if zoom:
        rim(c,meter,(.12+1.45*zoom)*s.zoom,SKY,span(zoom,0,1,.23))
        shine(c,meter,MILK,zoom,14)


def pair(s,c,b):
    turn=b.f(0,5,-.64)
    shift=b.f(2,3.3,-1.2)
    field=b.f(2,1.8,-.2)
    separate=b.f(3,2.3,-.38)
    charge=b.f(9,1.34,-.26)
    stretch=b.f(11,2.22,.41)
    pull=b.f(6,1.9,.25)
    x=960-314*b.f(7,2.35,-2.1)-137*(shift-b.f(7,2.35,-2.1))
    s.cam(x,445,141+25*turn,.3+.45*turn-.47*shift,.14*(1-shift),.78+.22*shift)
    s.shell(O,ONES*(1.57-.1*turn),STEEL,.95)
    delta=.36*separate*(1+stretch)
    pair_at(s,O,.181+.034*charge,delta,a=fade(separate,0,.45))
    for j in [-1,1]:
        bottom=1.94*j*X-1.12*Y
        s.vec(bottom+2.24*Y,bottom+2.24*(1-field)*Y,E,field*.87,4.3)
    n=s.project(delta*Y);p=s.project(-delta*Y)
    s.vec(.665*X+delta*Y,.665*X+delta*(1-2*pull)*Y,LILAC,pull,3.9)
    s.paint(c)
    center=s.center
    both=1-fade(separate,0,.41)
    shine(c,center,MILK,both,13)
    rim(c,center,23,Q,both,3.8)
    rim(c,center,34,SKY,both,3.8)
    key=b.on(1,3)
    for j,(col,t0) in enumerate([(Q,'正中心'),(SKY,'负中心')]):
        pos=center+pt(454,95*(2*j-1))
        guide(c,center+pt(25,0),pos-pt(82,0),col,key)
        txt(c,t0,pos,31,col,key)
    txt(c,'中性分子  ·  正负中心重合',(x,798),31,NOTE,b.on(0,2))
    eq(c,'E',center+[-316,-218],47,field)
    focus(c,b,2,center,120,STAR)
    spotlight(c,p,99,Q,b.sweep(3))
    spotlight(c,n,99,SKY,b.sweep(4))
    txt(c,'仍在同一个分子内',(x,785),32,SKY,b.on(5,6))
    gen=b.f(12,1.44,-.64)
    for k,point,col in [(1,p,Q),(-1,n,SKY)]:
        eq(c,('+' if k>0 else '-')+('2' if charge>.5 and gen<.5 else '')+'q',point+[-103,0],44,separate*(1-.89*sin(pi*charge))*(1-sin(pi*gen)),color=col)
        guide(c,point+[42,0],point+[117,0],LILAC,pull*.69)
    eq(c,r'\vec\ell',center+[164,-1],41,pull,color=LILAC)
    guide(c,center,n,SKY,.68*b.on(3,5))
    guide(c,center,p,Q,.68*b.on(3,5))
    txt(c,'从负端到正端',(x,801),29,LILAC,b.on(6,8))
    txt(c,'电偶极子',(1390,362),44,STAR,b.on(7,8))
    txt(c,'等量  ·  异号  ·  相隔一小段',(1390,454),30,NOTE,b.on(7,8))
    focus(c,b,8,p-pt(103,0),85,Q)
    focus(c,b,8,n-pt(103,0),85,SKY)
    txt(c,'间距固定，电量加倍',(1389,353),32,STAR,b.on(8,9))
    a0=b.f(9,.74)*(1-b.f(12,.9))
    if a0:
        # 每一对真电荷对应一支矩的副本，合成前保留量纲一致的尺长。
        gather=b.f(10,2.32,.05)
        t1=b.f(11,1.2,-.22)
        txt(c,'两对相同的电荷' if not t1 else '保持电量，间距加倍',(1424,198),30,NOTE,a0*(1-sin(pi*t1)))
        for j in range(2):
            h=100*(1+stretch)
            x0=1290+230*j
            origin=pt(x0,335)
            for sign,col0 in ((-1,SKY),(1,Q)):
                pos=origin+pt(-51,sign*h/2+50)
                guide(c,origin+pt(-35,sign*h/2+50),origin+pt(21,sign*h/2+50),col0,.48*a0*(1-t1)*(1-fade(gather,.02,.39)))
                eq(c,('+' if sign>0 else '-')+'q',pos+[-19,0],34,a0*(1-t1)*(1-fade(gather,.02,.39)),color=col0)
            start=origin+pt(21,50-h/2)
            end=pt(1424,265+j*h)
            pt0=mix(start,end,gather)
            arrow(c,start,start+[0,h],POL,.23*gather*a0*(1-t1)*(1-fade(gather,.02,.39)),2.6,14)
            arrow(c,pt0,pt0+[0,h],POL,a0,5,21)
            trace(c,pt0,pt0+[0,h],STAR,(b.t-b.m[10]-.98*j-.38)/2.4)
        lead=b.f(10,1.08,2.09)
        arrow(c,(1559,265),(1559,265+2*h),POL,lead*a0,6.7,25)
        if stretch:guide(c,(1390,465),(1661,465),POL,a0*stretch*.84)
        txt(c,'合成',(1559,305+2*h),27,POL,lead*a0)
        txt(c,'同向相加',(1377,555),29,NOTE,b.on(10,11))
        if t1:txt(c,'原来长度',(1690,465),25,NOTE,t1*a0)
    build=b.f(12,3.64,-.57)
    txt(c,'电偶极矩',(1403,285),39,POL,fade(build,.10,.38))
    eq(c,r'\vec p=q\,\vec\ell',(1403,463),83,1,build,{'q':p,'ℓ':center+[111,0],'p':pt(1559,465)})
    txt(c,'正电量  ×  从负到正的位移',(1403,608),31,NOTE,fade(build,.68,1))
    txt(c,'通用记号  ·  正端电量为 q',(x,807),27,NOTE,b.on(12,13))

def density(s,c,b):
    back=b.f(0,3.42,-.55)
    review=b.f(2,1.05,-.72)
    lift=b.f(5,1.48,1.36)
    rot=pi*(b.f(4,1.35,-.2)-b.f(5,1.23,-.33))
    z=166-58*back
    end=b.f(10,3.37,-.19)
    x0=646-75*review-75*lift
    s.cam(x0,445+6*back,z,.28+.16*back-.14*lift,.18*back,.98-.45*back+.41*lift)
    centers=[];ends=[]
    for i in range(8):
        bright=(1 if not i else back) if i<4 else lift
        home=(i%2*1.72-.86+3.44*(i//4))*X+(.9-1.8*((i//2)%2))*Y
        m0=home*back
        a1=rot if i==3 else 0
        axis=sin(a1)*X-cos(a1)*Y
        size=.72-.34*back
        s.shell(m0,ONES*(1.47-.78*back),STEEL,bright*(1-.78*back))
        pair_at(s,m0,.215-.09*back,size,axis,bright)
        origin=m0+.42*X-.46*axis
        finish=origin+.92*axis
        s.vec(origin,finish,POL,bright*back,3.4)
        centers.append(s.project(origin));ends.append(s.project(finish))
    s.paint(c)
    slab(s,c,O,1.72,1.8,.95,back)
    slab(s,c,3.44*X,1.72,1.8,.95,lift)
    for j in range(2):
        mid=s.project(3.44*j*X)
        eq(c,r'\Delta V',mid+[0,298],43,back if j==0 else lift,color=SKY)
    if end:
        for j in (-1,1):
            for k in (0,1):
                rim(c,s.project((k*1.72-.86)*X+j*.9*Y),71,EDGE,end*.74)
        txt(c,'微观有很多分子，宏观看仍是一小块',(760,875),31,SKY,end)
    txt(c,'用一支箭头代替四支',(1420,406),34,NOTE,b.on(1,2))
    eq(c,r'\vec p_1+\vec p_2+\vec p_3+\vec p_4\ \mathrm{?}',(1420,511),46,b.on(1,2))
    for i in range(4):
        focus(c,b,1,mix(centers[i],ends[i],.5),85,POL,.25*i)
    # 测量台上，粉色虚线仅作副本，方向反转时末箭头确实回到第二格。
    bar0=pt(1278,221);h=68
    dem=b.f(7,1.38,-.06)
    learn=b.f(9,1.35,-.7)
    left=bar0-[55*lift,0]
    alpha=1-learn
    txt(c,'每支大小记作 p',(1415,816),29,POL,b.on(2,7))
    for j in range(8):
        f0=b.f(2,.94,.1+.75*j) if j<4 else b.f(6,.76,-.78+.53*(j-4))
        if not f0:continue
        start=mix(centers[j],left+[0,j*h],f0)
        direc=pt(sin(rot),cos(rot)) if j==3 else pt(0,1)
        finish=mix(ends[j],left+[0,j*h]+h*direc,f0)
        adj=pt(-16*(rot/pi),0) if j==3 else pt(0,0)
        arrow(c,start+adj,finish+adj,POL,alpha,5,19)
        if j==3:
            guide(c,left+[0,3*h],left+[0,4*h],POL,rot/pi*.6)
            trace(c,start+adj,finish+adj,STAR,(b.t-b.m[4]-.33)/2.5)
    pick=pt(1429,221)
    n1=3+cos(rot)
    n2=n1+4*b.f(6,2.28,-.65)
    ln=h*n2/(1+dem*lift)
    arrow(c,pick,pick+[sin(rot)*h,ln],POL,b.f(3,.62,-.62)*alpha,6.1,21)
    txt(c,'相加',(1278,165),26,NOTE,b.on(2,4))
    if lift:
        guide(c,left+[-33,4*h],pick+[65,4*h],SKY,lift*alpha*.69)
        scale_mark(c,left-[48,0],left+[-48,4*h],SKY,lift*alpha)
        scale_mark(c,left+[-48,4*h],left+[-48,8*h],SKY,lift*alpha)
    if rot in (0,pi):
        if b.m[3]-.38<b.t<b.m[5]:
            eq(c,r'4p' if rot==0 else '2p',(1542,221+ln*.5),50,alpha*b.f(3,.7,-.38)*(1-b.f(4,.35)+b.f(4,.6,1.34)))
    learn1=b.f(6,1,1.81)*alpha
    eq(c,'8p',(1532,565),46,learn1*(1-dem))
    eq(c,r'\frac{8p}{2\,\Delta V}',(1636,333),53,dem*alpha)
    eq(c,r'=\frac{4p}{\Delta V}',(1636,554),53,alpha*b.f(8,1.2,-.34))
    trace(c,pt(1417,765),pt(1417,493),SKY,b.sweep(7))
    if learn:
        eq(c,r'\vec P=\frac{\sum_i\vec p_i}{\Delta V}',(1447,433),66,1,b.f(9,2.6,-.46),{'p':left+[0,133],'V':s.project(O)+[0,298],'P':pick+[0,96]})
        txt(c,'极化强度',(1447,241),37,POL,learn)
        txt(c,'单位体积内的电偶极矩之和',(1447,615),30,NOTE,learn)
        arrow(c,(1138,300),(1138,572),POL,learn,5.9,21)
        trace(c,pt(1138,300),pt(1138,572),STAR,b.sweep(9))


def mark_letters(c,src,point,size,key,col,t,a=1,cancel=False):
    for k,l,x,y,_,(x0,y0,x1,y1) in v.typeset(src,size)[1]:
        if l not in key or k!=l:continue
        p=point+pt(x+x0-2,y+y1+6)
        q0=point+pt(x+x1+2,y+(y0-4 if cancel else y1+6))
        line(c,p,mix(p,q0,t),col,a*t,3)
        if 0<t<1:shine(c,mix(p,q0,t),col,a*sin(pi*t),4)

def square(s,p,u,v0):
    return [s.project(p+sg*u+k*v0) for sg,k in [(-1,-1),(1,-1),(1,1),(-1,1)]]

def charge_row(s,y,col,n=5,w=1.55,r=.115,depth=0,scale=1):
    for j in range(n):
        s.charge(w*(2*j/(n-1)-1)*X+y*Y+depth*Z,r*scale,col)

def surface(s,c,b):
    polar=b.f(0,2.81,-.22)
    cut=b.f(2,2.41,-.22)
    mean=b.f(3,2.85,.18)
    split=b.f(4,2.53,-.11)
    equal=b.f(5,1.97,-.22)
    area=b.f(7,3.34,-.45)
    extend=b.f(8,2.17,.72)
    magn=b.f(8,2.36,1.95)
    per=b.f(11,2.57,-.3)
    sample=mix(-2*Y,.10*Y-.47*X,magn)
    thick=.51*extend*(1+magn)
    width=.76+1.06*magn
    deep=.68+.38*magn
    x=960-336*cut+17*area
    s.cam(x,469+3*area,125-5*area,.40-.23*cut+.34*area,.17-.11*cut-.48*area,.58+.35*cut)
    for i in [-2,-1,0,1,2]:
        for k in [-1.5,-.5,.5,1.5]:
            center=i*.86*X+k*Y
            g0=(1-.83*cut if i else 1)*(1-area)
            s.shell(center,ONES*.42,STEEL,g0*.23)
            pair_at(s,center,.104,.215*polar,a=g0*fade(polar,0,.51))
            s.ball(center,.058,MILK,(1-polar)*g0)
    charge_row(s,-2.06,Q,w=1.67,n=7,scale=area*(1-.85*magn))
    charge_row(s,1.98,NEG,w=1.67,n=7,scale=area*(1-.85*magn))
    p0=(.39+2.92*magn)*X
    s.vec(p0+.69*Y,p0-1.02*Y,POL,area,4.6)
    # 放大实际取样薄层，依次填入分子，再把等效的正电量投回原面积。
    if magn>.98:
        for j in range(4):
            for k in range(3):
                seed=sample+(j-1.5)*.84*X+(k-1)*.68*Z
                pos=seed+(-.47-.55*per)*Y
                show=b.f(9,1.04,.07+.44*j+.22*k)
                amount=b.f(10,1.05,-.43+.32*j+.19*k)
                s.shell(pos,ONES*.244,STEEL,.91*show*(1-amount))
                s.charge(pos,.141*amount,Q)
    s.paint(c)
    slab(s,c,O,2.15,2,.54+.41*area,1-.5*cut+.5*area-.84*magn)
    if area:
        eq(c,r'\vec P',s.project(p0)+[64,7],43,area)
    slab(s,c,O,.40,2,.46,cut*(1-area),EDGE)
    focus(c,b,1,s.project(1.49*Y),116,SKY)
    focus(c,b,1,s.project(-1.49*Y),116,Q,.42)
    txt(c,'每个分子仍然中性',(x,839),30,NOTE,b.on(1,3))
    if mean and area<1:
        # 宽度放大以看清相减，沿极化方向仍是同一段长度。
        q0=mean*(1-area)
        basept=s.project(O)
        y=465
        sx=70*(1-equal)
        center=mix(basept,pt(1324,y),mean)
        x0,y=center
        for k,col in ((1,Q),(-1,SKY)):
            p=center+[k*sx,k*32*split]
            guide(c,s.project(-1.94*k*Y+.42*X),p+[0,218*k],col,.36*q0)
            w0=59+23*equal
            block(c,p[0]-w0,p[1]+218,w0*2,436,col,q0*.39,col)
            for j in range(4):
                eq(c,'+' if k>0 else '-',p+[0,109*j-163],41,q0*(1-fade(equal,0,.46)),color=MILK)
            txt(c,'正' if k==1 else '负',(x0+k*186,y),27,col,q0*(1-equal))
            trace(c,pt(x0+k*143,y),pt(x0+k*143,y+k*72),col,b.sweep(4))
        if equal:
            block(c,x0-83,y+186,166,372,'20314A',q0*equal*.91)
            txt(c,'相抵',(x0,y),33,MILK,q0*fade(equal,.6,1))
            for k,col in ((-1,SKY),(1,Q)):
                eq(c,'-' if k<0 else '+',pt(x0,y+218*k),53,equal*q0,color=STAR)
                t=b.f(6,1.1,.29 if k<0 else 2.36)
                trace(c,pt(x0,y+218*k),pt(x0+166,y+218*k),col,t)
                txt(c,'负电' if k<0 else '正电',(x0+194,y+218*k),32,col,t*q0)
        txt(c,'平均分布  ·  厚度方向放大',(1324,833),29,NOTE,fade(mean,.64,1)*(1-area))
    # 从下表面抽出一块，以错位厚度挤出体积，依次计数、计电荷、约掉面积。
    center=-2*Y
    loc=area*center
    if area:
        if magn:
            src=square(s,loc,.76*X,.68*Z)
            path(c,src,EDGE,magn*.56,2,True)
            for j,vec0 in enumerate([sample-width*X+deep*Z,sample+width*X+deep*Z]):
                guide(c,src[3-j],s.project(vec0-thick*Y),EDGE,.52*magn)
        center=sample-thick*Y
        corners=square(s,center,width*X,deep*Z)
        face(c,corners,JADE,area*(.22+.20*per),.98*area,3)
        slab(s,c,sample-.5*thick*Y,width,.5*thick,deep,extend*(1-.76*per),EDGE)
        tag=s.project(center-width*X+.74*Z)
        eq(c,r'\Delta S',(tag[0]-109,tag[1]+(97-53*magn)),43,area)
        leg=s.project(sample+width*X-deep*Z)+pt(38,0)
        foot=s.project(center+width*X-deep*Z)+pt(38,0)
        scale_mark(c,leg,foot,LILAC,extend,3)
        eq(c,r'\ell',mix(leg,foot,.5)+[34,1],47,extend)
        txt(c,'取样薄层  ·  放大示意',(x,874),28,LILAC,extend)
        txt(c,'下表面  ·  正电荷',(1355,177),32,Q,area)
        eq(c,r'\Delta V=\Delta S\,\ell',(1355,300),51,1,b.f(8,2.88,.22),{'S':tag,'ℓ':foot})
        num=b.f(9,1.45,-.11)
        txt(c,'每单位体积内有 n 个分子',(1355,396),28,NOTE,num)
        eq(c,r'\Delta N=n\,\Delta S\,\ell',(1355,490),50,1,b.f(9,2.15,1.38),{'n':pt(1355,396),'S':pt(1390,300)})
        eq(c,r'\Delta Q_b=q\,n\,\Delta S\,\ell',(1355,595),51,1,b.f(10,2.36,-.22),{'q':s.project(sample-.47*Y),'n':pt(1355,490)})
        expr=r'\sigma_b=\frac{q\,n\,\Delta S\,\ell}{\Delta S}'
        center0=pt(1266,758)
        eq(c,expr,center0,57,1,b.f(11,2.94,-.29),{'q':pt(1355,595),'S':tag})
        mark_letters(c,expr,center0,57,'ΔS',Q,b.f(12,1.22,-.43),cancel=True)
        eq(c,r'=nq\ell=P',(1585,758),52,1,b.f(12,2.04,.77),{'P':s.project(p0)})
        txt(c,'同向、等大的偶极矩',(1424,875),28,POL,b.f(12,1.3,.91))


def normal(s,c,b):
    tilt=b.f(0,3.72,-.41)
    see=b.f(2,2.04)
    tangent=b.f(3,2.69,-.21)
    proj=b.f(4,2.66,-.48)
    half=b.f(5,1.06,-.05)
    restore=b.f(7,2.5,-.23)
    up=b.f(10,1.08)
    side=b.f(11,1.78,-.51)
    theta=pi*tilt*(1-restore)/3
    n=sin(theta)*X-cos(theta)*Y
    tangent0=cos(theta)*X+sin(theta)*Y
    s.cam(636,498-5*restore,119+19*restore,.51-.24*tilt-.27*see+.25*restore,-.42+.29*tilt+.13*see+.15*restore,.81+.19*see-.24*restore)
    sample=-.94*(1-restore)*n
    spot=sample+.94*n
    face0=spot+.91*Z
    a0=1-fade(restore,.02,.6)
    s.vec(face0,face0-1.91*Y,POL,a0,5.5)
    tip=face0-1.91*Y
    s.vec(face0,face0+2.41*n,MILK,see*a0,3)
    if restore:
        s.vec(.88*Y,-.88*Y,POL,restore,5.7)
    # 样品恢复水平后只移动观测位置，不翻转材料内部的极化。
    nn=-Y if up<.5 else Y if side<.5 else X
    here=(1.97 if side>=.5 else .94)*nn
    appear=fade(restore,.51,1)*(1-span(up,0,1,.24))*(1-span(side,0,1,.24))
    s.vec(here,here+1.11*nn,MILK,appear,3.6)
    s.paint(c)
    slab(s,c,sample,1.97,.94,.91,1,axes=(tangent0,-n,Z))
    face(c,square(s,spot,.76*tangent0,.91*Z),JADE,.26*(1-restore),.92*(1-restore),2.7)
    a=s.project(face0);z=s.project(tip);h=s.project(face0+1.91*cos(theta)*n)
    eq(c,r'\vec P',z+[46,15],46,a0)
    txt(c,'极化方向固定',(642,834),30,POL,b.on(0,7))
    focus(c,b,1,a,141,EDGE)
    if see and a0:
        end=s.project(face0+2.41*n)
        eq(c,r'\hat n',end+[41,3],45,see*a0,color=MILK)
        p=n*.17;d=tangent0*.17
        path(c,[s.project(v1) for v1 in (face0+p,face0+p+d,face0+d)],MILK,a0,2.5)
        txt(c,'外法线  ·  垂直指向外面',(1402,241),30,MILK,b.on(2,6))
        if tangent:
            i0=s.project(face0-tangent0*sin(theta)*1.91)
            arrow(c,a,mix(a,i0,tangent),SKY,tangent*a0*(1-.74*proj),4,17)
            guide(c,i0,z,SKY,.78*a0*tangent)
            txt(c,'沿面滑动，没有穿过',(1402,368),32,SKY,b.on(3,6))
            trace(c,a,i0,SKY,b.sweep(3))
        if proj:
            guide(c,z,mix(z,h,proj),SKY,a0)
            face(c,[a,z,h],POL,.091*a0*proj)
            arrow(c,a,mix(a,h,proj),POL,proj*a0,7,21)
            d1=(z-h)/max(.001,np.linalg.norm(z-h))
            d2=(a-h)/max(.001,np.linalg.norm(a-h))
            path(c,[h+18*vec for vec in (d1,d1+d2,d2)],MILK,proj*a0,2)
            ang=np.linspace(pi/2-theta,pi/2,42)
            path(c,[a+76*pt(cos(x),sin(x)) for x in ang],STAR,proj*a0,2.7)
            eq(c,r'60^\circ' if half>.5 else r'\theta',a+[53,96],34,a0*proj*(1-sin(pi*half)),color=STAR)
            eq(c,r'\ell_\perp=\ell\cos\theta',(1402,473),49,b.on(4,6),b.f(4,1.85,.28),{'θ':a+[53,96],'ℓ':h})
            eq(c,r'\ell',(1691,576),38,b.on(4,6),color=LILAC)
            arrow(c,(1161,576),(1641,576),POL,b.on(4,6)*.37,4,17)
            move=b.f(4,1.39,1.47)
            arrow(c,mix(a,pt(1161,576),move),mix(h,pt(1401,576),move),POL,b.on(4,6)*move,5,21)
            eq(c,r'\ell_\perp=\frac{\ell}{2}',(1402,703),52,b.on(5,6),b.f(5,1.27),{'ℓ':pt(1401,576)})
            eq(c,r'nq\ell_\perp=P\cos60^\circ=\frac{P}{2}',(1402,842),53,b.on(5,6),b.f(5,1.57,1.01),{'ℓ':pt(1402,703),'P':z})
    eq(c,r'\sigma_b=\vec P\cdot\hat n=P\cos\theta',(1402,325),62,1,b.f(6,3.84,-.12),{'P':z,'n':s.project(face0+2*n),'θ':a+[53,96]})
    txt(c,'束缚面电荷密度',(1402,207),35,LILAC,b.f(6,1.3,-.11))
    if b.t>b.m[6]:
        a1=b.f(6,1,1.64)
        basept=pt(1402,591)
        # 两端等长的有符号标尺，先画零刻度，再把几何投影移入读数。
        for val,lab,color in [(-1,'-P',SKY),(0,'0',NOTE),(1,'+P',Q)]:
            pp=basept+[val*263,0]
            line(c,pp+[0,-10],pp+[0,10],color,a1,2.5)
            eq(c,lab,pp+[0,48],42,a1,color=color)
        line(c,basept-[263,0],basept+[263,0],MILK,.52*a1,2.8)
        measure=cos(theta) if up==0 else cos(pi*up)*(1-side)
        target=basept+[measure*263,0]
        arrow(c,basept,target,Q if measure>0 else SKY,a1,6.9,22)
        shine(c,target,STAR,a1,6)
        eq(c,r'+\frac{P}{2}',(1402,794),57,a1*(1-restore))
    if restore:
        if 0<up<1:
            guide(c,s.project(-.94*Y),s.project(.94*Y),EDGE,.48)
            trace(c,s.project(-.94*Y),s.project(.94*Y),EDGE,up)
        face(c,square(s,here,.74*(X if side<.5 else Y),.91*Z),JADE,.26*appear,.93*appear,2.8)
        eq(c,r'\vec P',s.project(O)+[-80,0],48,restore)
        eq(c,r'\hat n',s.project(here+1.11*nn)+[37,-14],42,appear,color=MILK)
        focus(c,b,9,s.project(.94*Y),142,EDGE)
        for ix,col,sign,j0 in [(8,Q,r'+P','下表面'),(10,SKY,r'-P','上表面'),(11,STAR,'0','侧面')]:
            a1=b.on(ix,10 if ix==8 else ix+1)*b.f(ix,.62,.14 if ix==8 else .92)
            txt(c,j0,(1261,784),32,col,a1)
            eq(c,r'\sigma_b='+sign,(1504,784),57,a1)


def volume(s,c,b):
    open0=b.f(2,2.53)
    pull=b.f(6,2.31,-.2)
    cancel=b.f(6,1.26,1.19)
    gap=.58*open0*(1-pull)
    strong=b.f(5,1.44,-.25)
    ramp=b.f(7,3.62,-.04)
    choose=b.f(9,1.97,-.34)
    shrink=b.f(11,3.71,.13)
    radio=b.f(0,3.52,-.47)
    x0=638+234*radio-241*open0
    s.cam(x0,487,117,.25-.19*open0+.27*b.f(7,4.1),.15-.12*open0+.16*choose,.77+.23*open0-.17*choose)
    # 同一个接合面上的面密度，以相同的取样面积计数。
    single=1-ramp
    for sign in (1,-1):
        y=(1+gap)*sign
        length=.83*(1+(strong if sign<0 else 0))
        for x in (-1,0,1):
            start=(y+.5*length)*Y+1.21*x*X
            s.vec(start,start-length*Y,POL,single*(.67 if x else .97),3.86)
    top=b.f(4,.87,-.44)
    second=b.f(5,.84,2.13)
    for k in range(4):
        p=(k-1.5)*.96*X
        drop=.14+.82*gap
        s.charge(p+drop*(1-cancel)*Y,.107*top*(1-cancel),Q)
        s.charge(p-drop*(1-cancel)*Y,.107*second*(1-cancel),NEG)
        s.charge(p+.29*(1-cancel)*X-drop*(1-cancel)*Y,.107*second*single,NEG)
    # 平滑极化 P = -(3/2 - y/4) ŷ。盒子上方流入较小，下方流出较多。
    size=1-.958*shrink
    half=.77*size
    if ramp:
        for jj in range(4):
            y=1.5-jj
            for i in [-1,0,1]:
                d0=.45*(1.5-y/4)
                a0=1.34*i*X+(y+.5*d0)*Y
                s.vec(a0,a0-d0*Y,POL,ramp*(1-.74*choose),3.1)
    for sg in (1,-1):
        pos=sg*half*Y
        length=.68*(1.5-sg*half/4)
        s.vec(pos+.38*Y,pos+(.38-length)*Y,POL,choose*(1-shrink),5)
        s.vec(pos-.48*size*X,pos-.48*size*X+.58*sg*Y,MILK,choose*(1-shrink),2.7)
    s.paint(c)
    for sg in (-1,1):
        slab(s,c,(1+gap)*sg*Y,2,1,.94,single)
    txt(c,'相邻两面刚好抵消',(x0,841),31,NOTE,b.on(0,1))
    for j in range(4):
        p=s.project((j-1.5)*.96*X)
        initial=(1-top)*(1-open0)
        eq(c,'+',p+[-15,-14],35,initial,color=Q)
        eq(c,'-',p+[15,14],35,initial,color=SKY)
    focus(c,b,1,s.project(-Y),162,POL)
    if open0 and not ramp:
        txt(c,'同一面积  ·  相对单位',(1414,184),29,NOTE,b.f(3))
        for y,lab,i in [(273,'上层',3),(731,'下层',5)]:
            show=b.f(i,.68,-.02)*(1-fade(pull,0,.28))
            txt(c,lab,(1175,y),29,NOTE,show)
            eq(c,'P=1' if i==3 else 'P=2',(1351,y),52,show)
        for j,sign,col0,tex in [(4,1,Q,'+1'),(5,-1,SKY,'-2')]:
            v0=top if j==4 else second
            p=pt(1589,498-sign*171*(1-pull))
            end=pt(1324-sign*76,494)
            p=mix(p,end,b.f(6,1.7,-.04))
            eq(c,tex,p,64,v0,color=col0)
            eq(c,r'\sigma_b=',p+[-126,0],46,v0*(1-fade(pull,0,.21)))
            guide(c,s.project(.96*X+sign*(.14+.82*gap)*Y),p-[204,0],col0,v0*.57*(1-pull))
        if cancel:
            eq(c,r'=-1',(1558,494),66,1,b.f(6,.94,2.25),color=SKY)
            txt(c,'交界面剩下负电荷',(1414,641),32,SKY,b.f(6,1.26,2.42))
    if ramp:
        slab(s,c,O,2,2,.94,ramp*(1-.6*choose))
        # 逐次对分。每张内部面留下的量随层厚下降，体密度保持有限。
        for j in range(-7,8):
            y=j/4
            level=0 if not j else 1 if j%4==0 else 2 if j%2==0 else 3
            u=b.f(7,.99,.86*level)*(1-.85*choose)
            poly=square(s,y*Y,2*X,.94*Z)
            face(c,poly,PHI,.072*u,.39*u,1.4)
            for i in (-1,1):
                p=s.project(i*.66*X+y*Y+.8*Z)
                line(c,p-pt(6,0),p+pt(6,0),SKY,.91*u,2.8)
        txt(c,'从突变到平滑变化',(1406,359),35,NOTE,b.on(7,9))
        txt(c,'每层多出的负电，分布在内部',(1406,498),30,SKY,b.on(8,9))
        trace(c,s.project(2*Y),s.project(-2*Y),SKY,b.sweep(8))
    if choose:
        slab(s,c,O,.91*size,half,.71*size,choose*(1-shrink),EDGE)
        for sg in (1,-1):
            p=s.project(half*sg*Y+X*size)
            txt(c,'流入' if sg>0 else '流出',p+[58,0],27,POL,choose*(1-shrink))
        eq(c,r'\Delta V',s.project(-1.24*X)+[-90,0],41,choose*(1-shrink))
        shine(c,s.center,SKY,shrink,7)
        a1=choose*(1-fade(shrink,.51,.91))
        x=1239
        for j,lab in enumerate(('流入','流出')):
            y=218+j*88
            txt(c,lab,(1133,y),30,MILK,a1)
            seg=pt(x,y)
            last=seg+[232*(1.5+(-1 if j==0 else 1)*half/4),0]
            arrow(c,seg,last,POL,a1,5.9,19)
        dx=pt(x+232*(1.5-half/4),355)
        scale_mark(c,dx,dx+pt(232*half/2,0),STAR,a1*b.f(9,1.04,1.72))
        txt(c,'净流出为正，束缚电荷为负',(1396,431),32,SKY,b.f(9,1.42,2.56)*(1-fade(shrink,0,.37)))
        low=pt(1396,617-171*fade(shrink,.68,1))
        trace(c,dx,dx+pt(232*half/2,0),STAR,b.sweep(10))
        eq(c,r'\frac{\Delta Q_b}{\Delta V}=-\frac{\oint_{\partial V}\vec P\cdot d\vec S}{\Delta V}',low,55,1,b.f(10,2.81,-.36),{'P':s.center,'Q':pt(1396,431),'V':pt(388,487)})
        txt(c,'束缚电量与体积一起变小',(1396,265),30,NOTE,fade(shrink,.89,1))
        eq(c,r'\Delta V\to 0',(636,826),46,fade(shrink,.47,1))
        focus(c,b,11,s.center,94,SKY)
        eq(c,r'\rho_b=-\nabla\cdot\vec P',(1396,674),74,1,b.f(12,2.35),{'P':low,'ρ':s.center})
        txt(c,'束缚体电荷密度',(1396,804),32,LILAC,b.f(12,1.04,1.08))


def displacement(s,c,b):
    box=b.f(2,2.45,-.05)
    choose=b.f(3,1.23)
    transfer=b.f(4,2.02,.04)
    half=b.f(5,1.82,-.22)
    divide=b.f(6,1.8,-.05)-b.f(6,1.8,2.56)
    reach=b.f(6,1.41,3.24)
    move=b.f(8,2.85,-.14)
    link=b.f(9,2.16,.54)
    reveal=b.f(10,1.78)
    final=b.f(11,1.83)
    s.cam(558,503,121,.36-.19*box+.07*divide,.14-.06*link,.73+.19*box)
    poles(s)
    for i in (-1,1):charge_row(s,i*.99,NEG if i>0 else Q,7,2.13,.1,.24,scale=b.f(1,1.33,-.07))
    for x in (-1.63,0,1.63):
        pair_at(s,.05*Y+x*X,.071,.184,a=b.f(1,1.66)*(1-.8*box))
    # 同一面元的两个被加数和最后的合矢量。
    start=-.14*Y+.87*Z
    f1=start-.2*Y
    s.vec(start,f1,E,choose*(1-.67*reveal),5.6)
    p1=mix(start-.85*X,f1,link)
    s.vec(p1,p1-.6*Y,POL,half*(1-.67*reveal),5.6)
    s.vec(start,start-.8*Y,DISP,reveal,6)
    s.vec(start+.62*X,start+.62*X-.62*Y,MILK,b.f(9,1.2,-.54),3.4)
    s.paint(c)
    slab(s,c,O,2.55,1,1.25,.94)
    plates(s,c)
    loc=1.115*Y+.1*Z
    slab(s,c,loc,1.68,1.255,1.31,box,EDGE)
    if divide:
        for x in (-.56,.56):
            face(c,square(s,loc+x*X,1.255*Y,1.31*Z),JADE,.105*divide,.8*divide)
            for k in [-1,1]:
                p=s.project(loc+x*X+.55*Z)
                arrow(c,p+pt(62*k,0),p+pt(-21*k,0),EDGE,divide,3.5,14)
        face(c,square(s,loc,1.68*X,1.31*Z),JADE,.07*divide,.55*divide)
    top0=s.project(1.815*Y+1.17*Z)
    lower=s.project(.99*Y+.24*Z)
    a=s.project(start);e=s.project(f1);pend=s.project(p1-.6*Y)
    face(c,square(s,start,.47*X,.4*Z),JADE,.32*half,.94*half)
    if box:
        eq(c,"S",s.project(loc+1.68*X+1.255*Y)+[76,-25],39,box)
    # 自由和束缚两种电荷，连线始终指向盒内对应的那一层。
    for j,col,src,lab,key in [(0,Q,top0,'自由电荷',r'Q_f'),(1,SKY,lower,'束缚电荷',r'Q_b')]:
        z0=pt(1214,319+153*j)
        u=b.f(j,1.27,1.61)*(1-choose)
        guide(c,src+[46,0],z0-[51,0],col,.65*u)
        eq(c,key,z0,51,u,color=col)
        txt(c,lab,z0+[197,0],34,col,u)
        focus(c,b,2,src,84,col,.61*j)
    txt(c,'闭合面内，哪一种要算？',(1368,657),32,NOTE,b.on(2,3))
    if choose:
        trace(c,top0,pt(1489,274),Q,b.sweep(3))
        trace(c,lower,pt(1606,274),SKY,(b.t-b.m[3]-.81)/3.02)
        eq(c,r'\oint_S\vec E\cdot d\vec S=\frac{Q_f+Q_b}{\varepsilon_0}',(1381,337),59,1-fade(transfer,.02,.18),b.f(3,2.71),{'E':e,'S':a,'Q':top0})
        eq(c,r'\varepsilon_0\oint_S\vec E\cdot d\vec S=Q_f+Q_b',(1381,290),56,fade(transfer,.78,1)*(1-b.f(8,.63,-.6)))
        txt(c,'真空介电常数',(1449,504),27,NOTE,b.f(3,.89,1.88)*(1-half))
        eq(c,r'\varepsilon_0',(1275,504),37,b.f(3,.89,1.88)*(1-half))
        txt(c,'圆点仅标明电性',(558,865),26,NOTE,b.on(0,5))
        if 0<transfer<1:
            u=mix(pt(1538,385),pt(1116,290),transfer)-pt(0,145*sin(pi*transfer))
            eq(c,r'\varepsilon_0',u,57,span(transfer,.12,.85,.20),color=STAR)
        spotlight(c,lower,121,SKY,b.sweep(5))
        if half and not move:
            txt(c,'把盒内所有层的贡献相加',(1367,470),29,NOTE,b.on(6,8))
            txt(c,'介质外极化为零，计入表面那一薄层',(1352,801),27,SKY,b.on(5,8))
            eq(c,r'Q_b=-\int_V\nabla\cdot\vec P\,dV',(1349,637),57,1-b.f(6,.78,2.42),b.f(5,2,-.27),{'Q':lower,'P':pend})
            eq(c,r'Q_b=-\oint_S\vec P\cdot d\vec S',(1349,637),58,reach*(1-b.f(8,.63,-.6)))
            spotlight(c,(1193,637),95,STAR,b.sweep(7))
            trace(c,lower,a,EDGE,(b.t-b.m[6]-2.79)/2.54)
        gate=1-b.f(9,.81,.27)
        if move and gate:
            u=b.f(8,.65,-.13)*gate
            eq(c,r'\varepsilon_0\oint_S\vec E\cdot d\vec S',(1160,394),49,u)
            qf=mix(pt(1447,394),pt(1728,394),move)
            eq(c,r'=Q_f',qf,50,u)
            center=mix(pt(1669,394),pt(1483,394),move)+pt(0,135*sin(pi*move))
            eq(c,r'\oint_S\vec P\cdot d\vec S',center,48,u)
            eq(c,'-' if move<.5 else '+',center-[143,0],55,u*(1-sin(pi*move)**8),color=STAR)
        read=b.f(9,.95,-.34)*(1-b.f(10,.61,-.6))
        if read:
            # 法线方向的测量副本。先同起点，再将粉色箭头平移到琥珀色箭头的末端。
            p0=pt(1254,508)
            u=mix(pt(1438,508),p0+[0,67],link)
            guide(c,a,p0,EDGE,read*.51)
            arrow(c,p0,p0+[0,67],E,read,6,19)
            eq(c,r'\varepsilon_0\vec E',p0+[-85,41],40,read)
            arrow(c,u,u+[0,201],POL,read,6,20)
            eq(c,r'\vec P',u+[54,97],42,read)
            arrow(c,(1597,508),(1597,776),DISP,read*link,6,22)
            txt(c,'同一面元  ·  沿外法线投影',(1409,850),28,NOTE,read)
        if link:
            eq(c,r'\oint_S(\varepsilon_0\vec E+\vec P)\cdot d\vec S=Q_f',(1375,342),55,(1-final),b.f(9,2.74,.51),{'E':e,'P':pend,'S':a})
            eq(c,r'\vec D=\varepsilon_0\vec E+\vec P',(1352,572),66,1,b.f(10,2.29,-.11),{'D':a,'E':e,'P':pend})
            eq(c,r'\oint_S\vec D\cdot d\vec S=Q_f',(1352,311),70,final,b.f(11,2.71),{'D':a,'S':s.project(loc),'Q':top0})
            txt(c,'电位移',(1352,721),35,DISP,reveal)
            eq(c,r'\hat n',s.project(start+.62*X-.62*Y)+[54,-11],34,link,color=MILK)
            eq(c,r'\vec D',a+[-57,44],44,reveal)
            spotlight(c,lower,118,SKY,b.sweep(12))
            spotlight(c,pt(1511,572),124,POL,b.sweep(12))
            txt(c,'自由电荷  ·  只算闭合面内的部分',(1352,171),30,NOTE,final)


def response(s,c,b):
    # 表内实测点 (1,3)、(2,6) 用同一把标尺。相同两点本身不证明线性。
    push=b.f(0,3.43,-.46)
    align=b.f(3,2.12)
    measure=b.f(5,1.53,-.39)
    high=b.f(6,1.67,-.06)
    see=b.f(7,1.44,-.19)
    graph_out=b.f(10,1.27,-1.33)
    drawD=b.f(10,2.09,.4)
    factor=b.f(11,2.71,-.37)
    combine=b.f(15,2.28,-.38)
    s.cam(681-106*push,459,133,-.34+.65*push,.12+.05*push,.49+.51*align)
    for j in (-1,1):
        for k in range(3):
            p=j*1.84*X+(1-k)*1.25*Y
            s.shell(p,ONES*.53,STEEL,.29)
            d0=.151*(1+high)*align
            pair_at(s,p,.105,d0,a=fade(align,0,.51))
            s.ball(p,.041,MILK,1-b.f(1,.93,-.89))
    mark=1.43*Y+.22*Z
    s.ball(mark,.048,STAR,push)
    # 正交读数下，两个矢量共享高度零点。母箭头不随右侧标尺移走。
    a1=mark-.57*X
    a2=mark+.57*X
    h=.392*(1+high)
    s.vec(a1,a1-h*Y,E,b.f(1,1.19,-.85),4.9)
    s.vec(a2,a2-h*3*Y,POL,align,4.9)
    s.paint(c)
    slab(s,c,O,2.49,2.09,.84,.86)
    m1=s.project(mark)
    spotlight(c,m1,115,STAR,b.sweep(0))
    focus(c,b,1,m1,131,STAR)
    txt(c,'测量点',(m1[0],m1[1]-105),28,STAR,push*(1-align))
    eq(c,r'E\ \longrightarrow\ 2E',(1378,350),66,b.on(1,2))
    eq(c,r'P\ \longrightarrow\ \mathrm{?}',(1378,514),66,b.on(1,2))
    amp=b.f(2,1.91,1.26)
    txt(c,'线性、各向同性',(1375,209),34,SKY,amp)
    txt(c,'本例选用的材料',(1375,316),28,NOTE,b.on(2,3))
    eq(c,r'\varepsilon_0=1',(1378,408),56,b.on(4,5))
    txt(c,'相对单位',(1378,511),30,NOTE,b.on(4,5))
    eq(c,r'E',(m1[0]-148,m1[1]+24),41,b.on(1,3))
    if align:
        guide(c,s.project(a1),s.project(a2),STAR,.74*align)
        for i,(p,k,col,lab) in enumerate([(a1,1,E,'E'),(a2,3,POL,'P')]):
            tick=s.project(p-k*h*Y)
            if b.f(5,.49,.85+1.17*i)>.5 and high in (0,1) and (not i or high==0 or see>.36):
                lab+='='+str(k*(1+int(high)))
            eq(c,lab,s.project(p)-[0,43],39,align)
            trace(c,s.project(p),tick,col,(b.t-b.m[3]-i*.79)/2.31)
        txt(c,'内部场强与极化同向',(590,842),30,NOTE,b.on(3,4))
        for j in [-1,1]:
            spotlight(c,s.project(j*1.84*X),146,POL,b.sweep(7))
    if measure and graph_out<1:
        opa=measure*(1-graph_out)
        base0=pt(1208,612)
        xstep=177;ystep=48
        arrow(c,base0,base0+[493,0],E,opa,2.4,14)
        arrow(c,base0,base0-[0,339],POL,opa,2.4,14)
        eq(c,'E',base0+[533,0],42,opa)
        eq(c,'P',base0+[-38,-322],42,opa)
        eq(c,'0',base0+[-25,29],30,opa)
        first=b.f(5,1.52,1.1)
        for j,u in [(1,first),(2,see)]:
            tip0=base0+pt(j*xstep,-j*3*ystep)
            p0=base0+pt(j*xstep,0)
            guide(c,p0,tip0,E,opa*u*.75)
            guide(c,tip0,base0+pt(0,-j*3*ystep),POL,opa*u*.76)
            eq(c,str(j),p0+[0,37],36,opa*(high if j==2 else 1),color=E)
            eq(c,str(j*3),base0+pt(-36,-j*3*ystep),36,opa*u,color=POL)
            shine(c,mix(s.project(a2-j*3*.392*Y),tip0,u),STAR,opa*u,7)
        r0=b.f(8,2.18,-.07)
        line(c,base0,base0+pt(2*xstep,-6*ystep)*r0,SKY,opa*r0*.96,3.4)
        eq(c,r'\frac{P}{\varepsilon_0 E}=\frac{3}{1\times1}=\frac{6}{1\times2}',(1337,772),53,opa,b.f(8,3.53,-.24),{'P':base0+[-36,-288],'E':p0})
        eq(c,'=3',(1574,772),54,opa*b.f(9,1.07,-.03),color=STAR)
        name=b.f(9,1.18,.86)
        eq(c,r'\chi_e=',(1077,772),52,name*opa)
        txt(c,'电极化率',(1068,866),29,POL,name*opa)
        trace(c,pt(1081,830),pt(1211,830),POL,(b.t-b.m[9]-1.8)/1.9)
    if graph_out:
        eq(c,r'\vec P=\varepsilon_0\chi_e\vec E',(1370,326),54,graph_out*(1-b.f(12,.81,-.81)),graph_out,{'P':s.project(a2),'E':s.project(a1),'χ':pt(1053,772)})
        expr=r'\vec D=\varepsilon_0\vec E+\varepsilon_0\chi_e\vec E'
        eq(c,expr,(1370,490),53,1-fade(factor,.56,.77),drawD,{'E':s.project(a1),'χ':pt(1385,325)})
        u=b.f(11,1.23,-.32)*(1-fade(factor,.56,.77))
        mark_letters(c,expr,pt(1370,490),53,'Eε',STAR,u)
        expr2=r'\vec D=\varepsilon_0(1+\chi_e)\,\vec E'
        eq(c,expr2,(1370,490-158*b.f(12,1.17,-.73)),57,fade(factor,.71,1)*(1-combine))
        one=b.f(12,1.8,.04)
        eq(c,r'\varepsilon_r=1+\chi_e',(1370,480),55,one,one,{'χ':pt(1423,334)})
        eq(c,r'\varepsilon_r=1+3=4',(1370,623),59,b.on(13,14),b.f(13,1.59,-.27),color=STAR)
        txt(c,'相对介电常数',(1370,566),29,NOTE,one*(1-b.f(13,.42)))
        eq(c,r'\varepsilon=\varepsilon_0\varepsilon_r',(1370,617),59,1,b.f(14,2.59,.02),{'ε':pt(1272,480)})
        txt(c,'这种材料的介电常数',(1370,722),29,NOTE,b.on(14,15))
        eq(c,r'\vec D=\varepsilon\vec E',(1370,792),75,1,combine,{'D':s.project(a1),'ε':pt(1302,617),'E':s.project(a1)})
        # 是同一个 ε₀E。保留一份并把极化矢量分成三份，首尾接合。
        start=pt(390,813)
        for i in range(4):
            pt0=start+[106*i,0]
            u0=fade(drawD,.02,.99) if not i else b.f(11,.71,.33*i)
            arrow(c,pt0,pt0+[106,0],E if not i else POL,u0*(1-.87*combine),5,19)
        arrow(c,start,start+[424,0],DISP,combine,5.5,21)
        eq(c,r'\varepsilon_0 E',(445,881),35,drawD*(1-combine))
        eq(c,'P',(658,881),37,factor*(1-combine))
        eq(c,'D',(604,881),43,combine)
        trace(c,start,start+[424,0],DISP,(b.t-b.m[15]-2.5)/3.61)


def interface(s,c,a=1,y=0):
    # 镜头从极板中央取出的小样，保留有深度的交界面与半透明介质。
    slab(s,c,(y-.588)*Y,1.87,.588,.64,.78*a)
    face(c,square(s,y*Y,1.87*X,.64*Z),SKY,.094*a,.65*a,2.1)
    p=s.project(-1.42*X+y*Y)
    txt(c,'空气  1',p+[-10,-148],28,MILK,a)
    txt(c,'介质  2',p+[-10,148],28,SKY,a)

def pill(s,c,b):
    fit=b.f(0,3.3,-.34)
    zoom=b.f(2,2.34)
    settle=b.f(2,1.57,1.72)
    norm1=b.f(3,1.35,.31)
    bottom=b.f(4,1.28,-.19)
    top=b.f(5,1.33,-.13)
    flat=b.f(6,3.74,.1)
    fac=b.f(7,2.15,-.16)
    free=b.f(8,2.39,.19)
    cancel=b.f(9,1.3,-.37)
    new=b.f(9,1.52,1.12)
    # 放大时小样先贴在上表面，随后连同同一排负电荷一起移向画面中央。
    keep=1-fade(zoom,.06,.35)
    sample_y=1-fade(zoom,.23,.86)
    close=fade(zoom,.16,.46)
    s.cam(575,463-4*zoom,133-12*fit+127*fade(zoom,.30,1),.31-.085*zoom,.17+.09*zoom-.12*flat,.62+.38*zoom)
    old=1.91-.91*fit
    if keep:
        poles(s,gain=fit*keep)
        for k in (1,-1):charge_row(s,k*old,NEG if k>0 else Q,7,2.14,.097,.1,fit*keep)
    height=.389-.367*flat
    center=.034*Z
    if zoom:
        charge_row(s,sample_y,NEG,7,1.48,.042,-.14,close*.88)
    s.vec(-1.2*X+.35*Y,-1.2*X-.35*Y,MILK,norm1,3.2)
    for k,show in ((1,top),(-1,bottom)):
        p=center+k*height*Y+.25*Z
        s.vec(p-.39*X,p-.39*X+k*.346*Y,MILK,show,3.8)
        start=p+.30*X
        s.vec(start+(.219+.18*k)*Y,start-(.219-.18*k)*Y,DISP,show,4.6)
    s.paint(c)
    if keep:
        slab(s,c,O,2.50,old,1.18,keep)
        plates(s,c,a=fit*keep)
        txt(c,'空气',(1034,282),28,NOTE,fit*keep)
        txt(c,'空气',(1034,660),28,NOTE,fit*keep)
        focus(c,b,1,s.project(Y),129,SKY)
        eq(c,r'D_{1n}\ \mathrm{?}\ D_{2n}',(1467,429),57,b.on(1,2))
        txt(c,'比较垂直于界面的部分',(1467,552),29,NOTE,b.on(1,2))
    if zoom:
        if zoom<1:
            p=s.project(sample_y*Y)
            rim(c,p,101+161*zoom,EDGE,span(zoom,.04,1,.24),2.5)
        interface(s,c,close,sample_y)
        slab(s,c,center,.823,height,.473,settle,EDGE)
        txt(c,'正方向向下',(585,874),31,NOTE,norm1)
        txt(c,'小盒跨在两种材料之间',(1430,348),31,EDGE,b.on(2,3))
        eq(c,r'\oint_S\vec D\cdot d\vec S=Q_f',(1430,542),52,b.on(2,3),b.f(2,2.08,.54))
        eq(c,r'D_{in}=\vec D_i\cdot\hat n',(1445,242),52,norm1*(1-b.f(7,.79,-.76)))
        eq(c,r'\hat n',s.project(-1.2*X)+[-45,62],37,norm1,color=MILK)
        for k,show,col in [(-1,bottom,Q),(1,top,SKY)]:
            cen=center+k*height*Y
            poly=square(s,cen,.823*X,.473*Z)
            v0=show*(1-.7*flat)
            face(c,poly,JADE,.19*v0,.95*v0)
            focuspoint=s.project(cen+.25*Z-.39*X)
            if show:
                eq(c,r'\Delta S',s.project(cen+.85*X)+[63,0],34,v0*(1-flat))
                d1=mix(pt(1439,488),pt(1298,464),top) if k==-1 else pt(1575,464)
                expr=r'+D_{2n}\Delta S' if k==-1 else r'-D_{1n}\Delta S'
                alpha=show*(1-fade(fac,.04,.52))
                u=b.f(4 if k==-1 else 5,1.63,-.14)
                eq(c,expr,d1,49,alpha,u,{'D':focuspoint+[149,0],'S':np.array(poly[1])})
                txt(c,'穿出' if k<0 else '穿入',d1-[0,92],30,col,alpha)
                trace(c,focuspoint,focuspoint-pt(0,84*k),col,b.sweep(4 if k<0 else 5))
        if top and fac<1:
            side=[s.project(center+.823*X+u*height*Y+v0*.473*Z) for u,v0 in [(-1,-1),(-1,1),(1,1),(1,-1)]]
            face(c,side,STAR,.27*flat*(1-fac),.93*flat*(1-fac),2.7)
            basepoint=pt(1424,707)
            v0=b.on(6,7)
            block(c,basepoint[0]-107,basepoint[1]+114*height,214,228*height,STAR,.45*v0,STAR)
            guide(c,side[1],basepoint-[107,0],STAR,v0*.62)
            txt(c,'侧面积趋近零',(1424,824),31,STAR,v0*flat)
        if fac:
            expr=r'(D_{2n}-D_{1n})\Delta S'
            basept=pt(1346,378)
            g0=fade(fac,.45,1)*(1-fade(new,.1,.72))
            eq(c,expr,basept,51,g0)
            rhs=r'=\sigma_f\Delta S'
            rhspt=pt(1666,378)
            eq(c,rhs,rhspt,51,g0,free,{'S':s.center})
            mark_letters(c,expr,basept,51,'ΔS',Q,cancel,g0,True)
            mark_letters(c,rhs,rhspt,51,'ΔS',Q,cancel,g0,True)
            txt(c,'自由面电荷密度',(1450,227),30,LILAC,free)
            eq(c,r'\sigma_f',(1280,227),41,free)
            eq(c,r'D_{2n}-D_{1n}=\sigma_f',(1438,370),64,fade(new,.6,1))
            u0=b.f(10,2.75,-.12)
            eq(c,r'\sigma_f=0',(1438,560),54,u0)
            txt(c,'本例界面只有束缚电荷',(1438,642),29,SKY,u0)
            for k in (-1,1):
                pos=s.project(.3*X+k*.24*Y+.25*Z)
                eq(c,r'D_{1n}' if k>0 else r'D_{2n}',pos+[69,-15*k],39,b.f(11,.85,-.17))
                scale_mark(c,pos-[25,49],pos+[-25,49],DISP,.72*b.f(11,.98))
            eq(c,r'D_{2n}=D_{1n}',(1438,797),72,1,b.f(11,1.95,-.19),{'D':s.project(.3*X)})
            trace(c,s.project(.3*X+.51*Y),s.project(.3*X-.51*Y),DISP,b.sweep(11))


def path_dot(c,points,col,t,a=1):
    if not 0<t<1:return
    e=t*(len(points)-1)
    i=int(e)
    xy=mix(points[i],points[i+1],e-i)
    path(c,[*points[:i+1],xy],col,a*.82,3.7)
    shine(c,xy,col,a*span(t,0,1,.06),8)

def tangential(s,c,b):
    turn=b.f(0,3.76,1.83)
    loop=b.f(2,2.53,1.22)
    travel=b.f(3,4.12,.13)
    total=b.f(4,2.49,-.26)
    squeeze=b.f(5,3.54,.06)
    move=b.f(6,1.97,-.18)
    take=b.f(7,1.87,-.15)
    div=b.f(8,1.94,-.14)
    solved=b.f(9,1.58,-.18)
    test=b.f(10,1.78,-.32)
    join=b.f(11,2.53,-.31)
    s.cam(575,459+55*turn,248,.225*(1-turn),.14*(1-turn),1)
    half=.542-.488*squeeze
    h=.28
    x0=-.165*X
    A=x0-h*turn*X+4*h*Y;B=x0;C=B+h*turn*X-h*Y
    s.vec(A,B,E,.97-.58*loop+.50*join,4.8)
    s.vec(B,C,E,.97-.58*loop+.50*join,4.8)
    s.paint(c)
    interface(s,c)
    slab(s,c,O,.823,.022+.22*turn,.473,1-loop,EDGE)
    eq(c,r'\vec E_1',s.project(A)+[-53,9],42,turn)
    eq(c,r'\vec E_2',s.project(C)+[73,41],42,turn*(1-loop+test))
    # 先从真实界面取正剖面，再将薄盒的前缘转成闭合路径。
    txt(c,'沿界面向右',(1415,329),33,SKY,b.on(1,2))
    eq(c,r'E_t\ \mathrm{?}',(1415,472),63,b.on(1,2))
    focus(c,b,1,s.project(B),143,SKY)
    if turn:
        path(c,[s.project(p*X) for p in [-1.87,1.87]],SKY,turn*.74,2.1)
        txt(c,'界面正剖面',(568,881),28,NOTE,turn*(1-fade(test,0,.4)))
    # 一圈的有向电位降。缩短的正是两条侧边。
    corners=[s.project(.986*i*X+half*j*Y) for i,j in [(-1,1),(1,1),(1,-1),(-1,-1),(-1,1)]]
    active=loop*(1-test)
    if active:
        path(c,corners,EDGE,.77*active,2.8)
        for k in range(4):
            p,q0=corners[k:k+2]
            u=fade(loop,.42,1)
            arrow(c,mix(p,q0,.59),mix(p,q0,.73),EDGE,u*active,4,15)
        path_dot(c,corners,STAR,travel)
        rim(c,corners[0],8,STAR,active)
        if 0<travel<1:
            txt(c,'出发点',corners[0]+[-12,-50],27,STAR,span(travel,0,1,.22))
        txt(c,'回到出发点，电位相同',(1411,395),31,NOTE,travel*(1-total))
        eq(c,r'\oint\,\vec E\cdot d\vec\ell=0',(1409,309),64,total*(1-solved))
        if total:
            for j0 in [1,3]:
                p,q0=corners[j0:j0+2]
                line(c,p,q0,STAR,total*(1-squeeze),4.3)
                trace(c,p,q0,STAR,(b.t-b.m[5]-.54*(j0-1))/2.04)
            txt(c,'两侧的路程都趋近零',(1420,523),31,STAR,b.on(5,6))
        if move:
            for j,(lab,k) in enumerate([(r'+E_{1t}\ell',0),(r'-E_{2t}\ell',2)]):
                p,q0=corners[k:k+2]
                u=b.f(6,1.06,j*1.11)
                v0=1 if k else -1
                p0=p+[0,v0*65];p1=q0+[0,v0*65]
                arrow(c,p0,mix(p0,p1,u),STAR,u*active,3.3,19)
                eq(c,r'\ell',p1+[27,0],38,u*active)
                dst=pt(1253+j*261,520)
                eq(c,lab,dst,54,take*(1-fade(div,.1,.41)),take,{'E':s.project(A if not j else C),'ℓ':p1})
                trace(c,p0,p1,STAR,(b.t-b.m[6]-.94*j)/1.88)
            eq(c,'=0',(1682,520),54,take*(1-fade(div,.1,.41)))
        if take:
            # 拷贝同一场矢量到局部，先取投影再传给公式。
            for j,(a0,z0) in enumerate([(A,B),(B,C)]):
                p=s.project(a0);q0=s.project(z0)
                shift=pt(124 if not j else -83,-22 if not j else 138)
                start=p+take*shift
                end=q0+take*shift
                v0=pt(end[0],start[1])
                arrow(c,start,end,E,.49*active*take,3.8,15)
                guide(c,end,v0,NOTE,active*take)
                arrow(c,start,v0,E,active*take,5,17)
                eq(c,r'E_{1t}' if not j else r'E_{2t}',v0+[54,0],37,active*take)
        if div:
            src=r'(E_{1t}-E_{2t})\,\ell=0'
            eq(c,src,(1419,524),55,fade(div,.39,.77)*(1-solved))
            mark_letters(c,src,pt(1419,524),55,'ℓ',Q,b.f(8,.91,1.71),1-solved,True)
        eq(c,r'E_{1t}=E_{2t}',(1410,442),74,solved*(1-test))
    if test:
        # 两支测量副本共用一个比例尺，在交点处首尾相接，归还给界面图。
        txt(c,'界面无自由电荷',(1400,176),29,NOTE,test)
        eq(c,r'\varepsilon_{r1}=1,\quad\varepsilon_{r2}=4',(1400,256),43,test)
        one=87
        tip=pt(1424,685)
        line(c,(1093,685),(1741,685),SKY,.79*test,2.5)
        for i,d in enumerate((4,1)):
            p=tip+([-one,-4*one] if not i else np.zeros(2))
            q0=p+[one,one*d]
            u=p+[one,0]
            arrow(c,p,u,E,test,4.5,17)
            arrow(c,u,q0,LILAC,test,4.5,17)
            eq(c,'1',mix(p,u,.5)+[0,-40],38,test,color=E)
            eq(c,str(d),mix(u,q0,.5)+[47,0],43,test*b.f(10,.79,1.88+i*.73),color=LILAC)
            arrow(c,p,mix(p,q0,join),STAR,join,4.8,21)
            trace(c,p,q0,STAR,(b.t-b.m[11]-i*.93)/1.85)
        eq(c,r'E_{1t}=E_{2t}=1',(578,883),50,fade(test,.38,1))
        eq(c,r'\varepsilon_{r1}E_{1n}=\varepsilon_{r2}E_{2n}',(636,690),42,b.f(10,.94,2.12))
        eq(c,r'1\times4=4\times1',(1420,865),44,b.f(10,1.1,2.95))
        txt(c,'法向电位移相等',(646,763),30,DISP,b.f(10,1.32,2.98))


def bound_layer(s,h=1,y=0,a=1,w=2.13):
    for sign in (1,-1):charge_row(s,y+sign*h,NEG if sign>0 else Q,7,w,.097,.12,a)

def shield(s,c,b):
    setup=b.f(0,3.52,-.63)
    given=b.f(1,2.63,.54)
    pillbox=b.f(2,1.28,-.32)
    go=b.f(2,2.29,.57)
    air=b.f(4,1.88,.22)
    drop=b.f(5,1.68,-.13)+2*b.f(5,1.8,1.81)
    highlight=b.f(6,3.21,-.04)
    ask=b.f(7,.81,-.25)
    spec=b.f(8,1.89)
    med=b.f(9,2.25,-.16)
    exp=b.f(10,2.04,-.2)
    reverse=b.f(11,1.73,1.91)
    total=b.f(12,2.88,-.27)
    s.cam(650,483,121,.42-.23*setup,.2-.112*setup,.66+.25*setup)
    poles(s);bound_layer(s,a=.95)
    mid=(1+go-drop)*Y
    pos=[1.37,0,-1.37]
    for j,y in enumerate(pos):
        f=[air,b.f(6,1.31,.02),b.f(6,1.27,1.16)][j]*(1-reverse)
        start=-1.18*X+(y+.224)*Y
        s.vec(start,start-.448*Y,DISP,f,3.78)
        p0=(y+.224)*Y+.93*X
        g0=(med if j==1 else spec)*(1-reverse)
        s.vec(p0,p0-(.112 if j==1 else .448)*Y,E,g0,2.72)
    # 三份极化在介质表面形成向上的反向场。它与向下的 P 不是同一矢量。
    s.vec(X*.1+.224*Y,X*.1-.112*Y,POL,exp*(1-reverse),4.4)
    for j in range(3):
        x=(j-1)*1.51
        s.vec(x*X-.53*Y,x*X+.53*Y,E,reverse*(1-total),3.96)
        s.vec(x*X+.53*Y,x*X+.18*Y,E,total,4.16)
    s.paint(c)
    slab(s,c,O,2.55,1,1.25)
    plates(s,c,thick=.30)
    hinge=source_wire(s,c,1)
    spotlight(c,hinge,111,STAR,b.sweep(0))
    txt(c,'断开  ·  自由电荷不变',(632,873),30,NOTE,setup)
    txt(c,'相对单位',(1417,209),31,NOTE,b.on(1,3))
    eq(c,r'\varepsilon_0=1,\qquad\sigma_f=4',(1415,351),53,given*(1-b.f(3,.68)))
    trace(c,s.project(-2*X+1.815*Y+1.165*Z),s.project(2*X+1.815*Y+1.165*Z),Q,b.sweep(1))
    if pillbox:
        show=pillbox*(1-highlight)
        slab(s,c,mid,.904,.181,.881,show,EDGE)
        face(c,square(s,mid-.181*Y,.904*X,.881*Z),EDGE,.11*show,.95*show)
        guide(c,s.project(mid+.94*X),pt(1086,518),EDGE,.31*show)
        eq(c,r'E=0',(1393,255),56,b.on(3,5),b.f(3,1.82,.16))
        txt(c,'金属内部',(1210,255),30,NOTE,b.on(3,5))
        spotlight(c,s.project(2.12*Y),111,EDGE,b.sweep(3))
        u=b.f(4,1.18,-.39)
        e1=r'D\,\Delta S=\sigma_f\,\Delta S'
        eq(c,e1,(1412,472),58,b.on(4,5),u,{'S':s.project(mid),'σ':s.project(1.81*Y)})
        mark_letters(c,e1,pt(1412,472),58,'ΔS',Q,b.f(4,1.12,.85),b.on(4,5),True)
        eq(c,r'D=\sigma_f=4',(1412,682),62,b.on(4,5),b.f(4,1.53,2.13),{'D':s.project(-1.1*X+1.5*Y)})
    if drop:
        eq(c,r'\sigma_f=0',(1408,353),51,b.on(5,6))
        txt(c,'两处空气与介质的交界面',(1408,469),30,SKY,b.on(5,6))
        for j,y0 in enumerate(pos):
            u=highlight if not j else b.f(6,.91,j*.85)
            eq(c,r'D=4',s.project(-1.75*X+y0*Y)-[17,0],35,u*(1-reverse))
        eq(c,r'D_{\rm 1}=D_{\rm 2}=D_{\rm 3}=4',(1427,273),52,highlight*(1-reverse))
        txt(c,'沿法线，从上到下三层',(1427,178),29,NOTE,highlight*(1-reverse))
        trace(c,s.project(-1.1*X+1.6*Y),s.project(-1.1*X-1.62*Y),DISP,b.sweep(6))
    if ask:
        eq(c,r'\varepsilon_0=1,\quad\varepsilon_r=4',(1427,409),47,ask*(1-b.f(10,.81,-.8)))
        eq(c,r'E=\frac{D}{\varepsilon}',(1427,566),60,b.on(7,8))
        focus(c,b,7,s.center,136,E)
    txt(c,'长度对照',(1714,468-125*exp),26,NOTE,b.on(8,11))
    for j,(idx,label,formula) in enumerate([(8,'空气',r'E_0=\frac{4}{1}=4'),(9,'介质',r'E=\frac{4}{4}=1')]):
        y=549+159*j-131*exp
        show=b.f(idx,.93)*(1-b.f(11,.54,-.49))
        txt(c,label,(1193,y),29,SKY,show)
        eq(c,formula,(1460,y),55,show,b.f(idx,1.91),{'E':s.project(.79*X+pos[j]*Y)})
        p0=pt(1623,y)
        scale_mark(c,p0,p0+[197*(1 if not j else .25),0],E,show,6)
        for k in range(5):
            mark=p0+[49.25*k,0]
            line(c,mark+[0,10],mark+[0,18],NOTE,.72*show,2)
    scale_mark(c,pt(1623,743),pt(1771,743),POL,b.on(10,11)*exp,6)
    eq(c,r'P=D-\varepsilon_0 E=4-1=3',(1341,743),46,b.on(10,11),exp,{'P':s.project(O)})
    eq(c,r'P=\varepsilon_0(\varepsilon_r-1)E',(1352,853),43,b.on(10,11),b.f(10,1.58,.58))
    eq(c,r'E=E_0/\varepsilon_r',(1443,861),44,b.on(9,10),b.f(9,1.53,.48))
    if reverse:
        for sign in (-1,1):
            anchor=s.project(sign*Y+.12*Z)
            lab=r'\sigma_b=-3' if sign>0 else r'\sigma_b=+3'
            eq(c,lab,anchor-[0,44*sign],37,reverse,color=SKY if sign>0 else Q)
        p=pt(1270,301);end=p+pt(0,344)
        a=mix(pt(1511,645),end,total)
        extra=pt(0,-258)
        txt(c,'自由电荷',(1257,215),28,NOTE,b.f(12,.89,-.56))
        txt(c,'束缚电荷',(1530,215),28,NOTE,reverse*(1-total))
        eq(c,r'E_b=\frac{|\sigma_b|}{\varepsilon_0}=\frac{3}{1}=3',(1438,795),51,reverse*(1-fade(total,.04,.38)),b.f(11,1.92,2.12),{'σ':s.project(Y),'E':pt(1511,387)})
        txt(c,'合场',(1570,215),28,E,fade(total,.83,1))
        arrow(c,p,end,E,b.f(12,.83,-.39),6.3,23)
        eq(c,'4',p+[-47,172],45,b.f(12,.96,-.22),color=E)
        arrow(c,a+pt(19*total,0),a+extra+pt(19*total,0),SKY,reverse,5.6,21)
        eq(c,'3',a+extra*.5+[66,0],45,reverse,color=SKY)
        guide(c,a+extra,a+extra+[272,0],MILK,.55*total)
        arrow(c,(1570,301),(1570,387),E,total,6,24)
        eq(c,r'E=4-3=1',(1443,808),62,1,b.f(12,1.94,1.02))


def voltage(s,c,b):
    trace1=b.f(0,3.81,-.12)
    scale=b.f(1,2.13,-.14)
    rotate=b.f(2,3.27,-.04)
    chart=b.f(3,1.47,-.16)
    slide=b.f(9,3.27,.18)
    grow=b.f(12,2.17)
    gen=b.f(14,1.96,-.15)
    thick=2+grow
    upper=1+.5*slide-grow
    lower=upper+thick
    y=2-upper-thick/2
    s.cam(545,492,116,.237-.19*rotate,.106-.085*rotate,.92+.08*rotate)
    poles(s)
    bound_layer(s,thick/2,y)
    zones=[(0,upper,4),(upper,lower,1),(lower,4,4)]
    # 每个采样箭头的长度都按同一个比例。画尺时由投影得到两个界面的位置。
    starts=[]
    for j,(l,r,k) in enumerate(zones):
        p=(2-.5*(l+r)+.05*k-.11*(1 if j==0 else -1 if j==2 else 0))*Y-.99*X
        starts.append(s.project(p))
        s.vec(p,p-.10*k*Y,E,.92*(1-slide),2.52)
    s.paint(c)
    plates(s,c)
    slab(s,c,y*Y,2.55,thick/2,1.25)
    start=s.project(2*Y)+pt(354,0);end=s.project(-2*Y)+pt(354,0)
    for dep in (0,upper,lower,4):
        k0=mix(start,end,dep/4)
        guide(c,k0-[67,0],k0,LILAC,.77*trace1)
    line(c,start,mix(start,end,trace1),LILAC,.91,3.3)
    shine(c,mix(start,end,trace1),STAR,span(trace1,0,1,.09),8)
    for i in range(5):
        pos=mix(start,end,i/4)
        line(c,pos-pt(13,0),pos+pt(13,0),LILAC,scale,2.5)
        eq(c,str(i),pos+[39,0],32,scale*(1-rotate),color=STAR)
    txt(c,'从正极板出发',(546,836),30,STAR,trace1*(1-rotate))
    for j,(left,right,k) in enumerate(zones):
        v0=scale*(1-b.f(2,.44,-.46))
        mid=mix(start,end,(left+right)/8)
        words=['空气  1 格','介质  2 格','空气  1 格']
        if v0:txt(c,words[j],mid+pt(251,0),27,SKY if j==1 else NOTE,v0*fade(scale,.58,1))
    if rotate:
        basepoint=pt(1072,633);step=161
        direction=pt(sin(pi*rotate/2),cos(pi*rotate/2))
        normal0=pt(-direction[1],direction[0])
        center=mix((start+end)/2,basepoint+pt(step*2,0),rotate)
        length=mix(np.linalg.norm(end-start),4*step,rotate)
        p0=center-.5*length*direction
        p1=center+.5*length*direction
        scale_mark(c,p0,p1,LILAC,rotate,3)
        for i in range(5):
            pos=mix(p0,p1,i/4)
            line(c,pos-9*normal0,pos+9*normal0,LILAC,rotate,2.6)
            eq(c,str(i),pos+34*normal0,32,fade(rotate,.6,1),color=LILAC)
        txt(c,'距离 x',(1804,668),26,LILAC,fade(rotate,.85,1))
        txt(c,'从正极板开始量',(1403,513),28,NOTE,b.on(2,3)*fade(rotate,.82,1))
    if not chart:return
    xs=lambda t:1072+step*t
    yf=lambda e:633-73*e
    arrow(c,(1072,633),(1072,223),NOTE,chart,2.6,14)
    eq(c,'E',(1021,242),44,chart)
    for v1 in (1,4):
        eq(c,str(v1),(1032,yf(v1)),34,chart,color=E)
        guide(c,(1072,yf(v1)),(1721,yf(v1)),E,.28*chart)
    for j,(l,r,k) in enumerate(zones):
        left=xs(l);w=xs(r)-left
        col=E if k==4 else JADE
        height=73*k
        a1=b.f(3,1.69,j*.79)
        midpoint=pt(left+w/2,633)
        if not .99<a1:
            # 尺转至水平后，把场强的拷贝立到对应的小区间。
            moving=mix(starts[j],midpoint,a1)
            v0=pt(sin(pi*a1),cos(pi*a1))
            arrow(c,moving,moving+v0*mix(11.6,73,a1)*k,col,span(a1,0,1,.21),4,16)
        line(c,(left,yf(k)),(left+a1*w,yf(k)),col,a1,3.6)
        for x in (left,left+w):guide(c,(x,633),(x,yf(k)),col,.74*a1)
        s0=b.f(j+4,1.74 if j!=2 else 1.23,-.27)
        block(c,left,633,w*s0,height,col,.35*s0,col)
        if s0 and not slide:
            eq(c,['4','2','4'][j],midpoint-[0,height*.5],43,fade(s0,.84,1),color=STAR)
    eq(c,r'U_a-U_b=E\,\Delta x',(1390,817),55,b.on(3,4),b.f(3,2.02,.15),{'E':starts[0],'x':p1})
    for i in (0,1):
        eq(c,'ab'[i],(xs(i),293),41,b.on(3,4)*b.f(3,.66,.5),color=STAR)
    trace(c,pt(xs(0),341),pt(xs(1),341),STAR,(b.t-b.m[3]-1.52)/2.37)
    txt(c,'顺着场，从 a 到 b 的一段',(1390,732),27,STAR,b.on(3,4))
    for i,src in enumerate([r'4\times1=4',r'1\times2=2',r'4\times1=4']):
        eq(c,src,(1390,816),57,b.on(4+i,5+i),b.f(4+i,1.54,-.14))
    eq(c,r'U=4+2+4=10',(1390,816),60,b.on(7,9),b.f(7,1.97,-.27))
    txt(c,'厚度不变',(542,853),30,NOTE,b.on(8,11))
    focus(c,b,8,s.project(O),181,SKY)
    if slide:
        if not grow:
            # 用同宽的一块面积验证右边减少量与左边增加量相等。
            for t0,t1 in ((3,3.5),(1,1.5)):
                guide(c,(xs(t0),yf(4)),(xs(t0),633),STAR,.62*b.on(9,11))
            shift=fade(b.t,b.m[9]+1.17,b.m[9]+4.78)
            pos=mix(xs(3),xs(1),shift)
            y0=633-134*sin(pi*shift)
            block(c,pos,y0,.5*step,4*73,STAR,.52*span(shift,0,1,.25),STAR)
            eq(c,r'U=4\left(\frac{3}{2}+\frac{1}{2}\right)+1\times2=10',(1390,818),48,b.on(10,12),b.f(10,2.06,-.53))
            if slide==1:
                for j,(l,r,h0) in enumerate(zones):
                    eq(c,[r'\frac{3}{2}','2',r'\frac{1}{2}'][j],(xs(.5*(l+r)),yf(h0)-59),51,b.f(9,.93,3.54),color=NOTE)
        if grow:
            shade=(1-b.f(14,.85,-.48))*grow
            block(c,xs(upper),yf(1),grow*step,3*73,Q,.33*shade,Q)
            eq(c,r'-3',(xs(1),yf(2.5)),52,b.f(13,.91,-.6)*shade,color=STAR)
            eq(c,r'U=10-(4-1)=7',(1390,819),56,b.on(13,14),b.f(13,1.8,-.39))
    focus(c,b,11,s.project(y*Y),144,SKY)
    if gen:
        l0=start;l1=end
        scale_mark(c,l0,l1,LILAC,gen)
        eq(c,'d',mix(l0,l1,.5)+[39,0],43,gen,color=LILAC)
        c0=pt(702,mix(start,end,upper/4)[1])
        c1=pt(702,mix(start,end,lower/4)[1])
        scale_mark(c,c0,c1,EDGE,gen)
        eq(c,'h',mix(c0,c1,.5)+[34,0],42,gen,color=EDGE)
        txt(c,'板间距 d　·　介质厚度 h',(532,858),29,NOTE,gen)
        eq(c,r'U=E_0(d-h)+Eh',(1390,812),60,1,b.f(14,3.65,-.12),{'d':l0,'h':c0,'E':pt(1410,yf(1))})
        for t0,t1,col,delay in ((0,upper,E,0),(lower,4,E,.76),(upper,lower,EDGE,1.6)):
            trace(c,pt(xs(t0),yf(4 if col==E else 1)),pt(xs(t1),yf(4 if col==E else 1)),col,(b.t-b.m[14]-delay)/2.6)


def capacitance(s,c,b):
    fill=b.f(0,3.72,-.18)
    twice=b.f(1,2.48,.82)
    fields=b.f(2,1.32,-.47)
    volt=b.f(3,1.18,-.29)
    ratio=b.f(5,3.24)
    start=b.f(6,2.44,-.53)
    sample=b.f(7,2.96,-.25)
    length=b.f(8,2.89,-.26)
    sub=b.f(9,2.17,-.12)
    cancel=b.f(10,1.12,-.36)
    result=b.f(10,1.41,.97)
    wide=b.f(11,2.26,-.27)
    tall=b.f(12,1.98,-.1)
    vacuum=b.f(13,1.81,-.11)
    restored=b.f(14,2.09,-.36)
    h=2+.45*tall
    w=2.55+.74*wide
    spacing=h-.5*(1-fill)
    s.cam(592,488,116-11*wide,.055+.25*fill,.045+.095*fill+.17*b.on(7,8),.93)
    # 缩放电量时保留原有电荷，在邻近位置添入另一组。
    for k in (-1,1):
        charge_row(s,k*(h-.185),Q if k>0 else NEG,6,w*.75,.106,k*1.18)
    for k in (-1,1):
        for i in range(6):
            p=w*((i-2.5)*.30+.15)*X+k*(h-.185)*Y+k*1.18*Z
            s.charge(p,.107*twice,Q if k==1 else NEG)
        charge_row(s,k*(spacing-.484*fill),NEG if k>0 else Q,7,w*.84,.083,k*1.18,(1-vacuum+restored)*.97)
    e0=.81*(1+twice)*2.55/w
    for i,col in [(-1,DISP),(1,E)]:
        p=i*.71*X+.83*Y
        s.vec(p,p-e0*Y,col,fill*(1-vacuum+restored),4.8)
    s.paint(c)
    slab(s,c,O,w,spacing,1.25,1-vacuum+restored)
    plates(s,c,h,w)
    a=s.project(h*Y);d0=s.project(-h*Y)
    dim=pt(987,a[1]);end=pt(987,d0[1])
    txt(c,'两种表面电荷之间的间隔已放大',(590,874),26,NOTE,fill*(1-vacuum+restored))
    txt(c,'各量分别与自身初值比较',(1415,678),26,NOTE,b.on(1,6))
    if not start:
        txt(c,'完全填满  ·  线性介质',(1409,195),32,SKY,fill)
        scales=[(r'Q',twice,Q),(r'D',fields,DISP),(r'E',fields,E),(r'U',volt,STAR)]
        for j,(lab,val,col) in enumerate(scales):
            u0=b.f(1,.75,-.73)
            y0=289+104*j
            eq(c,lab,(1152,y0),42,u0)
            block(c,1223,y0+12,172*(1+val),24,col,.74*u0)
            if val:
                line(c,(1395,y0-21),(1395,y0+21),MILK,.88*u0,2.4)
                eq(c,r'\times 2',(1644,y0),39,fade(val,.76,1),color=col)
        eq(c,r'\frac{2Q}{2U}\ \mathrm{?}',(1412,793),59,b.on(4,5))
        focus(c,b,4,pt(1559,289),108,Q)
        focus(c,b,4,pt(1559,601),108,STAR)
        eq(c,r'\frac{2Q}{2U}=\frac{Q}{U}=C',(1409,787),57,1,ratio,{'Q':pt(1560,292),'U':pt(1560,602),'C':pt(1739,788)})
        mark_letters(c,r'\frac{2Q}{2U}=\frac{Q}{U}=C',pt(1409,787),57,'2',Q,b.f(5,.71,1.01),cancel=True)
        txt(c,'电容',(1640,788),33,SKY,b.f(5,1.08,2.31))
    else:
        eq(c,r'C=\frac{Q}{U}',(1399,233),57,start)
        u=start*(1-fade(result,0,.49))
        if u:
            # 同面积面元依次点亮，自由电量从面密度累积成整块极板的电量。
            for j in range(4):
                cen=Y*(h+.177)+X*(j-1.5)*w/2
                poly=square(s,cen,w/4*X,1.25*Z)
                v1=b.f(7,.54,.44*j)
                face(c,poly,JADE,.38*v1*u,v1*u,2.54)
                if 0<v1<1:shine(c,s.project(cen),EDGE,sin(pi*v1)*u,9)
            eq(c,'S',(580,132),41,b.f(7,.92,-.13)*u)
            eq(c,r'Q=D\,S',(1387,396),55,u,sample,{'D':s.project(-.71*X),'S':a})
            eq(c,r'U=E\,d',(1387,521),55,u,length,{'E':s.project(.71*X),'d':end})
            scale_mark(c,dim,mix(dim,end,length),LILAC,length*u)
            eq(c,'d',mix(dim,end,.5)+[40,0],43,length*u,color=LILAC)
            trace(c,dim,end,LILAC,b.sweep(8))
            eq(c,r'C=\frac{DS}{Ed}',(1390,725),58,u*(1-fade(sub,.05,.4)),b.f(8,1.32,1.23))
            src=r'C=\frac{\varepsilon E S}{E d}'
            eq(c,src,(1390,725),61,u,sub,{'E':s.project(.71*X),'S':a})
            mark_letters(c,src,pt(1390,725),61,'E',Q,cancel,u,True)
        if result>.45:
            result=fade(result,.45,1)
            eq(c,r'C=\frac{\varepsilon S}{d}',(1399,423),68,result)
            g=1-fade(vacuum,0,.45)
            face(c,square(s,(h+.18)*Y,w*X,1.25*Z),JADE,.33*result*g,.82*result*g)
            scale_mark(c,dim,end,LILAC,g*result)
            eq(c,'d',mix(dim,end,.5)+[47,0],42,g*result,color=LILAC)
            eq(c,'S',(589,134),39,g*result)
            if g:
                txt(c,'电容',(1202,646),31,SKY,g*result)
                block(c,1287,670,307*(w/2.55)*(2/h),47,SKY,.65*g*result)
                scale_mark(c,pt(1287,701),pt(1594,701),NOTE,g*result)
                txt(c,'原值',(1433,760),28,NOTE,g*result)
                trace(c,s.project(-w*X+h*Y),s.project(w*X+h*Y),EDGE,b.sweep(11))
                trace(c,dim,end,LILAC,b.sweep(12))
            eq(c,r'C_0=\frac{\varepsilon_0 S}{d}',(1388,621),55,fade(vacuum,.49,1))
            txt(c,'真空',(1160,621),28,NOTE,fade(vacuum,.49,1))
            eq(c,r'C=\varepsilon_r\frac{\varepsilon_0 S}{d}=\varepsilon_r C_0=4C_0',(1399,817),55,1,b.f(14,3.28,-.36),{'S':a,'C':pt(1399,621),'ε':pt(1456,423)})
            txt(c,'同样的极板与间距',(585,123),29,NOTE,fade(vacuum,.5,1))


def route(pts,u):
    ds=[np.linalg.norm(q-p) for p,q in zip(pts,pts[1:])]
    val=sum(ds)*u
    for k,d in enumerate(ds):
        if val<=d:return mix(pts[k],pts[k+1],val/d)
        val-=d
    return pts[-1]

def triangle_area(c,basepoint,width,height,col,a,rot=0):
    # 在真实屏幕尺度下绕矩形中心旋转副本，面积与角度都不变。
    p=basepoint+pt(width/2,-height/2)
    nodes=[basepoint,basepoint+pt(width,0),basepoint+pt(width,-height)]
    if rot:
        rotm=np.array([[cos(rot),-sin(rot)],[sin(rot),cos(rot)]])
        nodes=[p+rotm@(q-p) for q in nodes]
    face(c,nodes,col,.26*a,.92*a,2.6)

def charging(s,c,b):
    # 外部电源通过外回路搬运正电荷，电荷不穿透绝缘层。
    first=b.f(1,4.39)
    empty=b.f(4,1.36,-.39)
    begin=b.f(4,2.41,1.28)
    chart=b.f(5,2.33,-.08)
    double=b.f(6,2.09,-.14)
    more=b.f(7,2.08,-.42)
    amount=(.50+.09*first)*(1-empty)+.25*begin+.25*double+.5*more
    stack=b.f(8,4.51,.09)
    fine=b.f(9,4.14,-.25)
    copy=b.f(10,2.97,.73)
    join=b.f(11,2.33,-.18)
    one=b.f(12,2.71,-.13);two=b.f(13,2.16,-.17)
    final=b.f(14,1.78,-.81)
    s.cam(615,453,111,.23,.13,.86)
    poles(s,6,gain=sqrt(amount))
    for k in (-1,1):
        charge_row(s,k*1.51,NEG if k==1 else Q,6,2.125,.096,1.175*k,sqrt(amount))
    for x in [-1.46,0,1.46]:
        p=x*X+1.08*Y
        s.vec(p,p-2.16*amount*Y,E,fade(amount,0,.22),4.25)
    start=-2.42*X-2.11*Y;end=-2.42*X+2.11*Y
    pts=[start,start-1.14*X,end-1.14*X,end]
    trips=[first,begin,double,min(1,more*2),max(0,more*2-1)]
    for i,t in enumerate(trips):
        k=(1-b.f(1,.66,4.02)) if not i else span(t,0,1,.19)
        if k:s.charge(route(pts,.105+.79*t),.129*k,Q)
    s.paint(c)
    plates(s,c)
    slab(s,c,O,2.55,2,1.25,.79)
    rail=[s.project(p) for p in pts]
    path(c,rail,NOTE,.53,3)
    mid=mix(rail[1],rail[2],.5)
    rim(c,mid,48,SKY,.88,2.6)
    arrow(c,mid+[0,29],mid-[0,29],SKY,.63,4,17)
    txt(c,'外源',mid-[89,0],26,SKY)
    for t in trips:
        if 0<t<1:shine(c,s.project(route(pts,.105+.79*t)),STAR,span(t,0,1,.17)*.67,3)
    point=s.project(route(pts,.105+.79*first))
    focus(c,b,0,point,98,Q)
    eq(c,'dq',point+[-55,-17],38,1-b.f(1,.62,.64),color=Q)
    eq(c,'dq',point+[-27,-54],38,fade(first,.76,1)*(1-empty),color=Q)
    txt(c,'沿外回路搬运',(545,854),28,NOTE,1-b.f(5,.53,-.62))
    txt(c,'高电位',(605,155),29,Q,1-chart)
    txt(c,'低电位',(618,776),29,SKY,1-chart)
    dim0=pt(981,238);dim1=pt(981,714)
    scale_mark(c,dim0,dim1,STAR,b.f(0,2.13,.72)*(1-chart))
    eq(c,'U',pt(1024,469),43,1-chart)
    trace(c,dim1,dim0,STAR,(b.t-b.m[0]-1.85)/2.91)
    if chart<1:
        arrow(c,(1310,591),(1310,318),STAR,first*(1-empty),5,20)
        arrow(c,(1527,318),(1527,591),E,first*(1-empty),5,20)
        txt(c,'外力',(1310,252),30,STAR,first*(1-empty))
        txt(c,'电场力',(1527,668),30,E,first*(1-empty))
        # 先认出电压是单位正电荷提升的能量，再把这份电量乘回来。
        recall=b.offset(2,1)
        per_unit=b.f(2,1.75,recall+.45)*(1-b.f(3,.61,-.56))
        eq(c,r'\frac{dW}{dq}=U',(1409,824),53,per_unit)
        spotlight(c,point+[-27,-54],91,Q,(b.t-b.m[2]-recall-1.49)/1.75)
        trace(c,dim1,dim0,STAR,(b.t-b.m[2]-recall-3.15)/1.77)
        eq(c,r'dW=U\,dq',(1409,827),62,1-chart,b.f(3,2.55,.02),{'U':dim0,'q':point})
        txt(c,'缓慢搬运  ·  忽略损耗',(1420,160),27,NOTE,b.on(2,4))
        txt(c,'放空，重新充电',(1414,485),31,NOTE,b.on(4,5)*empty)
    if not chart:return
    origin=pt(1115,641);w=539;h=342
    tip=origin+[w,-h]
    arrow(c,origin,origin+pt(w+87,0),Q,chart,2.6,15)
    arrow(c,origin,origin-pt(0,h+125),STAR,chart,2.6,15)
    eq(c,'q',(1786,641),40,chart)
    eq(c,'U',(1066,186),41,chart)
    eq(c,'0',(1088,684),35,chart)
    eq(c,r'U(q)=\frac{q}{C}',(1348,183),50,b.on(6,10),b.f(6,1.76,-.15),{'q':s.project(Y*1.82),'U':dim0})
    for j,stage in enumerate([chart,double,fade(more,0,.51),fade(more,.48,1)]):
        k=(j+1)/4
        p=origin+k*pt(w,-h)
        guide(c,p,origin+[w*k,0],Q,.56*stage*(1-stack))
        guide(c,p,origin-[0,h*k],STAR,.56*stage*(1-stack))
        shine(c,p,STAR,stage*(1-.57*stack),6)
        if j==3:
            eq(c,'Q',(p[0],683),39,stage*(1-span(copy,0,1,.19)))
            eq(c,'U',(1073,p[1]),39,stage*(1-span(copy,0,1,.19)))
    line(c,origin,mix(origin,tip,more),STAR,more,4)
    if chart and not stack:
        txt(c,'横轴为已搬运的电量',(605,851),28,Q,b.on(5,6))
        txt(c,'保持电容不变',(605,851),29,SKY,b.on(6,8))
    if stack:
        # 右端取样。红色角区是上估误差，随着最大步长的减小而消失。
        count=4 if fine<.14 else 8 if fine<.43 else 16 if fine<.69 else 32 if fine<.83 else 80
        area=fade(fine,.83,1)
        err=(1-area)*.47
        if fine<1:
            for j in range(count):
                k=(j+1)/count
                u=fade(stack,j*.198,j*.198+.388) if count==4 else 1
                if u<=0:continue
                dx=w/count
                hh=h*k
                at=mix(s.project(-1.81*Y),origin+pt(j*dx,0),u)
                tip0=at+[dx,-hh]
                face(c,[at,at+[dx,0],tip0,at+[0,-hh+h/count]],WORK,u*.27*(1-area),u*.54*(1-area),1.6)
                face(c,[at+[0,-hh],tip0,at+[0,-hh+h/count]],Q,u*err)
                if j==1 and count==4:
                    eq(c,r'\Delta q',at+[dx/2,44],38,fade(u,.84,1))
        triangle_area(c,origin,w,h,WORK,area)
        eq(c,r'\Delta W_i\approx U(q_i)\,\Delta q',(589,852),48,b.on(8,10),b.f(8,2.15,-.12))
        eq(c,r'W=\int_0^Q U(q)\,dq',(1400,841),56,b.on(9,11),b.f(9,3.03,.18),{'W':origin,'Q':tip+[0,h],'U':tip})
        txt(c,'右端取高，红角是多算的功',(572,766),27,Q,b.on(8,10)*fade(stack,.62,1)*(1-area))
    triangle_area(c,origin,w,h,EDGE,b.f(10,1.31,-.11)*(1-.78*join),pi*copy)
    if copy:
        guide(c,origin-[0,h],tip,EDGE,copy)
        txt(c,'两块等大的三角形',(1398,182),31,EDGE,fade(copy,.95,1)*(1-fade(join,0,.47)))
    if join:
        eq(c,r'W=\frac{1}{2}QU',(1400,838),63,1-fade(final,.05,.49),join,{'Q':origin+[w,0],'U':tip})
        txt(c,'充电图下的面积',(1382,180),30,WORK,fade(join,.55,1))
        clip1=b.on(12,13);clip2=b.on(13,14)
        eq(c,r'Q=C\,U',(575,783),46,clip1)
        eq(c,r'W=\frac{1}{2}(CU)U=\frac{1}{2}CU^2',(574,872),45,clip1,one)
        eq(c,r'U=Q/C',(575,783),46,clip2)
        eq(c,r'W=\frac{1}{2}Q\,\frac{Q}{C}=\frac{Q^2}{2C}',(574,872),45,clip2,two)
        trace(c,origin,origin+pt(w,0),Q,b.sweep(12))
        trace(c,origin+pt(w,0),tip,STAR,b.sweep(13))
        eq(c,r'W=\frac{1}{2}QU=\frac{1}{2}CU^2=\frac{Q^2}{2C}',(967,852),61,fade(final,.62,1))
        if final:
            trace(c,origin,tip,WORK,b.sweep(14))


def compare_model(s,c,openness,slide,show,ratio,flow=0,looking=0,hidefield=0):
    # 同一个已充电的真空初态。开路时只在放稳后读场，避免把边缘瞬态当作均匀场。
    s.cam(656,482,117,.24,.105,.91)
    on=1-openness
    off=5.44*(1-slide)
    for j in range(16):
        x=(j-7.5)*.276
        initial=j%4==1
        if not initial and (j%2==0 and ratio==2):continue
        gain=1 if initial else fade(x-off,-2.63,-2.24)*on
        for sign in [-1,1]:
            p=x*X+sign*1.813*Y+sign*1.175*Z
            s.charge(p,.091*gain,Q if sign>0 else NEG)
    # 板面特写也保留可数性。以真空时四个图标为一份自由电荷。
    bound=(3 if ratio==4 else 2)
    if openness<.5:bound*=ratio
    for i in range(bound):
        x=(i/(bound-1)-.5)*3.98
        for k in [-1,1]:
            p=x*X+1.50*k*Y+1.17*k*Z
            s.charge(p,.086*fade(x-off,-2.60,-2.27)*(1-sin(pi*openness)),NEG if k>0 else Q)
    for j in [-1,0,1]:
        p=j*1.35*X+1.03*Y
        mag=1-(1-1/ratio)*slide*openness
        a=(1-openness*span(slide,.0,1,.28))*(1-hidefield)
        s.vec(p,p-2.06*mag*Y,E,a*(1 if not j else .61),4.73 if not j else 3.1)
    s.paint(c)
    slab(s,c,off*X,2.55,2,1.25,show)
    plates(s,c)
    handle=source_wire(s,c,openness,flow)
    if 0<looking<1:
        # 镜头回看只指向已移入的电荷，避免把一段解释计作第二次充电。
        for k in [-1,1]:
            p0=s.project(-2.13*X+1.813*k*Y+k*1.175*Z)
            p1=s.project(2.08*X+1.813*k*Y+k*1.175*Z)
            trace(c,p0,p1,Q if k>0 else SKY,looking)
    if show:
        eq(c,r'\varepsilon_r='+str(ratio),s.project(off*X-.68*X)+[0,-32],39,show*(1-span(slide,.01,1,.25)))
    if slide and openness:
        guide(c,s.project(1.03*Y),s.project(-1.03*Y),E,slide*.49*openness)
        pos=s.project(-1.03*Y)
        line(c,pos-[21,0],pos+[21,0],E,.67*slide*openness,2)
    return handle

def compare_graph(c,b,closed):
    start,reveal,answer=(9,10,11) if closed else (6,7,8)
    a=b.f(start,1.52,-.16)*(1 if closed else 1-b.f(9,.79,-.36))
    if a<=0:return
    k=b.f(reveal,2.81,-.27)
    finish=b.f(answer,2.56,-.16)
    o=pt(1127,651)
    width,height=139,307
    w=width*(1+3*k if closed else 1)
    h=height*(1 if closed else 1-.75*k)
    arr=pt(w,-h)
    arrow(c,o,o+pt(612,0),Q,a,2.7,15)
    arrow(c,o,o-pt(0,378),STAR,a,2.7,15)
    eq(c,'q',(1785,651),42,a)
    eq(c,'U',(1087,283),41,a)
    eq(c,'0',(1090,697),31,a)
    eq(c,'1',o+pt(width,43),35,a)
    eq(c,'1',o+pt(-44,-height),35,a)
    # 两三角形是同一刻度下两套充电路径的面积，绝非插板轨迹。
    triangle_area(c,o,width,height,SKY,a*(1-k*.57))
    path(c,[o,o+[width,-height],o+[width,0]],SKY,a,3.1)
    if k:
        triangle_area(c,o,w,h,WORK,a*fade(k,.01,.26))
        shine(c,o+arr,STAR,k*a,5)
        if closed:
            guide(c,o+[width,-height],o+arr,STAR,a)
            eq(c,'4',o+[4*width,43],36,a*fade(k,.85,1),color=Q)
        else:
            guide(c,o+[0,-h],o+arr,STAR,a)
            eq(c,r'\frac{1}{4}',o+[-48,-h],41,a*fade(k,.85,1),color=STAR)
    txt(c,'两次充电图  ·  同一刻度',(1418,156),31,NOTE,a)
    for j,(lab,col) in enumerate([('真空',SKY),('充满介质',WORK)]):
        off=pt(1242+229*j,232)
        line(c,off-[40,0],off+[7,0],col,a*(1 if not j else k),4.6)
        txt(c,lab,off+[33,0],27,col,a*(1 if not j else k),0)
    if not closed:
        txt(c,'同样的电量',(1566,387),30,NOTE,a)
        eq(c,r'Q=1',(1566,464),46,a)
        eq(c,r'U=\frac{1}{4}',(1566,569),47,a*k)
    if 0<finish<1:
        trace(c,o,o+[w,0] if closed else o-[0,height],E,finish)
    eq(c,r'W=\frac{1}{2}CU^2' if closed else r'W=\frac{Q^2}{2C}',(637,870),53,a,finish)
    eq(c,r'W:\quad\frac{1}{2}\ \longrightarrow\ 2' if closed else r'W:\quad\frac{1}{2}\ \longrightarrow\ \frac{1}{8}',(1421,831),64,a,finish,{'W':o+.56*arr})

def battery(s,c,b):
    op=1-b.f(0,2.69,.91)
    slab_in=b.f(3,1.37,-.34)
    slide=b.f(4,2.94)
    voltage0=b.f(5,1.76,-.18)
    revisit=b.f(6,3.79,.09)
    charge=b.f(7,2.96,-.15)
    displacement=b.f(8,1.22,-.37)
    handle=compare_model(s,c,op,slide,slab_in,4,slide,revisit)
    spotlight(c,handle,117,STAR,b.sweep(0))
    txt(c,'保持接通',(637,875),31,STAR,b.on(3,9))
    txt(c,'每四个红点表示一份正电荷',(637,875),28,NOTE,b.on(1,3))
    txt(c,'对比实验  ·  换一组相对单位',(1415,231),31,NOTE,b.on(1,3))
    eq(c,r'S=1,\quad d=1,\quad\varepsilon_0=1',(1410,364),47,b.on(1,3),b.f(1,1.3,-.06))
    eq(c,r'C_0=1,\qquad U_0=1',(1410,483),53,b.on(1,3),b.f(1,2.05,1.74))
    eq(c,r'Q_0=C_0 U_0=1',(1410,620),49,b.on(2,3),b.f(2,1.58,-.3))
    eq(c,r'W_0=\frac{1}{2}Q_0 U_0=\frac{1}{2}',(1410,762),51,b.on(2,3),b.f(2,1.89,1.38))
    focus(c,b,3,s.project(O),183,E)
    if slide:
        see=b.f(4,1.5,.62)*(1-b.f(9,.61,-.62))
        txt(c,'电源保持电压',(1412,197),32,STAR,see)
        eq(c,r'U=1,\qquad d=1',(1412,294),51,see)
        eq(c,r'E=\frac{U}{d}=1',(1412,423),56,see,voltage0,{'U':handle,'E':s.center})
        eq(c,r'C=4C_0=4',(1412,570),52,see,b.f(7,1.65,-.47))
        eq(c,r'Q=CU=4\times1=4',(1412,682),51,see,charge,{'Q':s.project(1.815*Y)})
        eq(c,r'D=\varepsilon E=4',(1412,807),54,see,displacement,{'E':s.center})
        spotlight(c,handle,109,STAR,b.sweep(6))
        txt(c,'电源补入的自由电荷',(646,149),28,Q,b.on(6,7))
        if displacement:
            for j in range(4):
                arrow(c,(1632+44*j,810),(1675+44*j,810),DISP,displacement*see,3.5,13)
    compare_graph(c,b,True)

def isolated(s,c,b):
    op=b.f(0,1.61,1.64)
    appear=b.f(1,1.27,-.35)
    slide=b.f(2,3.16,.16)
    handle=compare_model(s,c,op,slide,appear,4,hidefield=b.on(2,5)*slide)
    txt(c,'先断开  ·  电量锁定',(650,871),32,NOTE,b.on(2,6))
    txt(c,'回到同一真空初态',(650,871),30,NOTE,b.on(0,2))
    eq(c,r'C_0=1,\quad U_0=1,\quad Q_0=1',(1448,151),44,b.on(0,6))
    focus(c,b,1,handle,110,STAR)
    spotlight(c,handle,124,STAR,b.sweep(2))
    txt(c,'原场强',(795,584),26,NOTE,b.on(5,9))
    guide(c,s.project(-1.03*Y),pt(734,585),E,b.on(5,9)*.66)
    eq(c,r'C=4',(1417,309),53,b.on(2,6),b.f(2,1.47,1.33))
    eq(c,r'Q=1,\qquad D=\frac{Q}{S}=1',(1417,444),55,b.on(3,6),b.f(3,2.26,-.21),{'Q':s.project(1.815*Y)})
    eq(c,r'U=\frac{Q}{C}=\frac{1}{4}',(1417,605),57,b.on(4,6),b.f(4,2.12,-.21),{'Q':pt(1215,433),'C':pt(1417,309)})
    eq(c,r'E=\frac{U}{d}=\frac{1}{4}',(1417,785),56,b.on(5,6),b.f(5,2.12,-.17),{'U':pt(1417,605),'E':s.center})
    compare_graph(c,b,False)
    if b.t>=b.m[9]:
        txt(c,'充满同种介质',(1429,222),31,SKY,b.f(9))
        eq(c,r'C=4C_0',(1429,338),59,b.f(9))
        for j,(lab,tex) in enumerate([('接通',r'U=1,\quad W=2'),('断开',r'Q=1,\quad W=\frac{1}{8}')]):
            u=b.f(9,1.13,1.36+1.54*j)
            y=517+j*157
            txt(c,lab,(1204,y),29,NOTE,u)
            eq(c,tex,(1515,y),51,u)
        spotlight(c,handle,99,STAR,b.sweep(9))


def check(s,c,b):
    reset=b.f(6,1.23,-.68)
    open0=1 if reset<.5 else 0
    insert=b.f(4,1.64) if open0 else b.f(7,1.72)
    zoom=b.f(8,1.48,-.34)
    interface1=b.f(9,1.09,-.49)
    back=b.f(10,1.51,-.79)
    known=b.f(2,2.84,.3)
    if zoom<.5 or back>.5:
        handle=compare_model(s,c,open0,insert,b.f(0,1.33,-.36),2,insert,0)
        scale=known*(1-b.f(3,.52,-.53))+back
        face(c,square(s,2.185*Y,2.55*X,1.25*Z),JADE,.39*scale,.76*scale,2.5)
        scale_mark(c,pt(912,248),pt(912,715),LILAC,scale)
        eq(c,'d',(954,479),42,scale,color=LILAC)
        eq(c,'S',(642,141),39,scale)
        focus(c,b,1,s.project(2*Y),142,EDGE)
        focus(c,b,3,handle,114,STAR)
        focus(c,b,6,handle,111,STAR)
        txt(c,'真空起点  ·  电容、电压都是一',(649,870),28,NOTE,b.on(0,4))
        txt(c,'回到同一真空初态',(648,869),28,NOTE,b.on(6,7))
        txt(c,'待放入的材料',(1422,155),28,NOTE,b.on(0,2))
        eq(c,r'C=\frac{\varepsilon S}{d}=2C_0',(1443,850),57,1-b.f(4,.59),known,{'S':s.project(2*Y),'d':pt(912,479),'ε':pt(1374,454)})
        sheet0=b.f(4,1.19,.55)*(1-fade(reset,0,.35))
        sheet1=b.f(7,1.19,.47)*(1-zoom)
        eq(c,r'W_0=\frac{1}{2}',(1417,143),45,b.on(3,8)*(1-b.f(4,.79)+fade(reset,.59,1)-b.f(7,.79)))
        for j,(a0,lab,tex,power) in enumerate([
            (sheet0,'断开，电量不变',r'Q=1,\quad U=\frac{1}{2},\quad E=\frac{1}{2}',r'W=\frac{Q^2}{2C}=\frac{1}{4}'),
            (sheet1,'接通，电压不变',r'U=1,\quad E=1,\quad Q=2',r'W=\frac{CU^2}{2}=1')]):
            txt(c,lab,(1430,275),34,STAR,a0)
            eq(c,'C=2',(1430,388),51,a0)
            eq(c,tex,(1430,526),54,a0)
            eq(c,power,(1430,730),60,a0,b.f(7,1.52,2.03) if j else b.f(5,2.18,-.22),{'C':pt(1412,387)})
        if back:
            eq(c,r'C=\frac{\varepsilon S}{d}',(1390,286),68,1,b.f(10,1.79,-.33),{'S':s.project(2*Y),'d':pt(912,481),'ε':s.center})
            for j,(lab,formula) in enumerate([('接通，固定电压',r'E=\frac{U}{d},\quad W=\frac{CU^2}{2}'),('断开，固定电量',r'E=\frac{Q}{\varepsilon S},\quad W=\frac{Q^2}{2C}')]):
                u=b.f(11,.87,j*1.39-.18)
                txt(c,lab,(1399,432+j*227),29,STAR,u)
                eq(c,formula,(1399,535+j*227),54,u)
            spotlight(c,handle,126,STAR,b.sweep(11))
    else:
        polar=b.f(8,2.39,1.26)
        s.cam(629,470,135,.26,.15,.83)
        for i in [-1,0,1]:
            for j in (-1,0,1):
                p=i*1.19*X+j*1.13*Y
                s.shell(p,ONES*.526,STEEL,.32*(1-interface1))
                pair_at(s,p,.113,.22*polar,a=(1-interface1)*fade(polar,0,.52))
        bound_layer(s,1.71,0,b.f(8,1.13,3.95),1.78)
        s.paint(c)
        slab(s,c,O,2.17,1.71,1.02)
        eq(c,r'\vec p=q\,\vec\ell',(1421,301),58,b.on(8,9),polar)
        eq(c,r'\sigma_b=\vec P\cdot\hat n',(1421,522),61,b.on(8,9),b.f(8,1.42,3.71))
        sq=b.f(9,1.61,.09)
        t0=b.f(9,1.65,2.5)
        slab(s,c,1.71*Y,.875,.39-.33*sq,.62,interface1*(1-t0),EDGE)
        eq(c,r'D_{2n}-D_{1n}=\sigma_f',(1391,335),57,1-back,sq)
        coords=[s.project(x*X+(1.71+y0)*Y) for x,y0 in [(-1.38,.249),(1.38,.249),(1.38,-.249),(-1.38,-.249),(-1.38,.249)]]
        path(c,coords,EDGE,t0*.89,3.15)
        path_dot(c,coords,STAR,(b.t-b.m[9]-3.11)/2.08)
        eq(c,r'E_{1t}=E_{2t}',(1391,563),57,1-back,t0)
        txt(c,'静电场',(1391,728),28,NOTE,t0*(1-back))
    for k in (reset,zoom,back):
        if 0<k<1:
            ink(c,NIGHT,sin(pi*k)**4);c.paint()

