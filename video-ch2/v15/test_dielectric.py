"""03 专用自查。从边界条件、分层串联与充电功独立复算，再读交付版 MP4。"""
import ast,json,math,re
from fractions import Fraction as F
import numpy as np
from verify import HERE,output,reportdir,load_srt,clock,movie_data,eq,mathbox
from hotcheck import pixels,pause,glyph

def physics():
    # |p| 取正单位。单个反向、两个等体积样本。
    assert 4*1==4 and 3-1==2 and sum([1]*8)/2==4
    assert all(math.isclose(math.cos(math.radians(deg)),x,abs_tol=1e-13)
               for deg,x in [(0,1),(60,.5),(90,0),(180,-1)])
    assert (1-2)==-1
    # P_y=-3/2+y/4。立方体半边为 a，四侧通量为零。
    for a in [F(1),F(1,2),F(1,8),F(1,32)]:
        upper=-F(3,2)+a/4
        lower=-F(3,2)-a/4
        assert -(upper-lower)*(2*a)**2/(2*a)**3==-F(1,4)
    # 场斜穿界面。切向相同、法向电位移相同，两侧短边的有向积分抵消。
    et,normal,eps=(1,1),(4,1),(1,4)
    assert eps[0]*normal[0]==eps[1]*normal[1]
    for h in [F(1),F(1,6),F(1,48)]:
        v=(normal[0]+normal[1])*h
        assert et[0]+v-et[1]-v==0
    assert F(6,2)==F(3,1)==3 and F(6,2)+1==4
    # 每层看作单位面积的电容，电量同为 4，由三只电容的串联结果独立求电压。
    layers=[]
    for above,inside,below,want in [(1,2,1,10),(F(3,2),2,F(1,2),10),(F(1,2),3,F(1,2),7)]:
        d=[F(x) for x in (above,inside,below)]
        assert sum(d)==4
        caps=[ep/h for ep,h in zip((1,4,1),d)]
        voltage=[4/c for c in caps]
        assert sum(voltage)==want
        fields=[u/h for u,h in zip(voltage,d)]
        assert fields==[4,1,4] and fields[0]-fields[1]==3
        layers.append({'厚度':list(map(str,d)),'电位降':list(map(str,voltage)),'总电压':str(want)})
    # 由最终场能密度 E·D/2 求 W，交叉核对外力积分及两种接法。
    cases=[]
    for epsr in [1,2,4]:
        for connected in [True,False]:
            C=F(epsr)
            E=F(1) if connected else 1/C
            D=C*E
            U=E
            Q=D
            W=D*E/2
            assert Q==C*U and W==C*U**2/2==Q**2/(2*C)
            assert W==({1:F(1,2),2:1,4:2} if connected else {1:F(1,2),2:F(1,4),4:F(1,8)})[epsr]
            assert D-E==Q*(1-1/C)
            cases.append(dict(接通=connected,相对介电常数=epsr,电容=str(C),电压=str(U),电量=str(Q),场强=str(E),电位移=str(D),储能=str(W)))
    err=[]
    for n in [4,8,16,32,80]:
        delta=F(1,n)
        over=sum(i*delta*delta for i in range(1,n+1))-F(1,2)
        assert over==1/(2*F(n))
        err.append(str(over))
    src=ast.parse((HERE/'scene03.py').read_text(encoding='utf8'))
    for call in ast.walk(src):
        if isinstance(call,ast.Constant) and isinstance(call.value,str):
            assert not re.search(r'\d\.\d',call.value),call.value
    return {'三层串联复算':layers,'独立对照':cases,'充电图右端上估误差，取单位电容和单位电量':err}

def check_numbers(movie,data):
    # 植入字形模板只用于检测，坐标与预期算式外部给定。检测输入只取送审 MP4 的解码亮度。
    trials=[
        (1,61.8,r'\vec p=q\,\vec\ell',1403,463,83),
        (2,20.1,'4p',1542,357,50),(2,26.8,'2p',1542,289,50),
        (2,43,r'\frac{8p}{2\,\Delta V}',1636,333,53),
        (3,64.3,r'=nq\ell=P',1585,758,52),
        (4,29.9,r'\ell_\perp=\frac{\ell}{2}',1402,703,52),
        (4,29.9,r'nq\ell_\perp=P\cos60^\circ=\frac{P}{2}',1402,842,53),
        (4,43.5,r'\sigma_b=+P',1504,784,57),
        (4,52.3,r'\sigma_b=-P',1504,784,57),
        (4,56.5,r'\sigma_b=0',1504,784,57),
        (5,35.1,'=-1',1558,494,66),
        (5,69.7,r'\rho_b=-\nabla\cdot\vec P',1396,674,74),
        (6,62.6,r'\oint_S\vec D\cdot d\vec S=Q_f',1352,311,70),
        (7,32.6,'E=1',494,229,39),(7,32.6,'P=3',638,237,39),
        (7,39.95,'E=2',494,229,39),(7,39.95,'P=6',638,237,39),
        (7,50.1,r'\frac{P}{\varepsilon_0 E}=\frac{3}{1\times1}=\frac{6}{1\times2}',1337,772,53),
        (7,50.1,r'\chi_e=',1077,772,52),
        (7,68.2,r'\varepsilon_r=1+3=4',1370,623,59),
        (7,80.4,r'\vec D=\varepsilon\vec E',1370,792,75),
        (8,51.7,r'D_{2n}-D_{1n}=\sigma_f',1438,370,64),
        (8,60.9,r'D_{2n}=D_{1n}',1438,797,72),
        (9,62.7,r'1\times4=4\times1',1420,865,44),
        (10,26.8,r'D=\sigma_f=4',1412,682,62),
        (10,53.9,r'E_0=\frac{4}{1}=4',1460,549,55),
        (10,53.9,r'E=\frac{4}{4}=1',1460,708,55),
        (10,58.45,r'P=D-\varepsilon_0 E=4-1=3',1341,743,46),
        (10,64.74,r'E_b=\frac{|\sigma_b|}{\varepsilon_0}=\frac{3}{1}=3',1438,795,51),
        (10,70.25,r'E=4-3=1',1443,808,62),
        (11,37,r'U=4+2+4=10',1390,816,60),
        (11,55.4,r'U=4\left(\frac{3}{2}+\frac{1}{2}\right)+1\times2=10',1390,818,48),
        (11,68.8,r'U=10-(4-1)=7',1390,819,56),
        (12,68.2,r'C=\varepsilon_r\frac{\varepsilon_0 S}{d}=\varepsilon_r C_0=4C_0',1399,817,55),
        (13,24.7,r'\frac{dW}{dq}=U',1409,824,53),
        (13,30,r'dW=U\,dq',1409,827,62),
        (13,61.5,r'W=\int_0^Q U(q)\,dq',1400,841,56),
        (13,73.1,r'W=\frac{1}{2}QU',1400,838,63),
        (13,88.8,r'W=\frac{1}{2}QU=\frac{1}{2}CU^2=\frac{Q^2}{2C}',967,852,61),
        (14,15.6,r'S=1,\quad d=1,\quad\varepsilon_0=1',1410,364,47),
        (14,16.2,r'W_0=\frac{1}{2}Q_0 U_0=\frac{1}{2}',1410,762,51),
        (14,43.5,r'Q=CU=4\times1=4',1412,682,51),
        (14,46.2,r'D=\varepsilon E=4',1412,807,54),
        (14,62.3,r'W:\quad\frac{1}{2}\ \longrightarrow\ 2',1421,831,64),
        (15,19.9,r'C_0=1,\quad U_0=1,\quad Q_0=1',1448,151,44),
        (15,24.9,r'U=\frac{Q}{C}=\frac{1}{4}',1417,605,57),
        (15,30.3,r'E=\frac{U}{d}=\frac{1}{4}',1417,785,56),
        (15,44.1,r'W:\quad\frac{1}{2}\ \longrightarrow\ \frac{1}{8}',1421,831,64),
        (16,33.2,r'W=\frac{Q^2}{2C}=\frac{1}{4}',1430,730,60),
        (16,44.45,r'W=\frac{CU^2}{2}=1',1430,730,60)]
    hits=[]
    for j,sec,tex,x,y,size in trials:
        a=data[j]['start']+sec
        u,v,r,d=mathbox(tex,size)
        roi=np.s_[int(y+v-5):int(y+d+5),int(x+u-5):int(x+r+5)]
        ref=glyph(lambda c:eq(c,tex,(x,y),size),roi)
        cc=[]
        for t,frame in pixels(movie,a,a+.42):
            z=frame[roi].astype('f');z-=z.mean()
            cc.append(float((z*ref).sum()/max(.01,np.linalg.norm(z))))
        hits.append(dict(时刻=clock(a),预期=tex,检测帧=len(cc),最低相关=round(min(cc),4)))
    return hits

def main():
    movie=output(3).with_suffix('.mp4')
    d=movie_data(3);folder=reportdir(3)
    metrics=physics()
    captions=load_srt(movie.with_suffix('.srt'))
    holds=[pause(movie,title) for _,_,title in captions if '？' in title]
    metrics['RMS静音']=holds
    hits=check_numbers(movie,d)
    metrics['影片字形对照']=hits
    (folder/'独立验算.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')
    print('问题',len(holds),'RMS最短',min(x['rms_pause'] for x in holds),'最长',max(x['rms_pause'] for x in holds))
    print('数值和公式',len(hits),'样本',sum(x['检测帧'] for x in hits),'最低相关',min(x['最低相关'] for x in hits))
    for row in hits:
        if row['最低相关']<.91:print(row)
    assert min(x['最低相关'] for x in hits)>.86
    assert min(x['rms_pause'] for x in holds)>=3.5

if __name__=='__main__':main()

