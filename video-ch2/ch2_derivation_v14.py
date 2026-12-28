"""第二章·静电场 v14。基于 v13 的光学场景，保持同一配音时间轴。
同目录运行 python ch2_derivation_v14.py。帧率 30，声轨 24 kHz 采样定位。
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
NAME="ch2-derivation-v14"
CACHE=v.CACHE.with_name("ch2v14")
SKY="7DD3FC"; LILAC="C4B5FD"; GRAD="FF9AD3"; NOTE="CBD5E1"
v.CODES.update({"ε":NOTE,"ϵ":NOTE,"∇":GRAD})
base.art.font=lru_cache(None)(lambda kind,sz:ImageFont.truetype(str(CACHE/FONT),sz))

# 题目，独立观察秒数，解说。以音频采样点标定动作，所有切点落在整帧上。
LESSONS=[
["库仑力",3.5,[["两个正电荷离得更远，推力会怎么变？",0.33],["盯住箭头的长度，看它怎样随距离缩短。",1.42],["距离加倍，推力从四份降到一份。",0.9],["源电荷加倍，力也加倍。",1.56],["试探电荷加倍，力再翻倍。",0.65],["把右边换成等量的负电荷。",2.5],["力的大小没变，方向却反了。",1.2],["算力的大小，电荷量的乘积要取绝对值。",0.52],["实验表明，力和距离的平方成反比。",0.61],["最后乘上由实验确定的比例常数。",0.35],["在电荷外面画一个球面，把半径记作 r。",1.9],["把球面按经线分成四份，每一份都一样大。",1.6],["每一份的面积，等于一个半径为 r 的圆。",1.5],["所以球面的面积，是四倍圆周率乘半径的平方。",1.1],["半径加倍，每一份里能铺下的小格，变成原来的四倍。",1.2],["记住这里的四倍圆周率，算球面通量时会用到。",1.9]]],
["电场强度",3.5,[["换一颗电量加倍的试探电荷，场会变吗？",0.33],["同一点，推力从一份变两份。",0.33],["把两份推力平分，每单位电荷受力相同。",1.25],["这个比值就叫电场强度。",2.05],["约掉试探电荷量，只剩场源和距离。",1.05],["拿走试探电荷，场还在。",2.1],["换成负电荷，力反向，电荷量也变号。",0.58],["两者相除，测出的场强方向不变。",1.25]]],
["场强叠加",4.15,[["看交点，两颗电荷在这里的合场强指向哪儿？",0.35],["两个场源一样远。",0.33],["左边电量是三倍，场强就是三份。",0.33],["下面电量是四倍，场强就是四份。",0.33],["就在这两支箭头所在的平面合成。",0.33],["留住原箭头，复制第二支。",0.33],["把副本平移到第一支的末端。",0.57],["从共同起点连到终点，就是合场强。",0.9],["连成的斜边，和两条直角边有什么关系？",1.6],["两条直角边分别是三份和四份，斜边就是五份。",2.07]]],
["一束电场线",4,[["距离加倍，每格还剩几根线？",0.33],["把两个截面按同一比例展开。",0.33],["近处，一格穿过四根。",0.65],["远处，选出同样大的一格。",0.65],["只穿一根，场强只剩四分之一。",1.2],["整个大面，一共穿过多少？",4.6],["四格各一根，加起来还是四根。",0.65],["四次加一，就是一乘四。",0.65],["正对电场的小面，场强乘面积就是电通量。",0.65],["近处和远处，这一束的通量相同。",1.55],["换一种画法，多画一倍的线，通量会翻倍吗？",5.52],["线数翻倍，每根只代表原来的一半。",0.65],["画法变了，通量没变。",2.8]]],
["面元投影",3.6,[["只把这块小面倾斜，通量会变吗？",0.33],["沿电场方向看。",0.61],["原来的四格，投影只占两格。",0.33],["回到侧面，看法线。",0.44],["取下面元的一条边，转到侧面看。",0.65],["直角三角形里，投影是斜边乘夹角的余弦。",0.65],["六十度，投影正好减半。",1.7],["给这块小面一个方向，就沿着法线。",1.7],["场强乘投影面积，得到这一小块的通量。",1.2],["这个运算，叫点乘。",3.74],["继续转，通量会怎样？",4.5],["转到九十度，通量变成零。",3.7],["超过直角，电场就从反面穿过。",0.65],["转到一百二十度，通量反向，大小只剩一半。",3.36]]],
["球面通量",3.9,[["整个球面的通量，怎么从一小块算出来？",0.33],["球面各处离中心的电荷一样远。",0.33],["所以各处场强一样大。",0.33],["电场沿外法线，夹角为零。",0.33],["每块的场强乘上面积，再把这些贡献收起来。",2.12],["用同样大的小面，把整个球面铺满。",0.9],["每一块都一样大，一共铺了多少块？",2.6],["提出相同的场强，剩下的就是球面积。",1.09],["代入点电荷的场强。",0.45],["四倍圆周率和半径的平方，正好都能约掉。",0.33],["只剩电荷量除以真空介电常数。",0.33],["我们把这个电荷的总通量记作一份。",1.25]]],
["曲面变形",4.15,[["把球面拉长压扁，总通量会变吗？",0.33],["让这一小块倾斜，边上的线漏过去了。",0.72],["顺着斜面拉长，才重新截住同一束线。",1.8],["把这块面移到两倍远，还能截住整束线吗？",5.15],["有线漏掉了。",0.65],["把投影的长和宽都加倍。",1.5],["投影面积变为四倍，场强剩四分之一。",0.33],["两者相乘，这一束的通量没变。",1.32],["再追踪几束，看看每一束的贡献。",2.7],["所有小束加在一起，总通量也不变。",2.15],["把所有方向都铺满，每一束都有对应的一块。",0.96]]],
["凹面剖切",4.18,[["同一束线穿过三次，会多算吗？",0.33],["沿这束线，过电荷做一个剖面。",0.33],["三个截面大小不同，穿过的却是同一束线。",0.85],["第一次穿出，记正。",0.33],["接着穿入记负，再穿出记正。",0.33],["一进一出抵消，净穿出一次。",0.52],["这里假定点电荷不在积分曲面上。",1.49]]],
["面外电荷",4.46,[["电荷放在面外，它给这个面贡献多少通量？",0.33],["两处法线都朝外。",0.33],["穿入时，电场沿外法线的分量朝里，记负。",0.65],["穿出时，这个分量朝外，记正。",0.65],["近处场强大，穿过的面积小。",0.33],["远处场强小，穿过的面积大。",0.33],["沿着同一根线，把入口和出口一一配对。",3.55],["正负抵消，净通量为零。",0.33],["球里面仍然有电场。",0.33],["只是穿进去多少，就穿出来多少。",1.54]]],
["高斯定律",3.55,[["面内再添一个正电荷呢？",0.33],["一颗一份，两颗两份。",0.33],["再加一颗等量负电荷。",0.33],["有些线止于负电荷，净穿出一份。",0.33],["先单看面外电荷，穿入和穿出抵消。",0.65],["面内的电荷，带着正负号相加。",0.65],["每个面元上，两个来源的场强要先做矢量相加。",1.2],["把面元越分越细，加遍整个闭合面。",1.3],["合场的通量，等于两部分通量相加。",2.7],["面外那一项，进出抵消，等于零。",0.76],["结果等于面内净电荷除以真空介电常数。",0.33],["这就是高斯定律。",4.04],["把两个分场都投到同一条外法线上。",0.65],["两段合起来，正好是合场的法向分量。",1.14]]],
["电场力做功",3.7,[["正电荷顺着电场走，电位怎么变？",0.33],["力顺着位移，做正功。",0.33],["做多少功，电势能就减少多少。",0.66],["每单位电荷的电势能，叫作电位。",0.33],["所以沿着电场走，电位降低。",0.33],["力越来越小，整段的功怎么算？",2.7],["把路程分成四段，用淡色副本重走一遍。",0.8],["每走一段，取出电势能减少的那一份。",4.2],["走得一样远，后面取出的越来越少。",2.5],["四份加起来，就是电场力做的总功。",0.65],["除以电荷量，就得到起点比终点高出的电位。",0.65],["力的方向和走的方向不同，怎么算功？",2.94],["把路程这把尺，移到下方。",0.65],["小段落成底边，场强箭头转成高度。",1.35],["取左端的场强，乘这一小段的长度。",1.4],["估出来是一份，比实际多了五分之一。",1],["另外三段也一样，红色是多算的面积。",1.3],["分成八段，看看误差。",1.65],["再分成三十二段。",1.65],["继续细分，台阶贴上了曲线。",1.25],["每一小步，只有力沿位移的分量做功。",0.65],["换成场强，先沿位移方向投影，再乘步长。",0.76],["沿半径向外，夹角为零，投影就是场强本身。",0.8],["让每一步趋近于零，再把这些面积加起来。",3.1],["在同一点，电荷量加倍，电势能也加倍。",0.65],["平分这两份，看看每单位电荷分到多少。",0.8],["把终点减起点，换成起点减终点，负号就消了。",0.5],["看这两个下标交换了位置。",1.4],["四段的功分别除以电荷量，保留各自的颜色。",0.9],["第一段的实际电位降，是五分之四。",0.9]]],
["从路程到面积",3.7,[["终点一直往远处移，怎样求出起点的电位？",0.33],["看终点，越往外，场强箭头越短。",0.33],["对这颗孤立电荷，我们选无穷远处作零电位。",0.33],["如果把零刻度往上移一格呢？",4.6],["两个读数都少了一份，差还是两份。",1.9],["再把终点推向无穷远，只剩起点的电位。",0.8],["沿半径向外，位移和电场同向。",0.33],["所以每一小段，只要用场强乘这段距离。",0.43],["沿用刚才那条横轴。",0.55],["转动场强箭头，量出曲线的高度。",0.46],["近处高四份。",0.44],["两倍远，高一份。",0.45],["四倍远，只高四分之一份。",0.33],["把各处的高度连成曲线。",0.33],["把终点向右推，面积也跟着增加。",1.2],["一直延伸到无穷远，全部面积就是起点电位。",2.38],["把零刻度移回去，恢复原来的两个读数。",1.48]]],
["点电荷的电位",3.88,[["距离加倍，电位也会只剩四分之一吗？",0.33],["先拿出曲线上三个不同位置的小矩形。",0.65],["每个小段移到两倍远，宽也变成两倍。",1.55],["对应的高度，都缩到四分之一。",1.05],["所以每个小矩形的面积都减半。",1.8],["那么，无穷远那一头怎么数全呢？",4.98],["从一到二，先把这块面积当作一大格。",0.76],["从二到四，只剩半格。",0.65],["从四到八，又减半。",0.65],["八以外的每一块，也照这个规律减半。",1],["把这些小块拼在一起，正好补满剩下的四分之一格。",1.45],["先把终点放在有限远，绿色面积代表什么？",2.7],["终点往右，电位降就多了这一块。",0.85],["把共同的常量提出去，只需要积距离平方的倒数。",0.52],["什么样的函数，求导后正好得到它？",0.6],["看负的距离倒数，它从下往上走，越走越平。",1.9],["在这一点画切线，斜率是正的，正好等于曲线的高度。",1.4],["原函数在终点的值，减去起点的值。",1.1],["剩下的尾部面积，随着终点推远，趋近于零。",1],["所以，从起点到无穷远，总面积和起点距离成反比。",2.18],["用少掉的面积除以宽度，得到这条窄带的平均高度。",0.8],["宽度趋近于零，平均高度就趋近于起点的场强。",2.68],["沿用前面的刻度，常量取四。",2.45],["从一到二，四减二，面积是两份。",2.45],["从二到四，面积是一份。",2.45],["从四到八，是半份。",2.45],["八到无穷远，也是半份。",2.45],["从一算起，共四份，电位就是四。",2.18],["从二算起，还剩两份。",2.12],["从四算起，只剩一份。",2.9],["把这三个电位，按各自的半径点到一张图上。",0.7],["三个点连起来，越远越平，就是距离分之四。",1.3],["现在，让整片面积里的每一条窄带也这样变。",0.96],["变换后的每一块，都落在从两倍远处开始的淡色区域里。",1.3],["逐块重合，总面积也就减半。",1.56],["所以，负的距离倒数就是它的原函数。",1.55],["反过来，起点往右挪一点，面积怎么变？",2.82],["少了这一条，所以电位的变化是负的。",0.92]]],
["等位面与电场",3.88,[["沿同一个球面走，电场力会做功吗？",0.33],["沿半径看，电场始终指向球面外侧。",1.1],["半径相同，电位相同，这就是等位面。",1.12],["所以沿球面走，电场力不做功。",2.06],["同样降低一份电位，哪里走的距离最短？",2.62],["再添一层，让相邻两层都相差一份电位。",0.6],["把半径上的三段距离取下来。",1.2],["最里面只用走三分之一。",0.33],["中间走三分之二。",0.33],["最外面要走两个距离单位。",0.33],["同样的电位降，路越短，平均场强越大。",0.6],["怎样只量出这个点的场强呢？",2.7],["固定半径为二的点，金色箭头是这里的场强。",0.55],["右边这把尺，量的是两点间的平均场强。",1.15],["内侧的点靠近，间距和电位差都缩小。",2.34],["看它们的比值，越来越接近一。",3.55],["取极限，就是这一点的场强大小。",2.58],["在同一点，往哪个方向走，电位升得最快？",2.6],["先向外走，电位下降。",2.55],["沿切线走，电位的一阶变化为零。",2.65],["转向正内侧，电位上升得最快。",0.74],["转完一圈，上升最快的方向，就是梯度方向。",0.65],["箭头的长度，表示每单位路程最大的上升率。",1.39],["电场和电位梯度，为什么恰好反向？",3],["转动这支单位方向箭头，比较两种算法。",0.83],["从梯度的箭头尖端，向选定的方向作垂线。",0.76],["换成电场，沿同一方向投影，再取反。",0.88],["沿半径向外，两种算法都得到负值。",1.97],["沿切线，两边都是零。",2.24],["转出原来的平面，斜向内走。",1.85],["和梯度夹六十度，投影是梯度长度的一半。",2.05],["三个不共面的方向，两列读数一一相等。",0.67],["只把金色箭头的测量副本，绕这一点转动。",0.5],["转过九十度，它和梯度还差一半。",1.7],["再转九十度，它和梯度重合。",0.9],["所以，电场等于电位的负梯度。",0.8],["电场垂直等位面，指向电位降低最快的方向。",3.03],["每走一小步，电场沿切线的分量都是零。",1.33],["回到刚才那一小步，电场力做正功。",0.51],["电位降是起点减终点。",0.9],["要算沿途的变化，得用终点减起点。",1.22],["所以，电位的变化等于每单位电荷做功的相反数。",0.83],["再除以步长，就得到沿这个方向的变化率。",1.34],["三个独立方向的投影都相等，两个矢量就相等。",1.38],["从受力看电场，从穿过曲面的分量看通量。",0.22],["沿路累加得到电位降，反过来求变化率，就找回了电场。",1.09]]]
]

# 镜头编号保留 v10 的动作锚点。插入旁白时按实际播放顺序编排，录音长度决定每个锚点。
# v12：镜头 0 在提问后先说一句观察引导，再进入独立观察期，动作期间不再长时间无声。
WATCH={0:1}
ORDER={1:[0,1,2,3,4,6,7,5],6:[0,1,2,3,4,5,6,7,8,10,9],9:[0,1,2,3,4,5,6,12,13,7,8,9,10,11],10:[0,1,2,24,25,3,4,5,6,7,8,9,26,10,11,20,21,22,27,12,13,28,14,15,16,17,18,19,23],11:[0,1,2,3,4,16,5,6,7,8,9,10,11,12,13,14,15],12:[0,1,2,3,4,27,28,5,6,7,8,9,10,11,12,13,29,14,15,16,30,31,17,18,19,20,21,22,23,24,25,26],13:[0,1,35,2,3,5,4,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,36,37,38,39,40,24,25,26,27,28,29,30,31,41,32,33,34,42,43]}
# v12 在这些镜头里加了句子，播放顺序按新句数重排：镜头 0 末尾加两句，镜头 2 末尾加一句，镜头 5 中间加两句，镜头 10 换序处加一句。
ORDER.update({0:list(range(16)),2:[0,1,2,3,4,5,6,7,8,9],5:[0,1,2,3,4,5,6,7,8,9,10,11],
    10:[0,1,2,24,25,3,4,5,6,7,8,9,26,27,10,11,20,21,22,28,12,13,29,14,15,16,17,18,19,23],
    12:[0,1,2,3,4,32,33,34,5,6,7,8,9,10,11,12,13,14,15,16,35,17,18,19,36,37,20,21,22,23,24,25,26,27,28,29,30,31],
    13:[0,1,37,2,3,5,4,6,7,8,9,10,11,12,13,14,15,16,17,18,19,20,21,22,23,38,39,40,41,42,24,25,26,27,28,29,30,31,43,32,33,34,35,36,44,45]})

def track():
    CACHE.mkdir(exist_ok=True,parents=True)
    # “荷除”连读易错，用语音逗号保留“荷”的四声。
    def spoken(line):return line.replace("净电荷除以","净电荷，除以")
    speech=[spoken(line) for _,_,cues in LESSONS for line,_ in cues]
    assert base.VOICE=="zh-CN-XiaoxiaoNeural"
    for f in [FONT]+[line+".mp3" for line in speech]:
        for name in ("ch2v13","ch2v12","ch2v11","ch2v10","ch2v9","ch2v8","ch2v5","ch2v4"):
            other=CACHE.with_name(name)/f
            if not (CACHE/f).exists() and other.exists():shutil.copyfile(other,CACHE/f)
    if not (CACHE/FONT).exists():
        v.urllib.request.urlretrieve("https://raw.githubusercontent.com/adobe-fonts/source-han-sans/release/OTF/SimplifiedChinese/"+FONT,CACHE/FONT)
    # 未更换旁白的版本沿用已校对的晓晓原始录音和精确切点。
    prior=CACHE.with_name("ch2v13")
    if (prior/"timing.json").is_file() and (prior/"voice.wav").is_file():
        cuts,rows=json.loads((prior/"timing.json").read_text(encoding="utf8"))
        expected=[lines[j][0] for i,(_,_,lines) in enumerate(LESSONS) for j in ORDER.get(i,range(len(lines)))]
        assert expected==[r[2] for r in rows]
        for name in ("timing.json","voice.wav"):shutil.copyfile(prior/name,CACHE/name)
        for ext in (".srt","-narration.txt"):
            src=prior/("ch2-derivation-v13"+ext)
            (CACHE/(NAME+ext)).write_bytes(src.read_bytes().replace(b"v13",b"v14"))
        return
    old=v.LESSONS
    v.LESSONS=[("",speech[0],0,list(dict.fromkeys(speech[1:])),[])]
    try:asyncio.run(v.voices(CACHE))
    finally:v.LESSONS=old
    audio=[];cues=[];script=["静电场　｜　第二章公式的由来　v14　　晓晓"];story=[]
    n=0
    def wait(t):
        nonlocal n
        samples=round(t*SR)
        audio.append(np.zeros(samples,np.float32))
        n+=samples
    for i,(name,d,lines) in enumerate(LESSONS):
        start=n/SR
        script.extend(["",f"{i+1:02}　{name}",""])
        wait([.40,.69,3.02,2.85,2.1,2.64,2.00,2.15,2.44,2.15,1.68,2.0,.55,5.89][i])
        times=[0]*len(lines);ends=times.copy()
        order=ORDER.get(i,range(len(lines)))
        assert sorted(order)==list(range(len(lines)))
        for j in order:
            sentence,pause=lines[j]
            x=base.speech(CACHE,spoken(sentence))
            # 仅在该录音的句中静音内收短停顿，保留已渲染的镜头时长。
            if spoken(sentence)!=sentence and len(x)==96767 and np.max(abs(x[49200:51600]))<.008:
                x=np.concatenate([x[:49200],x[51327:]])
            x*=min(.096/np.sqrt(np.mean(x*x)),.83/max(abs(x)))
            a=n/SR
            audio.append(x);n+=len(x)
            cues.append((a,n/SR+.09,sentence))
            times[j]=a-start;ends[j]=n/SR-start
            script.append(base.stamp(a)+"　"+sentence)
            if j==WATCH.get(i,0) and d:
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
        return span(self.t,self.m[j],min((t for t in self.m if t>self.m[j]),default=self.dur),.6)
    def math(self,c,j,src,links=None,p=(960,822),size=60,until=None,d=1.72,mark=0,delay=0):
        a=(1-self.out)
        if until is not None:a*=1-fade(self.t,self.m[until]-.29,self.m[until]+.05)
        eq(c,src,p,size,a,self.f(j,d,delay),links,mark=mark)


def spotlight(c,p,r,col,phase):
    if not 0<phase<1:return
    a=sin(pi*phase)**2
    halo(c,p,r*(1+.24*a),col,.24*a)
    # 开口光环只作视觉提示，既不代替物理矢量，也不改变场线条数。
    for j in (-1,1):
        w=phase*.87+pi*(j+1)/2
        c.arc(*p,r*(.45+.09*a),w-.81,w+.81)
        ink(c,col,.68*a);c.set_line_width(2.8);c.stroke()

def trace(c,p,q,col,phase):
    if not 0<phase<1:return
    a=span(phase,0,1,.23)
    step=fade(phase,.04,.94)
    d=mix(np.array(p),np.array(q),step)
    line(c,p,d,col,.66*a,4.6)
    halo(c,d,89,col,.29*a)
    shine(c,d,col,a,5)

# 只沿本段已经出现的几何对象扫光。时间取整片秒数，保留原来的答题空隙。
def reading(c,b):
    t=b.start+b.t
    for a,z,col,r,points in FOCI.get(b.i,()):
        if not a<t<z:continue
        l=len(points)
        for j,point in enumerate(points):
            u=(t-a)/(z-a)*(l+.47)-j
            if r:spotlight(c,point,r,col,u/1.47)
            else:trace(c,*point,col,u/1.47)

FOCI={
 0:[(28.6,31.3,SKY,96,[(1078,419)]),(31.35,34,STAR,0,[((1042,419),(743,419))])],
 1:[(82.3,87.74,Q,104,[(550,419),(1078,419)]),(92.4,96.7,STAR,0,[((1078,552),(1162,552)),((1162,552),(1247,552))]),
    (113.1,118.6,SKY,90,[(1078,419),(1024,419),(1170,335)])],
 2:[(127.5,134.4,STAR,99,[(668,479),(943,745),(946,468)]),
    (137.4,141.7,LILAC,0,[((668,300),(946,289)),((1112,745),(1115,468))]),
    (142,145.06,E,0,[((946,468),(1113,462))]),(145.3,148.95,E,0,[((946,468),(949,237))])],
 3:[(225.5,231.4,E,124,[(540,413),(1348,417)]),(228.4,231.5,PHI,0,[((767,544),(997,544))])],
 4:[(245,250.2,EDGE,115,[(871,423),(1453,396)]),
    (304.2,308,Q,128,[(1474,401),(1752,768)]),(308.6,312.3,STAR,0,[((864,915),(1091,915))])],
 5:[(318.2,323.76,EDGE,110,[(1166,370),(1240,337)]),
    (324.4,331.75,LILAC,0,[((960,424),(1161,351)),((960,424),(781,286)),((960,424),(752,543)),((960,424),(1055,633))])],
 6:[(375.6,380.5,EDGE,118,[(892,414),(960,385)]),(385,390.3,Q,111,[(930,390),(1635,440)]),
    (396.5,401.95,EDGE,108,[(881,363),(1634,436)]),(409.6,414.5,STAR,96,[(1635,433),(1415,688),(1631,689)])],
 7:[(436.6,441.4,E,0,[((901,375),(1438,308))])],
 8:[(472.2,477.9,Q,128,[(460,438)]),(474.63,477.9,SKY,132,[(870,435)]),
    (512.3,516.92,E,95,[(929,394),(1229,378)])],
 9:[(568.05,572,STAR,0,[((386,919),(897,919)),((987,919),(1333,919)),((1397,919),(1750,919))]),
    (577.4,582.94,Q,96,[(555,444),(696,444),(837,444)]),(580.6,583.29,PHI,96,[(1406,556)])],
 10:[(586.2,591.24,STAR,0,[((781,517),(1130,517))]),
     (613.5,616.5,WORK,122,[(1521,508)]),(615.8,618.76,STAR,0,[((781,517),(1130,517))])],
 11:[(730.75,736.35,LILAC,0,[((561,344),(561,614)),((779,344),(779,614))]),
     (740.68,745.87,SKY,104,[(1655,258),(1612,567)]),
     (757.7,762.48,LILAC,0,[((1147,460),(1147,584))]),
     (769.65,772.3,SKY,114,[(1410,485)]),(772.4,775.6,E,0,[((583,258),(778,258))]),
     (784.65,792.29,LILAC,0,[((561,335),(561,414)),((779,335),(779,564)),((1215,335),(1215,601))]),
     (799.6,804.75,JADE,0,[((561,619),(1655,619))])],
 12:[(806.12,811.95,LILAC,96,[(561,257),(779,330)]),
     (842,846.83,JADE,0,[((779,615),(1655,615))]),(851.16,856.35,EDGE,117,[(1578,551)]),
     (880.3,885.3,JADE,92,[(486,559),(576,581),(627,599)]),
     (926.5,932.8,LILAC,132,[(472,574),(1059,851)]),
     (987,989.1,SKY,0,[((939,725),(1485,725))]),(991.2,994.2,STAR,0,[((1212,725),(1485,725))])],
 13:[(1032.58,1037.67,EDGE,99,[(1047,470),(1047,392),(1047,470)]),
     (1065.6,1069.01,LILAC,0,[((429,806),(547,806)),((547,806),(783,806)),((783,806),(1491,806))]),
     (1069.25,1072.46,STAR,94,[(783,806)]),
     (1075,1078.52,E,0,[((792,365),(866,365)),((1174,332),(1383,332))]),
     (1079,1083.33,STAR,0,[((1174,433),(1592,433))]),
     (1101.7,1107.37,STAR,111,[(1047,470),(960,876)]),
     (1125.7,1129.05,GRAD,0,[((1047,470),(946,470))]),(1129.07,1131.85,GRAD,0,[((960,876),(1249,876))])],
}

def draw(c,t,data,duration):
    info,lines=data
    b=Cue(info,t)
    c.set_line_cap(cairo.LINE_CAP_ROUND)
    c.set_line_join(cairo.LINE_JOIN_ROUND)
    SCENES[b.i](studio(),c,b)
    reading(c,b)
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
def disk(c,center,r,col,opacity,grids=False):
    if opacity<=0:return
    c.save()
    c.arc(*center,r,0,TAU)
    ink(c,col,.135*opacity);c.fill_preserve()
    ink(c,col,.93*opacity);c.set_line_width(3.15);c.stroke_preserve()
    c.clip()
    if grids:
        for j in range(-5,6):
            for a,d in ((pt(1,0),pt(0,1)),(pt(0,1),pt(1,0))):
                line(c,center+j*39*a-r*d,center+j*39*a+r*d,EDGE,opacity*.43,1.7)
    c.restore()

def lunar_area(s,c,b,r):
    # 正交量尺：球面二角形以 u=(1-y/r)/2、v=经度占比参数化。
    # 两端的面积元同为 πr² du dv。先保留纬带颜色转到等面积矩形，再卷成圆盘。
    t=b.t
    A=s.center
    rad=s.zoom*r
    draw=b.f(10,1.59,.46)
    sectors=b.f(11,1.63,-.32)
    take=b.f(11,1.93,2.48)
    wrap=b.f(12,2.35,-.25)
    fold=b.f(13,.93,-.29)
    grow=b.f(14,2.64,.53)
    scale=b.f(14,.74,-.39)
    hot=b.f(15,1.14,-.51)
    fadeout=1-b.out
    dc=pt(1342,409)
    colors=(EDGE,SKY,LILAC,STAR)
    if not draw:return
    spoke=pt(-.83,-sqrt(1-.83**2))
    end=A+spoke*rad
    line(c,A,mix(A,end,draw),LILAC,.95,3.6)
    shine(c,mix(A,end,draw),LILAC,draw,5)
    eq(c,"r",mix(A,end,.70)+[-13,25],43,draw,color=LILAC)
    if not sectors:return
    # 完整经圈的远侧用细虚线，近侧用实线。
    angle=pi/4+(1-sectors)*.49
    for j in range(4):
        ang=angle+j*pi/2
        back=cos(ang)<0
        vals=np.linspace(-pi/2,-pi/2+pi*sectors,61)
        pts=[A+rad*pt(sin(ang)*cos(q),-sin(q)) for q in vals]
        c.save()
        if back:c.set_dash([5,7])
        path(c,pts,SKY if back else EDGE,.42 if back else .91,1.9 if back else 3.1)
        c.restore()
        if sectors<1:shine(c,pts[-1],STAR,sectors,6)
    u,vv=np.meshgrid(np.linspace(0,1,49),np.linspace(-.5,.5,97),indexing="ij")
    sph=A+rad*np.stack([2*np.sqrt(u*(1-u))*np.sin(pi/2*vv+angle-pi/4),2*u-1],axis=-1)
    def mesh(net,alpha):
        if alpha<.002:return
        for j,col in enumerate(colors):
            lo=j*12;hi=lo+12
            rim=np.concatenate((net[lo],net[lo+1:hi,-1],net[hi,::-1],net[lo+1:hi,0][::-1]))
            face(c,rim,col,.26*alpha)
            path(c,rim,col,.87*alpha,2.6,True)
            row=net[lo+6,54]
            shine(c,row,col,.96*alpha,5)
        for h in range(0,97,12):
            path(c,net[:,h],EDGE,.52*alpha,1.6)
    mesh(sph,sectors*(1-.35*take))
    txt(c,"球面的四分之一",(550,705),29,EDGE,sectors)
    if take and not fold:
        # 以角度 2πt 卷合。ρ²/r²=B²+u/t，故每格面积在卷合全程不变。
        if wrap<.00001:
            xy=np.stack([pi*vv/2,2*u-1],axis=-1)
        else:
            B=(1-wrap)/(4*wrap)
            rho=np.sqrt(B*B+u/wrap)
            phi=TAU*wrap*vv
            xy=np.stack((rho*np.sin(phi),rho*np.cos(phi)-B-1+wrap),axis=-1)
        active=mix(sph,dc+rad*xy,take)
        for i in (0,2,3):
            start=sph[6+12*i,54]
            guide(c,start,active[6+12*i,54],colors[i],.51*span(take,0,1,.18))
        mesh(active,take**.4)
        txt(c,"等面积变形 · 色带一一对应",(1342,128),31,EDGE,take*(1-fold))
        if wrap>.84:
            w=fade(wrap,.84,1)
            line(c,dc,dc+[rad,0],LILAC,w,4)
            eq(c,"r",dc+[rad*.61,-31],42,w,color=LILAC)
            eq(c,r"\pi r^2",(1342,700),58,w,color=STAR)
    if fold and not hot:
        title=fold*(1-scale)
        txt(c,"四份球面 · 四个等面积圆盘",(1340,132),31,NOTE,title)
        for j,col in enumerate(colors):
            k=fold if not j else b.f(13,1.51,.16+.60*j)
            if k<=0:continue
            end=pt(1007+218*j,391)
            center=mix(dc if not j else A,end,k)
            if j:center[1]-=169*sin(pi*k)
            r0=mix(rad if not j else 42,81,k)
            if not j:
                center=mix(center,dc,scale);r0+=81*grow
                disk(c,center,r0,col,1,scale>.93)
            else:disk(c,center,r0,EDGE,fade(k,0,.22)*(1-scale))
            eq(c,r"\pi r^2",end+[0,135],40,fade(k,.86,1)*(1-scale),color=EDGE)
        eq(c,r"4\times\pi r^2=4\pi r^2",(1334,678),56,
           (1-scale)*b.f(13,.83,3.34),color=STAR)
        if scale:
            txt(c,"同一格尺 · 半径加倍",(1342,167),30,NOTE,scale)
            if grow:
                c.save();c.set_dash([5,6])
                c.arc(*dc,81,0,TAU);ink(c,NOTE,.7*grow);c.set_line_width(2.4);c.stroke();c.restore()
            line(c,dc,dc+[81*(1+grow),0],LILAC,scale,4)
            if grow in (0,1):eq(c,"r" if not grow else "2r",dc+[48,-28],41,scale,color=LILAC)
            eq(c,r"\pi (2r)^2=4\pi r^2",(1342,684),54,b.f(14,1.2,3.11),color=STAR)
    if hot:
        txt(c,"球面面积",(1342,270),32,SKY,hot*fadeout)
        eq(c,r"S=4\pi r^2",(1342,390),73,hot*fadeout,color=STAR)
        path(c,[(1122,872),(1122,885),(1173,885),(1173,872)],STAR,.9*hot*fadeout,2.8)
        guide(c,(1306,451),(1141,770),STAR,.57*hot*fadeout)
        spotlight(c,(1135,842),100,STAR,(t-b.m[15]-1.93)/3.4)
        spotlight(c,(1325,390),118,STAR,(t-b.m[15]-.05)/2.48)

def force(s,c,b):
    field=b.i==1
    t=b.t
    swap=0;reverse=False;vis=1
    general=0
    if field:
        a=b.f(3,1.15); orbit=0
        dist=2; src=1
        test=1+b.mov-b.f(3,1.10,-1.18)
        gone=b.f(5,1.55)
        swap=b.f(6,1.05,-.25)*(1-b.f(5,.85,-1.13))
        reverse=swap>=.5;vis=abs(1-2*swap)
    else:
        a=0;orbit=1-fade(t,.2,b.begin-.68)
        dist=1+b.mov
        general=b.f(7,1.02,-1.07)
        src=1+b.f(3,1.1,-1.28)-general
        test=1+b.f(4,1.18,-1.39)-general
        swap=b.f(5,1.42,.27)*(1-b.out)
        reverse=swap>=.5;vis=abs(1-2*swap)
        gone=0
    # v12：镜头 0 末尾以源电荷为心画一个半径为 r 的球面。镜头略拉远并居中，让整个球面入画。
    draw=0;back=0
    BALL=dist  # 球面经过试探电荷，半径就是下面标尺上的 r。
    if not field:
        back=b.f(10,1.46,-1.55)
        draw=b.f(10,2.3,-.18)
    cx,cy,zoom=550,419,264
    if back:
        zoom-=156*back
    s.cam(cx,cy,zoom,-.30*orbit,.14*orbit,1-orbit)
    P=dist*X
    force_len=4*src*test/dist**2
    s.aura(size=1.1*(1-.55*back))
    for i,j in g.CELLS:s.ray(O,3*X+.86*i*Y+.63*j*Z,.36*(1-back),1.24)
    s.charge(O,.203*src**(1/3),Q)
    s.charge(P,.098*test**(1/3)*(1-gone)*(1-back)*vis,'71B5F4' if reverse else Q)
    off=.32*a*(1-gone)*Y
    end=P+X*.32*force_len*(-1 if reverse else 1)
    # 更换符号只交替显隐，两支箭头的模由同一把标尺决定。
    s.vec(P,P+X*.32*force_len,STAR,(1-gone)*(1-swap)*(1-back),5.8)
    if swap:s.vec(P,P-X*.32*force_len,STAR,(1-gone)*swap*(1-back),5.8)
    s.vec(P+off,P+off+.32*X,E,a,3.5)
    if draw>0:
        # 一条经线绕竖轴扫出球面。
        s.shell(O,ONES*BALL,STEEL,.87*draw)
        sweep=b.f(10,1.9,.16)
        meridian=cos(TAU*sweep)*X+sin(TAU*sweep)*Z
        pp=[BALL*(cos(u)*meridian+sin(u)*Y) for u in np.linspace(-pi/2,pi/2,38)]
        for a0,h0 in zip(pp,pp[1:]):
            s.rod(a0,h0,1.9/s.zoom,EDGE,.95*(1-b.f(11,.6,-.62)),0)
    s.paint(c)
    A,B,H=map(s.project,(O,P,end))
    if field:eq(c,"2q" if test>=1.5 else "-q" if reverse else "q",B+[58 if reverse else -58,-43],41,(1-gone)*(1-back)*abs(2*test-3)*vis,color=SKY if reverse else Q)
    if not field:
        transition=abs(2*general-1)
        eq(c,"2Q" if src>=1.5 else "Q",A+[0,-82],44,transition*(1-back))
        signed=("-" if reverse else "")+("2q" if test>=1.5 else "q")
        eq(c,signed,B+[0,-61],42,vis*transition*(1-back),color=SKY if reverse else Q)
        txt(c,'异号相吸' if reverse else '同号相斥',(1334,277),31,STAR,vis*(1-orbit)*(1-b.out)*(1-general))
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
    eq(c,r"2\vec F" if field and test>=1.5 else r"-\vec F" if field and reverse else r"\vec F",H+[(-17 if reverse else 44),29 if field else -40],43,(1-gone)*vis*(1-back))
    st=dist in (1,2) and test in (1,2) and src in (1,2)
    if st:
        value(c,(1590,420),"力的大小" if not field else "受力大小",str(round(force_len)),STAR,(1-gone)*(1-orbit)*(1-general))
    scale_r(c,A[0],679,B[0],(1-orbit)*(1-b.out if field else 1-back),"r="+str(int(dist)) if dist in (1,2) else "")
    bar=pt(B[0],552)
    show=(b.mov*(1-general) if not field else 1-b.f(2,1.12,-.22))*(1-gone)
    guide(c,bar,bar+[338,0],NOTE,show*.78)
    for j in range(5):
        x=bar+[84.48*j,0]
        line(c,x-[0,9],x+[0,9],NOTE,show*.85,2.1)
    line(c,bar,bar+[84.48*force_len,0],STAR,show,5)
    if not field:
        txt(c,"原力  4 份",bar+[-100,0],27,NOTE,show*(1-b.f(3)))
        pulse=b.pulse(2)
        if pulse:
            for j in range(4):
                u=fade(t,b.m[2]+.22*j,b.m[2]+.65+.22*j)*(1-fade(t,b.m[2]+1.3,b.m[2]+2.35) if j else 1)
                line(c,bar+[84.48*j,0],bar+[84.48*(j+1),0],STAR,u*pulse,8)
        for j,(p0,co) in enumerate([(A,Q),(B,Q),(pt(814,679),R),(H,STAR)]):
            u=b.f(7,.58,j*.95) if j<2 else b.f(j+6,.64)
            if u:halo(c,p0,100,co,.35*sin(pi*u))
        if b.pulse(8):
            txt(c,"实验规律",(414,817),31,NOTE,b.pulse(8))
            for i in range(2):
                line(c,(550+264*i,679),(814+264*i,679),LILAC,b.pulse(8),6)
        txt(c,"方向沿连线 · 同号相斥，异号相吸",(1451,586),28,STAR,general*(1-b.out)*(1-back))
        links={"F":H,"Q":A,"q":B,"r":pt((A[0]+B[0])/2,707)}
        b.math(c,7,r"F\propto |Qq|",links,until=8)
        b.math(c,8,r"F\propto\frac{|Qq|}{r^2}",links,until=9)
        b.math(c,9,r"F=k\,\frac{|Qq|}{r^2}\qquad k=\frac{1}{4\pi\varepsilon_0}",links,size=61)
        if draw:lunar_area(s,c,b,BALL)
    else:
        split=b.f(2,1.85,-.3)
        if split:
            for j in range(2):
                start=mix(bar+[j*84.48,0],bar+[0,72*j-36],split)
                end1=start+[84.48,0]
                arrow(c,start,end1,STAR,split*(1-a),5,15)
                eq(c,"q",start+[-32,0],34,split*(1-a))
            halo(c,k+[44,0],80,E,.24*a*(1-b.f(4)))
        links={"E":k,"F":H,"q":B,"Q":A,"r":pt(814,679)}
        b.math(c,2,r"\frac{2F}{2q}=\frac{F}{q}",links,until=3)
        b.math(c,3,r"\vec E=\frac{\vec F}{q}",links,until=4)
        if t>b.m[6]-.32:
            eq(c,r"\vec E=\frac{-\vec F}{-q}=\frac{\vec F}{q}",(960,815),62,1-b.out,b.f(6,2.1),links)
            return
        expr=r"E=\frac{kQq}{r^2q}"
        b.math(c,4,expr,links,(862,822),65,d=1.13)
        eq(c,"Q>0",(555,823),41,b.f(4,.65)*(1-b.out),color=NOTE)
        for symbol,letter,dx,dy,_,(x1,y1,x2,y2) in v.typeset(expr,65)[1]:
            if letter!="q":continue
            frm=pt(862+dx+x1-4,822+dy+y2+2)
            to=pt(862+dx+x2+4,822+dy+y1-3)
            shade=b.f(4,.52,1.21)
            line(c,frm,mix(frm,to,shade),Q,shade*(1-b.out),3.6)
        b.math(c,4,r"=\frac{kQ}{r^2}",links,(1070,822),65,d=1.18,delay=1.93)
        txt(c,"同一点",(854,260),28,NOTE,b.pulse(1))
SCENES.extend([force,force])

def vectors(s,c,b):
    enter=fade(b.t,0,2.75)
    angle=sin(pi*enter)
    turn=b.f(4,1.65)
    k=b.mov
    second=fade(b.t,.61,2.43)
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
    s.vec(P,H,E,(1-.45*diag)*(1-enter+fade(k,.01,.49)),3.75)
    s.vec(P,V,E,fade(k,.51,.99)*(1-.68*shift),3.75)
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
    # v12：先让斜边与两条直角边各自发亮，等观众看出关系，再给出数值。
    if b.pulse(8):
        for q0,co in ((z,E),(h,E),(l,E)):
            halo(c,q0,70,co,.34*b.pulse(8))
    b.math(c,9,r"E=\sqrt{3^2+4^2}=5",{"3":h,"4":l},(1458,512),64)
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

def side_ruler(c,a,z,alpha,side,letter):
    # 标尺贴着截面真边；横线是尺上的端刻度。
    offset=pt(side*38,0)
    for p in (a,z):
        line(c,p+offset-[12,0],p+offset+[12,0],EDGE,alpha,2.6)
        guide(c,p,p+offset,NOTE,.65*alpha)
    line(c,a+offset,z+offset,EDGE,alpha,3.2)
    eq(c,letter,(a+z)/2+offset+[side*55,0],47,alpha,color=EDGE)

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
    # 同一束锥体的全截面边长 L=2Hr，单个参照格的边长 a=2H 保持不变。
    # H 是视锥的半张角正切。不能把单格说成随半径变大的格子。
    if enter and flat<1:
        A0,A1=window(s,1,1,r),window(s,1,-1,r)
        mark=(1-flat)*enter
        side_ruler(c,A0,A1,mark,1,"a" if u==0 else "2a" if u==1 else "L")
        txt(c,"同一束的截面",(1507,384),30,NOTE,mark)
        eq(c,r"L\propto r",(1507,461),51,mark*fade(u,.14,.93),color=EDGE)
        trace(c,A0,A1,EDGE,(t-3.09)/3.78)
    if flat:
        ink(c,NIGHT,.78*flat);c.paint()
        split=b.f(11,1.36,-2.56)*(1-fade(t,b.dur-3.5,b.dur-2.15))
        compare=b.f(3,1.89)*(1-b.f(6,.51,-1.92))
        for idx,rr in enumerate([1,2]):
            x0=542+816*idx
            def place(i,j):
                return mix(window(s,i,j,rr),pt(x0+rr*123*i,420-rr*123*j),flat)
            v.glass(c,g.corners(place),flat)
            if idx:
                line(c,place(-1,0),place(1,0),EDGE,flat,2)
                line(c,place(0,-1),place(0,1),EDGE,flat,2)
            else:
                near=g.corners(place)
                face(c,near,EDGE,.20*max(b.pulse(2),compare))
            for n,(u0,v0) in enumerate(g.CELLS):
                if idx:
                    cell=g.corners(lambda x,y:place((u0+x)/2,(v0+y)/2))
                    light=fade(t,b.m[6]-1.95+.46*n,b.m[6]-1.41+.46*n)
                    face(c,cell,EDGE,.18*light*(1-b.f(8)))
                    if n==0 and compare:
                        path(c,mix(near,cell,compare),STAR,compare**.25,4,True)
                        face(c,cell,JADE,.23*compare)
                mid=place(u0/2,v0/2)
                marker(c,mid,E,flat,11)
                if split:marker(c,mid+[39,0],E,flat*split,10)
                if idx:
                    move=fade(t,b.m[6]-1.7+.48*n,b.m[6]-.59+.48*n)
                    dest=pt(807+n*102,827)
                    eq(c,"1",mix(mid,dest,move),54,move*(1-b.f(7,.55)),color=STAR)
                    if n:eq(c,"+",dest-[51,0],45,move*(1-b.f(7,.55)))
            eq(c,f"r={rr}",(x0,136),41,flat,color=LILAC)
            ruler=fade(flat,.6,1)*(1-b.f(6,.65,.1))
            if ruler:
                side=1 if idx else -1
                side_ruler(c,place(side,1),place(side,-1),ruler,side,"2a" if idx else "a")
                if idx:
                    l0=place(1,0)+[38,0]
                    line(c,l0-[11,0],l0+[11,0],EDGE,ruler,3.4)
                    hold=ruler*b.f(3,.62)
                    eq(c,"a",place(-.5,0)+[0,35],36,hold,color=STAR)
                    trace(c,place(-1,1),place(0,1),STAR,(t-b.m[3])/2.32)
            if not idx:
                eq(c,r"L\propto r",(884,228),43,ruler,color=EDGE)
            show=flat*b.f(3 if idx else 2,.52,1.48 if idx else -.4)
            txt(c,("1 格    1 根" if compare>.04 else "4 格    共 4 根") if idx else "1 格    4 根",
                (x0,721),31,EDGE,show*(1-b.f(10,.52,-.54))*(1-span(t,b.m[6]-1.97,b.m[6]+1.05,.25)))
            txt(c,"8 根    每根半份" if split==1 else "4 根    每根一份",(x0,721),30,STAR,
                flat*b.f(10,.75)*(1 if split in (0,1) else 0))
        txt(c,"同样大的一格",(880,340),29,NOTE,flat*b.f(2)*(1-b.f(5)))
        arrow(c,(734,410),(1041,410),LILAC,flat,3.2,17)
        eq(c,r"\frac{E_2}{E_1}=\frac{1}{4}",(884,515),53,flat*(1-b.f(10,.52,-.6)),b.f(4,1.28))
        links={"S":pt(1358,653),"E":pt(884,501),"Φ":pt(542,552),"1":pt(807,827),"4":pt(1113,827)}
        b.math(c,7,r"1\times4=4",links,(960,832),63,until=8,d=1.14)
        b.math(c,8,r"\Delta\Phi\approx E\,\Delta S",links,(960,832),65,until=9)
        b.math(c,9,r"4\times1=1\times4\qquad \Delta\Phi_1=\Delta\Phi_2",links,(960,834),57,until=10)
        fixed=flat*b.f(10,.86)
        txt(c,"同一束 · 总通量",(882,494),27,NOTE,fixed)
        block(c,767,552,230,16,PHI,.87*fixed,SKY)
        txt(c,"线数 × 每根权重",(879,603),25,STAR,fixed)
        eq(c,r"4\times1=8\times\frac{1}{2}",(960,836),58,split,b.f(11,1.4),{"8":pt(1358,420)})
    scale_r(c,s.center[0],788,s.project(r*X)[0],(1-b.f(1,.85))*enter,
            "r=1" if u==0 else "r=2" if u==1 else "")

def projection(s,c,b):
    t=b.t; enter=fade(t,0,2.27)
    front=b.f(1,1.72)-b.f(3,1.78)
    ninety=b.f(11,1.64,-2.03)
    past=b.f(12,1.94,-2.37)
    theta=pi/3*b.mov+pi/6*(ninety+past)-pi/3*fade(t,b.dur-2.22,b.dur-.12)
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
    if enter<.19:v.cell(c,lambda i,j:window(s,i,j,2),1-fade(enter,0,.19),1)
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
        g.arc(c,s,P,.20,theta,STAR,alpha)
        if b.mov==1 and ninety in (0,1) and past in (0,1) and t<b.dur-2.22:
            eq(c,str(round(theta*180/pi))+r"^\circ",p+[115,-119],40,alpha)
    # 以面元的半边为斜边，按实际尺寸转出侧视测量三角形。
    measure=b.f(4,1.61)*(1-fade(t,b.dur-2.8,b.dur-2.26))
    if measure:
        origin=pt(1586,736)
        copy=[origin,origin+pt(-sn,-co)*255,origin+pt(0,-co)*255]
        source=[s.project(plate(1,0)),s.project(plate(1,1)),s.project(plate(1,0)+H*co*Y)]
        pick=b.f(4,.76,-.38)
        line(c,source[0],source[1],STAR,span(t,b.m[4]-.35,b.m[5],.41),6)
        D,J,K=[mix(x,y,measure) for x,y in zip(source,copy)]
        guide(c,source[1],J,STAR,.67*pick*(1-b.f(5)))
        line(c,D,J,EDGE,pick,5)
        path(c,[D,J,K],JADE,measure,3.6)
        line(c,J,K,NOTE,.92*measure,2)
        line(c,D,K,Q if co<0 else SKY,measure,5)
        # 角度从固定的朝上零度射线量起；保留钝角的负投影。
        for i in range(14):
            line(c,D-[0,18*i],D-[0,18*i+10],MILK,.9*measure,2.5)
        arrow(c,D-[0,231],D-[0,262],MILK,measure,2.7,12)
        eq(c,r"0^\circ",D+[49,-216],38,measure,color=NOTE)
        guide(c,D-[268,0],D+[25,0],NOTE,.41*measure)
        if co<-.02:arrow(c,D,K,Q,measure,5.5,15)
        if abs(co)>.09:
            v0=pt(0,12 if co>0 else -12)
            path(c,[K-[12,0],K+v0-[12,0],K+v0],STAR,measure,1.9)
        arc0=[D+82*pt(-sin(z),-cos(z)) for z in np.linspace(0,theta,69)]
        face(c,[D]+arc0,STAR,.115*measure)
        path(c,arc0,STAR,measure,3.5)
        arrow(c,arc0[-5],arc0[-1],STAR,measure,2.3,9)
        fixed=b.mov==1 and ninety in (0,1) and past in (0,1)
        lab=str(round(theta*180/pi))+r"^\circ" if fixed else r"\theta"
        eq(c,lab,D+([-70,-80] if co>.1 else [-99,-78]),38,measure,color=STAR)
        eq(c,"a",mix(D,J,.65)+[-43,26 if co>=0 else -37],36,measure,color=JADE)
        proj=r"-\frac{a}{2}" if past==1 else "0" if abs(co)<1.e-6 else r"a\cos\theta"
        eq(c,proj,mix(D,K,.5)+[106,0],50,measure*b.f(5),color=Q if co<0 else SKY)
        txt(c,"侧视 · 有向投影",(1736,460),27,NOTE,measure)
    links={"S":A.mean(axis=0),"E":h,"n":k,"θ":p+[111,-90],"Φ":B.mean(axis=0)}
    b.math(c,5,r"S_\perp=S\cos\theta",links,(910,825),58,until=6)
    b.math(c,6,r"S_\perp=\frac{S}{2}",links,(910,825),59,until=7)
    b.math(c,7,r"d\vec S=\hat n\,dS",links,size=62,until=8,d=1.24)
    b.math(c,8,r"d\Phi=E\,dS\cos\theta",links,size=62,until=9)
    b.math(c,9,r"d\Phi=E\,dS\cos\theta=\vec E\cdot d\vec S",links,size=62,until=10)
    for j,label,at in [(0,r"+\frac{1}{2}",b.f(10,.42)*(1-ninety)),(1,"0",ninety*(1-past)),(2,r"-\frac{1}{2}",past)]:
        if at:
            eq(c,r"\frac{d\Phi}{E\,dS}=\cos\theta="+label,(916,827),60,at**5*(1-fade(t,b.dur-2.92,b.dur-2.33)))
    if past:
        face(c,B,Q,past*.25*measure)
        txt(c,"反向穿过",(1408,325),29,Q,past*measure)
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
    s.shell(O,ONES,STEEL,fade(t,.9,2.9))   # v13：球面等相机就位后再出现，避免贴左缘。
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
        eq(c,"r",mix(s.center,p,.68)+[19,0],37,a*(1-b.f(4,.56,-.51)),color=LILAC)
        if b.pulse(2):halo(c,s.project(k),45,E,b.pulse(2)*.43)
    A=s.center;d=dirs[0];B=s.project(d);K=s.project(d*1.42)
    eq(c,"Q",A+[-58,48],43,enter)
    eq(c,r"\vec E",K+[35,6],45,enter)
    eq(c,r"dS",B+[31,53],37,enter*(1-b.f(1)))
    txt(c,"等距   场强同大",(462,382),29,E,b.f(2)*(1-b.out))
    txt(c,"外法线与电场同向",(1497,380),28,JADE,b.f(3)*(1-b.out))
    eq(c,r"\theta=0^\circ",(1497,457),47,b.f(3)*(1-b.out))
    gather=b.f(4,4.05)
    if gather and not b.f(5,.82):
        for j,d0 in enumerate(dirs):
            q0=s.project(d0)
            f0=fade(gather,j*.226,j*.226+.301)
            if f0:
                dest=pt(633+j*195,743)
                glow=sin(pi*f0)
                halo(c,q0,66,JADE,glow*.39)
                pos=mix(q0,dest,f0)
                eq(c,fr"E\Delta S_{j+1}",mix(pos,pt(960,797),b.f(5,.8)),39,
                   min(1,4*f0)*(1-b.f(5,.75)))
                if j:eq(c,"+",dest-[100,0],33,f0*(1-b.f(5,.52)))
        eq(c,r"+\cdots",(1394,743),39,fade(gather,.82,1)*(1-b.f(5,.6)))
    # v12：句 5 用同样大的小面把整个球面铺满，并保持到镜头结束；4πr² 出现时球面上确实铺着小面。
    cover=b.f(5,2.9,.2)
    if cover>0:
        for normal,quad,dist in g.facets():
            if normal@s.view[2]<.05:continue
            k=fade(cover,.86*dist,.86*dist+.16)
            if k>0:
                poly=np.array([s.project(vv) for vv in quad])
                live=1 if k>=1 else sin(pi*k)
                face(c,poly,JADE,.16*live);path(c,poly,EDGE,.78*live,1.5,True)
        # 几块小面轮流发亮，提示它们一样大；句 6 保持期间继续轮流闪，画面不空转。
        for j,dd in enumerate([X,norm(Y+Z),norm(-X+.6*Y),norm(-Y-.4*Z+.3*X)]):
            halo(c,s.project(dd),44,JADE,.42*span(t,b.m[5]+.5+j*.42,b.m[5]+1.4+j*.42,.3))
        if b.f(6):
            for j,dd in enumerate([X,norm(Y+Z),norm(-X+.6*Y),norm(-Y-.4*Z+.3*X)]):
                u0=span(t,b.m[6]+.4+j*1.15,b.m[6]+1.5+j*1.15,.4)
                if u0:
                    quad0=v.g.corners(lambda uu,vv: s.project(dd*1.0+uu*.30*(norm(np.cross(dd,Y) if abs(dd@Y)<.99 else Z))+vv*.30*Y))
                    face(c,quad0,JADE,.40*u0)
                    halo(c,s.project(dd*1.06),60,JADE,.5*u0)
    links={"E":K,"S":B,"Σ":B,"∑":B,"Q":A,"Φ":B,"r":mix(A,B,.5)}
    b.math(c,4,r"\Phi=\sum_i E\,\Delta S_i",links,(960,855),until=5,delay=3.45,d=1.18)
    # 句 6 提问时先把求和项点亮，句 7 再给出球面积。
    if b.pulse(6):
        halo(c,pt(960,855),150,JADE,.16*b.pulse(6))
    b.math(c,7,r"\Phi=E\sum_i\Delta S_i=E\,4\pi r^2",links,(960,855),until=8)
    end=1-b.f(10,.32,-.32)
    u=b.f(8,1.54)
    eq(c,r"\Phi=\frac{Q}{4\pi\varepsilon_0 r^2}\times4\pi r^2",(960,821),66,end,u,links,mark=b.f(9,1.5,.21))
    if end and u:
        # v13：代入时分子分母的两个 4πr² 各自发亮，约去时相向靠拢后一起消失。
        w,items=v.typeset(r"\Phi=\frac{Q}{4\pi\varepsilon_0 r^2}\times4\pi r^2",66)
        fours=[(960+it[2],821+it[3]) for it in items if it[0]=="4"]
        if len(fours)>=2:
            lo,hi=pt(*fours[0]),pt(*fours[1])
            meet=mix(lo,hi,.5)
            light=b.f(9,.8,.2)
            away=b.f(10,1.3,.3)
            for q0 in (lo,hi):
                pos=mix(q0,meet,away)
                halo(c,pos+[40,10],52,STAR,.34*light*(1-away*.85))
                if away>0 and away<1:
                    line(c,q0+[40,10],pos+[40,10],STAR,.5*sin(pi*away),2.2)
    if b.m[9]<=t<b.m[10]:
        j=b.f(9,1.36)
        for z in [K,s.project(-Y)]:
            if j<1:eq(c,"r^2",mix(z,pt(960,720),j),44,sin(pi*j),color=LILAC)
    b.math(c,10,r"\Phi=\frac{Q}{\varepsilon_0}",links,size=73)
    value(c,(460,530),"总通量","1",PHI,b.f(11,.75)*(1-b.out))
SCENES.append(sphere)
# x = a * b.x + shear * y，单位球 b 被拉伸、剪切。
def deform(s,c,b):
    t=b.t
    first=fade(t,0,1.92)
    # 先倾斜；再向外移动，保留旧大小，直至投影面积真的补足。
    lean=(1.19-.47*b.f(3,1.57,-1.59))*b.mov
    repair=b.f(2,2.38,.09)
    ratio=(1+lean*lean)**-.5
    coverage=mix(ratio,1,repair)
    detail=b.f(1,1.56,-5.15)*(1-b.f(3,1.57,-1.59))
    pull=fade(t,b.ends[3]+2.48,b.m[4]-1.24)
    r=1+pull
    enlarge=b.f(5,2.5,.08)
    span0=1+enlarge
    multi=b.f(8,3.95)
    focus=b.f(1,1,-3.48)*(1-b.f(8,.95,-1.2))
    s.cam(960-235*first,424+26*detail,248-18*first+53*detail,.14-.85*first-.34*detail,.14+.12*first,.23+.42*first,tilt=lean)
    s.charge(O,.184,Q)
    s.shell(O,np.array([r,1.,1.]),STEEL,1)
    s.aura(size=.93,a=.49)
    def point(i,j):
        t0=X+(i*Z+j*Y)*.18
        # 逆变换求光线与剪切椭球的精确交点
        return t0/np.linalg.norm([(1-lean*t0[1])/r,t0[1],t0[2]])
    rayoffset=.72
    for i,j in g.CELLS:
        d=X+.18*rayoffset*(i*Z+j*Y)
        s.ray(O,d*2.85,first*(.97 if i>0 else .62)*(1-.4*multi),1.8)
    def surface(d):
        return d/np.linalg.norm([(d[0]-lean*d[1])/r,d[1],d[2]])
    samples=[(P0,fade(multi,j*.26,.26*j+.26)) for j,P0 in enumerate(
        [norm(-X+.11*Y+.22*Z),norm(-.44*X-.93*Y+.62*Z),norm(.18*X+Y+.51*Z)])]
    for d0,amount in samples:
        s.ray(O,1.40*surface(d0),amount,2.0)
    P=X*r;H=P+X*.83/r**2
    s.vec(P,H,E,first,4.3)
    s.vec(P,P+.51*norm(X-lean*Y),JADE,first*lean,3)
    s.paint(c)
    A=s.center;B=s.project(P)
    def patch(i,j):
        return s.project(point(i*span0/r,j*coverage*span0/r))
    v.glass(c,g.corners(patch),first)
    old=g.corners(lambda i,j:s.project(X+.18*(i*Z+j*Y)))
    path(c,old,SKY,pull*(1-multi)*.86,2.1,True)
    caught=coverage*span0/r>=rayoffset
    for i,j in g.CELLS:
        shine(c,s.project(point(i*rayoffset,j*rayoffset)),E if caught else Q,first,6)
    eq(c,"Q",A+[-54,55],43)
    if detail:
        # 切平面内放大同一条边，短边保持不变，长边补到原长 / cosθ。
        ends=[patch(1,k) for k in (-1,1)]
        line(c,*ends,STAR,detail,5)
        for j in (-1,1):
            p=s.project(point(1,j*ratio))
            shine(c,p,NOTE,detail,4)
            guide(c,p,ends[(j+1)//2],STAR,detail)
        txt(c,"斜面拉长" if repair else "面积不变 · 先倾斜",(897,153),30,STAR,detail)
        eq(c,r"dS'\cos\theta=dS",(900,831),59,repair*detail,b.f(2,1.55,1.22),{"S":B})
    if multi:
        # 对同一个方向网格逐带取交点，覆盖整个闭合面，背侧保留低亮轮廓。
        cover=b.f(10,3.66)
        if cover:
            for k in range(11):
                h=pi*(k/10-.5)
                lat,rad=sin(h),cos(h)
                ring=[]
                for j in range(21):
                    a=TAU*j/20
                    d=lat*Y+rad*(cos(a)*X+sin(a)*Z)
                    ring.append(s.project(surface(d)))
                if k:
                    for j in range(20):
                        u=fade(cover,(k-1)/11,k/11+.08)*(1-b.out)
                        poly=[prior[j],prior[j+1],ring[j+1],ring[j]]
                        front=.95 if s.view[2]@(lat*Y+rad*(cos(TAU*(j+.5)/20)*X+sin(TAU*(j+.5)/20)*Z))>0 else .27
                        face(c,poly,JADE,.12*u*front)
                        path(c,poly,EDGE,.54*u*front,1.26,True)
                prior=ring
        for j,(d0,amount) in enumerate([(X,1)]+samples):
            a0=norm(np.cross(d0,Z)); a1=np.cross(a0,d0)
            op=(multi if not j else amount)*(1-b.out)
            if j:
                v.glass(c,g.corners(lambda i,k:s.project(surface(d0+.14*(i*a0+k*a1)))),op)
            p=s.project(surface(d0))
            shine(c,p,E,op,6)
            dest=pt(1217+167*(j%2),340+132*(j//2))
            # 逐束展示相同立体角在原球上及在变形面上的截点。
            q=s.project(d0)
            guide(c,q,p,EDGE,op)
            move=fade(t,b.m[8]+j*1.03,b.m[8]+1.02+j*1.03)
            join=b.f(9,1.35)
            eq(c,fr"\Delta\Phi_{j+1}",mix(mix(p,dest,move)+pt(0,106*sin(pi*move) if j==1 else 0),pt(1300,625),join),45,
               fade(move,.61,1)*(1-fade(join,.24,.51))*(1-b.out),color=PHI)
        eq(c,r"\sum_i\Delta\Phi_i=\Phi",(1310,625),54,b.f(9,1.24,1.06)*(1-b.out))
    value(c,(212,414),"总通量","1",PHI,b.f(9,1.7)*(1-b.out))
    if focus:
        q=g.corners(lambda i,j:s.project(P+.18*span0*(i*Z+j*coverage*Y)))
        path(c,q,SKY,focus,2.6,True)
        for a,d in zip(q,g.corners(lambda i,j:s.project(P+.18*span0*(i*Z+coverage*j*(Y+lean*X))))):
            guide(c,a,d,NOTE,focus)
        txt(c,"正投影",(1321,224),28,SKY,focus)
        guide(c,q[1],(1270,241),SKY,focus*.75)
        for j in range(2):
            x0=1420+j*213;size=45*(span0 if j else 1)
            p=pt(x0,442)
            face(c,g.corners(lambda x,y:p+pt(x,y*(coverage if j else 1))*size),JADE,.14*focus)
            path(c,g.corners(lambda x,y:p+pt(x,y*(coverage if j else 1))*size),EDGE,focus,2,True)
            for i0,j0 in g.CELLS:shine(c,p+pt(i0,j0)*45*rayoffset*(r if j else 1),E if caught or not j else Q,focus,6.5)
            if j:
                for dr in (pt(size,0),pt(0,size)):line(c,p-dr,p+dr,EDGE,enlarge*focus,2)
            txt(c,"原投影" if not j else "现投影",(x0,318),26,NOTE,focus)
        if not caught:
            txt(c,"漏出边界",(1530,612),30,Q,focus)
        if enlarge==1:
            eq(c,r"\frac{dS_{\perp 2}}{dS_{\perp 1}}=4",(1412,625),45,b.f(6,.8)*focus,color=EDGE)
            eq(c,r"\frac{E_2}{E_1}=\frac{1}{4}",(1664,625),45,b.f(6,.85,1.38)*focus,color=E)
            eq(c,r"4\times\frac{1}{4}=1",(1533,763),50,b.f(7,1.15)*focus,color=STAR)
    scale_r(c,A[0],711,B[0],first*(1-multi),"r=2" if pull==1 else "r=1" if pull==0 else "")
    links={"E":s.project(H),"S":B,"Φ":pt(1300,625),"Q":A}
    b.math(c,7,r"E_1\,dS_{\perp1}=E_2\,dS_{\perp2}",links,(960,845),60,until=8)
    b.math(c,9,r"\Phi=\frac{Q}{\varepsilon_0}",links,(960,844),62,delay=1.62)
SCENES.append(deform)

@lru_cache(1)
def crossings():
    from scipy.optimize import brentq
    def f(x):return (x/3)**2+(notch(x)/1.10)**2-1
    return [brentq(f,a,b) for a,b in [(0,1.25),(1.25,2),(2,3)]]

@lru_cache(1)
def cone_cuts():
    # 同一微立体角的边界与实际凹面相交，不用屏幕圆斑代替斜切面。
    from scipy.optimize import brentq
    rim=[]
    for t in np.arange(48)*TAU/48:
        d=X+.054*(cos(t)*Y+sin(t)*Z)
        def f(x):return (x/3)**2+((x*d[1]+notch(x))**2+(x*d[2])**2)/1.21-1
        rim.append([brentq(f,a,b)*d for a,b in [(0,1.25),(1.25,2),(2,3.01)]])
    return np.transpose(rim,(1,0,2))

def cut(s,c,b):
    t=b.t
    k=fade(t,0,2.1);depth=fade(b.mov,0,.48)
    # 先过 Q 和细束切开，平行移出截面，沿原来的三条定位线送回，再恢复前半壳。
    plane=b.f(1,1.16,-.12)-b.f(6,.96,2.67)
    lift=b.f(1,1.89,1.11)-b.f(6,1.64,1.09)
    front=b.f(2,1.78,-.19)-b.f(6,1.30,-.16)
    turn=.47*front
    s.cam(725+176*k-194*front,424-49*k+18*plane-40*lift,230-42*k-23*plane+10*front,
          -.71+.24*k+turn,.26+.11*k-.37*front,.65+.35*front,
          notch=depth,tilt=.72*(1-k),clip=plane)
    offset=lift*(1.34*X+1.56*Z)
    def sheet(q):return s.project(q+offset)
    radii=np.array([2+k,1+.10*k,1+.10*k])
    s.shell(O,radii,STEEL,1-.94*front)
    s.charge(O,.19*(1-.86*front),Q)
    s.aura(size=1.03,a=.32)
    for j in range(4):
        d=X+.054*(cos(j*pi/2)*Y+sin(j*pi/2)*Z)
        s.ray(O,3.72*d,(.85 if j%2==0 else .48)*(1-.92*lift),1.1)
    s.ray(O,3.72*X,.8*(1-.95*lift),1.46)
    hits=[]
    for i,x in enumerate(crossings()):
        y=notch(x)
        n=norm(np.array([x/9-2*y*y*(x-1.25)/(.47**2*1.21),y/1.21,0]))
        a=fade(b.mov,.48+.165*i,.63+.165*i)
        point=x*X
        hits.append((sheet(point),a))
        s.vec(point+offset,point+offset+n*.238,JADE,a,3.2)
    s.paint(c)
    eq(c,"Q",sheet(O)+[-32,67],41)
    face(c,[s.project(p) for p in [O,3.72*(X+.054*Y),3.72*(X-.054*Y)]],E,.125*(1-lift))
    if plane:
        A=g.corners(lambda i,j:sheet(i*3.14*X+(1.92*j-.69)*Y))
        # 两条截线来自相同的三维方程；实线跟随切片，原位虚线和锚点留在壳上。
        x=np.linspace(0,TAU,318);xx=3*np.cos(x)
        verts=np.stack((xx,1.1*np.sin(x)-notch(xx),0*x),axis=1)
        curve=[sheet(p) for p in verts]
        a0=lift*(1-front)
        if a0>0:
            c.save();c.set_dash([6,7])
            path(c,[s.project(p) for p in verts],SKY,.86*a0,2.5,True)
            c.restore()
            for i,q in enumerate([O]+[h*X for h in crossings()]):
                col=[Q,EDGE,Q,EDGE][i]
                guide(c,s.project(q),sheet(q),col,.92*a0)
                shine(c,s.project(q),col,a0,5.5)
        face(c,A,SKY,.066*plane)
        path(c,A,SKY,plane*(.64-.43*front),2.5,True)
        face(c,curve,STEEL,.19*plane)
        path(c,curve,SKY,plane,3.3,True)
        if lift:
            face(c,[sheet(q) for q in (O,3.72*(X+.054*Y),3.72*(X-.054*Y))],E,.13*lift)
            line(c,sheet(O),sheet(3.72*X),E,.77*lift,2.7)
        shine(c,sheet(O),Q,lift,9)
        text="沿定位线回到原切口" if b.f(6,.35,-.11)>.1 else ("取出同一个截面" if lift>.02 else "剖面经过电荷和细束")
        txt(c,text,(483,148),28,SKY,plane)
        if b.f(6):
            flash=b.f(6,.34,2.31)*(1-b.f(6,.82,2.76))
            path(c,curve,EDGE,flash,4.5,True)
    note=b.f(2,.85)*(1-b.f(6))
    txt(c,"同一细束 · 前面已证",(653,319),28,STAR,note)
    eq(c,r"|\Delta\Phi_1|=|\Delta\Phi_2|=|\Delta\Phi_3|",(653,382),36,note,color=PHI)
    for i,(p,u) in enumerate(hits):
        patch=[sheet(q) for q in cone_cuts()[i]]
        spotlight(c,p,74,EDGE if i!=1 else Q,(t-b.m[2]-1.45-i*.99)/1.95)
        col=Q if i==1 else JADE
        face(c,patch,col,.69*u)
        path(c,patch,col,u,2.8,True)
        line(c,patch[0],patch[24],col,front*u,6.8)
        shine(c,p,STAR,u,4)
        k1=b.f(3 if not i else 4,.55,1.1 if i==2 else 0)
        if k1:
            txt(c,["出","入","出"][i],p+[0,-81],31,STAR,k1*front*(1-b.f(5,.52,-.57)))
            eq(c,[r"+\Delta\Phi",r"-\Delta\Phi",r"+\Delta\Phi"][i],p+[0,-131],36,k1*front*(1-b.f(5,.47,-.36) if i else 1),color=PHI)
    if b.f(5):
        u=b.f(5,1.25)
        for i,label in enumerate([r"-\Delta\Phi",r"+\Delta\Phi"]):
            p=hits[i+1][0]+[0,-131]
            eq(c,label,mix(p,pt(1356+i*129,614),u),42,span(u,0,1,.12),color=PHI)
        halo(c,(1415,608),110,PHI,span(u,.68,1,.1)*.34)
        eq(c,r"+\Delta\Phi-\Delta\Phi+\Delta\Phi=+\Delta\Phi",(702,748),54,1-b.f(6),b.f(5,1.3,.3),color=PHI)
    txt(c,"点电荷不在积分曲面上",(1117,896),29,NOTE,b.f(6)*(1-b.out))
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
        if b.pulse(2+j):
            hit0=hits[1][j]
            arrow(c,s.project(hit0),s.project(hit0+.40*norm(hit0)),EDGE,b.pulse(2+j),3.1,14)
        txt(c,"外法线",p+[dx*116,-45],27,JADE,f)
        txt(c,"穿出" if j else "穿入",p+[dx*155,176],29,STAR,f*b.f(2+j,.49))
        pos=p+[dx*155,230]
        anchors[j]=pos
        eq(c,r"+\Delta\Phi" if j else r"-\Delta\Phi",pos,49,b.f(2+j,.79,.22)*(1-b.f(7,.45,-.4)),color=PHI)
        halo(c,p,128,JADE,.24*b.pulse(4+j))
        txt(c,"场强小 · 面积大" if j else "场强大 · 面积小",(pos[0],833),29,EDGE,b.f(4+j,.92)*(1-b.f(7,.44)))
        if b.pulse(2+j):
            active=b.pulse(2+j)
            halo(c,p,149,JADE,.16*active)
            hit=hits[1][j]
            normal=norm(hit)
            E0=norm(hit-S)
            tip=hit+.60*E0
            foot=hit+.60*np.dot(E0,normal)*normal
            v0,v1,v2=map(s.project,(hit,tip,foot))
            arrow(c,v0,v1,E,active,4.5,17)
            guide(c,v1,v2,STAR,active)
            arrow(c,v0,v2,STAR,active*b.f(2+j,1.32,.32),5.6,20)
            eq(c,r"\vec E\cdot\hat n"+(">0" if j else "<0"),(965,838),56,active,b.f(2+j,1.37,.8),{"E":v1,"n":v2})
    if b.f(6) and not b.f(7):
        for i,(a0,a1) in enumerate(hits):
            f0=b.f(6,1.56,1.59*i)
            if f0<=0:continue
            q0,q1=s.project(a0),s.project(a1)
            act=span(f0,0,1,.15)
            line(c,q0,q1,STAR,act,4)
            shine(c,mix(q0,q1,fade(f0,0,.49)),STAR,act,8)
            for j,pos in enumerate((q0,q1)):
                dest=pt(887+135*i,802)
                d=fade(f0,.34,.90)
                shine(c,pos,SKY,act,9)
                eq(c,["+","-"][1-j],mix(pos,dest+[(-1)**(1-j)*39*(1-d),0],d),35,
                   span(f0,.32,.87,.12),color=STAR if j else SKY)
            eq(c,"0",dest,41,fade(f0,.85,1)*(1-b.f(7,.4,-.4)),color=EDGE)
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
    split=b.f(7,1.67,-.25)
    mode=b.f(6,1.16,-.42)*(1-split)
    isolate=b.f(4,.9)*(1-b.f(5,1.0))
    inside=(1-.92*isolate)*(1-.89*b.f(6,.95,-.25))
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
            opacity=inside*alpha*(.95 if s.view[2]@pp[-1]>0 else .42)
            for a0,a1 in zip(pp[:-1],pp[1:]):s.rod(a0,a1,1.6/s.zoom,E,opacity)
            j=max(1,len(pp)-4)
            s.ray(pp[j-1],pp[j+1],opacity,1.65)
            if hit is not None:hits.append((s.project(hit),opacity))
    if ext and not b.f(5,1.1):
        # 偏轴束，避开面内电荷。标的是面外场独立贡献。
        for u in [-.034,.034]:
            d=norm(X+(.35+u)*Y)
            s.ray(D,D+3.86*d,ext*.71*(1-b.f(5)),1.3)
            for p in v.intersections(D,d,1.19):s.ball(p,.023,E,ext)
    # 同一面元的两个分场分别由点电荷算出；只平移面外分量的测量副本。
    at=1.19*norm(.76*X+.86*Y+.24*Z)
    def contribution(src):
        d=at-src
        return d/np.linalg.norm(d)**3
    fi=.53*(contribution(A)+contribution(B)-contribution(O))
    fo=.53*contribution(D)
    merge=b.f(6,1.39,.88)
    comb=b.f(6,1.41,2.42)
    if mode:
        s.vec(at,at+fi,E,mode*(1-.7*comb),3.2)
        s.vec(at+merge*fi,at+merge*fi+fo,SKY,mode,3.1)
        shinepoint=s.project(at)
        s.vec(at,at+comb*(fi+fo),STAR,mode,3.95)
    s.paint(c)
    if mode:
        normal=norm(at)
        ax=norm(np.cross(Z,normal));ay=np.cross(normal,ax)
        panel=g.corners(lambda i,j:s.project(1.19*norm(at+.12*(i*ax+j*ay))))
        face(c,panel,JADE,.32*mode)
        path(c,panel,EDGE,mode,2.9,True)
        shine(c,shinepoint,EDGE,mode,6)
        p0=pt(1431,477)
        # 复制同一切面和已投影的两支矢量，平移期间内外窗共用同一个进度。
        zoom=1.94
        panel2=[p0+zoom*(r-shinepoint) for r in panel]
        for ix in (0,2):
            guide(c,panel[ix],panel2[ix],EDGE,.58*mode)
        board(c,1302,162,498,390,mode)
        txt(c,"同一面元 · 等比放大",(1551,204),27,EDGE,mode*(1-fade(split,.02,.33)))
        copy=[mix(a,d,mode) for a,d in zip(panel,panel2)]
        face(c,copy,JADE,.22*mode)
        path(c,copy,EDGE,mode,2.5,True)
        shine(c,p0,EDGE,mode,5)
        u0=zoom*(s.project(at+fi)-shinepoint)
        v0=zoom*(s.project(at+merge*fi+fo)-s.project(at+merge*fi))
        net0=zoom*(s.project(at+comb*(fi+fo))-shinepoint)
        arrow(c,p0,p0+u0,E,mode*(1-.69*comb),4.4,15)
        arrow(c,p0+merge*u0,p0+merge*u0+v0,SKY,mode,5.2,10)
        if comb:arrow(c,p0,p0+net0,STAR,mode,4.7,15)
        for j,(h0,h1,col,label) in enumerate(((shinepoint+u0/zoom,p0+u0,E,"内源"),
                (s.project(at+merge*fi+fo),p0+merge*u0+v0,SKY,"外源"),
                (shinepoint+net0/zoom,p0+net0,STAR,"合场"))):
            tag=pt(1633,291+81*j)
            on=mode*(comb if j==2 else 1)
            delta=b.t-b.m[6]
            w=[span(delta,.36,1.6,.37)+span(delta,5.6,6.99,.35),
               span(delta,1.51,3.19,.38)+span(delta,7.03,8.81,.37),
               span(delta,3.61,5.44,.53)+span(delta,9.72,12.27,.5)][j]*on
            line(c,tag-[56,0],tag-[5,0],col,on,4+3*w)
            txt(c,label,tag+[64,0],29,col,on)
            if w>0:
                for dest in (h0,h1):
                    halo(c,dest,74,col,.39*w)
                    shine(c,dest,col,w,6.4)
                guide(c,h1,tag-[57,0],col,.78*w)
                if j==1:
                    line(c,shinepoint+merge*u0/zoom,h0,col,w*.83,5)
                    line(c,p0+merge*u0,h1,col,w*.83,7)
                halo(c,tag+[60,0],91,col,.23*w)
        show=mode*b.f(12,1.01,-.18)
        if show:
            # 正交测量尺按真实法向分量等比标定，避免从透视像素长度读数。
            s0=float(fi@normal);s1=float(fo@normal)
            start=pt(1285,647)
            join=start+421*s0/(s0+s1)*X[:2]
            end=start+pt(421,0)
            guide(c,shinepoint,start,EDGE,.58*show)
            txt(c,"外法线方向",(1484,590),27,EDGE,show)
            arrow(c,start-[27,0],end+[62,0],EDGE,.57*show,2,12)
            for j,(a0,a1,col,src) in enumerate([(start,join,E,p0+u0),(join,end,SKY,p0+u0+v0)]):
                q=b.f(12,1.47,.87*j)
                line(c,a0,mix(a0,a1,q),col,show,10)
                guide(c,src,a1,col,.6*show*(1-b.f(13)))
                shine(c,a1,col,show*q,5)
            guide(c,start,start+[0,56],NOTE,show)
            guide(c,end,end+[0,56],NOTE,show)
            arrow(c,start+[0,49],mix(start,end,b.f(13,1.83))+[0,49],STAR,show*b.f(13),6.1,15)
    for p,a in hits:shine(c,p,E,a,5.3)
    z=s.center
    for j,(src,lab,alpha) in enumerate([(A,"+Q",enter),(B,"+Q",f),(O,"-Q",neg),(D,"+Q",ext)]):
        eq(c,lab,s.project(src)+[0,72],37,alpha,color=SKY if j==2 else Q)
    if isolate:
        value(c,(1469,413),"面外贡献","0",PHI,isolate)
        txt(c,"面外贡献",(z[0]-475,177),26,NOTE,isolate)
        eq(c,r"-\Delta\Phi+\Delta\Phi=0",(z[0]-475,233),36,isolate,color=PHI)
    if f in (0,1) and neg in (0,1) and not isolate:
        value(c,(1469,413),"总通量","2" if f and not neg else "1",PHI,enter*(1-b.f(6,.7,-.92)))
    if b.pulse(1):
        txt(c,"1 份    →    2 份",(1469,550),32,STAR,b.pulse(1))
        for n,(p,a) in enumerate(hits):
            halo(c,p,42,E,.4*span(b.t,b.m[1]+(n//8)*.94,b.m[1]+1.12+(n//8)*.94,.32))
    link={"Q":z,"E":hits[-1][0] if hits else z,"S":z+[0,-239],"Φ":pt(1469,413),"∯":z+[236,0]}
    txt(c,"面内电荷产生的场线",(476,191),27,E,enter*(1-b.f(4,.47)))
    b.math(c,5,r"Q_{\rm in}=Q+Q-Q=\sum_{\rm in}q_i=Q",link,(960,841),56,until=6)
    b.math(c,6,r"\vec E=\vec E_{\rm in}+\vec E_{\rm out}",link,(960,841),55,until=12,delay=1.8)
    b.math(c,12,r"\vec E\cdot\hat n=\vec E_{\rm in}\cdot\hat n+\vec E_{\rm out}\cdot\hat n",
           {"E":pt(1530,646),"n":pt(1744,647)},(960,841),55,until=7,d=2.55,delay=1.31)
    if not split:return
    # 同一球面上的经纬弧，先二分再四分。背面的网格由玻璃球着色器绘制。
    fine=b.f(7,.8,.44)
    finer=b.f(7,1.15,1.4)
    arrive=b.f(7,1.21,2.46)
    for n,light in [(8,fine),(16,finer)]:
        if light<=0:continue
        u=np.linspace(-pi/2,pi/2,75)
        co,si=np.cos(u),np.sin(u)
        for j in range(1,n,2):
            h=j*pi/n-pi/2
            for x,y,w in [(sin(h)*co,si,cos(h)*co),(cos(h)*si,0*si+sin(h),cos(h)*co)]:
                r=1.19*space.F/(s.dist-1.19*w*(1-s.lock))
                path(c,np.stack((z[0]+r*x,z[1]-r*y),axis=1),SKY,light*(.59-.42*arrive),1.4)
    path(c,[s.project(1.19*(cos(h)*X+sin(h)*Z)) for h in np.linspace(0,TAU*arrive,111)],EDGE,span(arrive,0,1,.24),3)
    txt(c,"闭合曲面上逐块相加",(1390,213),30,EDGE,b.f(7)*(1-b.out))
    eq(c,r"\sum_i\vec E_i\cdot\Delta\vec S_i",(1390,364),55,(1-fade(arrive,0,.55))*split,b.f(7,1.17),link)
    b.math(c,7,r"\Phi=\oiint_S\vec E\cdot d\vec S",link,(1390,364),68,d=1.25,delay=2.33)
    terms=[r"\oiint_S(\vec E_{\rm in}+\vec E_{\rm out})\cdot d\vec S",
           r"=\oiint_S\vec E_{\rm in}\cdot d\vec S",r"+",r"\oiint_S\vec E_{\rm out}\cdot d\vec S"]
    widths=[v.typeset(q,61)[0] for q in terms]
    x=960-(sum(widths)+3*23)/2
    cancel=b.f(9,.89,.82)
    collapse=b.f(10,1.23,-.52)
    for j,(part,w) in enumerate(zip(terms,widths)):
        center=pt(x+w/2,839)
        dest=mix(center,pt(1390,525),collapse) if j==1 else center
        eq(c,part,dest,61,1-(collapse if j==1 else fade(collapse,0,.12)),b.f(8,1.08,[0,.93,1.66,1.91][j]),link)
        if j==3:
            line(c,(x,871),(x+cancel*w,871-64*cancel),Q,cancel*(1-fade(collapse,0,.12)),4.3)
            eq(c,"=0",center+[0,-88],43,b.f(9,.61,1.61)*(1-fade(collapse,0,.12)),color=STAR)
        x+=w+23
    b.math(c,10,r"=\frac{Q_{\rm in}}{\varepsilon_0}",link,(1390,528),74,d=1.57)
    txt(c,"只计面内净电荷",(1390,665),31,STAR,b.f(10,.86,1.83)*(1-b.out))
SCENES.append(net)

def block(c,x,y,w,h,col,a,edge=None):
    if a<.001 or abs(h)<.01 or w<=0:return
    poly=[pt(x,y),pt(x+w,y),pt(x+w,y-h),pt(x,y-h)]
    face(c,poly,col,a)
    if edge:path(c,poly,edge,min(1,a*1.7),2,True)
def work(s,c,b):
    t=b.t;entry=fade(t,0,1.50)
    double=b.f(24,1.63,.13)*(1-b.f(3,1.08,-.61))
    divide=b.f(25,1.75,.17)
    x=1+b.mov
    cut=b.f(6,1.8)
    down=b.f(12,2.06)
    split=b.f(13,2.7)
    pile=b.f(9,2.06)
    # 原电荷只从 A 到 B；副本用独立的时间参数，能量变化按解析值计算。
    passes=[b.f(7,1.78,j*3.05) for j in range(4)]
    probe=1+sum(passes)/4
    ghost=cut*(1-b.f(9,.56,-.98))
    z=probe
    y0=444-68*entry-137*down
    s.cam(696-264*entry,y0,225+124*entry,-.12*(1-entry),-.18*(1-entry),.77+.23*entry)
    if entry<1:
        exit_scene=1-fade(t,.04,.68)
        s.shell(O,1.19*ONES,STEEL,exit_scene)
        s.charge(.56*X,.157*exit_scene,Q);s.charge(O,.15*exit_scene,"71B5F4")
        s.charge(-2.31*X,.144*(1-fade(t,.02,.42)),Q)
        for pp,_ in streamlines(3):
            for u,w in zip(pp,pp[1:]):s.rod(u,w,1.5/s.zoom,E,exit_scene)
    s.charge(-.56*(1-entry)*X,.157-.012*entry,Q)
    s.aura(size=.7,a=.35*entry)
    s.ray(O,(2.90-.64*pile+.64*down)*X,entry,1.4)
    P=x*X;F=P+.81*(1+double)*X/x**2
    s.charge(P,.064*entry*(1+double)**(1/3),Q)
    s.vec(P,F,STAR,entry*(1-cut),5.45)
    if ghost:
        s.ball(z*X,.065,WORK,.68*ghost)
        s.vec(z*X,(z+.81/z**2)*X,STAR,ghost,4.5)
    if down:
        s.vec(X,X+256/349*X,E,down*(1-b.f(13)),3.8)
    s.paint(c)
    A,B,p,h=map(s.project,(X,2*X,P,F))
    eq(c,"Q",s.center+[0,-84],46,entry)
    eq(c,"2q" if double>.5 else "q",p+[0,-59],42,entry*abs(1-2*double))
    eq(c,r"\vec F",h+[25,-34],43,entry*(1-cut))
    if ghost:txt(c,"测量副本",(943,652),26,WORK,ghost)
    y=y0+141
    L=pt(A[0],y);U=pt(B[0],y)
    for i,pos in enumerate([A,B]):
        guide(c,pos+[0,32],pos+[0,154],R,entry*.71*(1-down))
        eq(c,"AB"[i],pos+[0,196-131*down],42,entry*(1-.85*span(split,0,1,.23)))
    scale_r(c,L[0],y,U[0],entry*(1-down))
    arrow(c,L,p+[0,141],WORK,entry*(1-cut),5.6+3*b.pulse(1),20)
    txt(c,"位移",(951,465),28,WORK,entry*(1-cut))
    if b.pulse(4):eq(c,"U_A>U_B",(960,681),49,b.pulse(4),color=STAR)
    # 同宽的能量条；初次演示和复测使用不同的槽，复测时保留 B 的终值标记。
    inset=b.f(11,.93,-.53)*(1-b.f(28,.93,-.45))
    gauge=(1-b.f(12,1.12,-1.26))*(1-inset)
    if gauge:
        active=probe if cut else x
        top=584-320/active
        a=entry*gauge*(1-span(t,b.m[6]-.62,b.m[6]+.67,.5))
        block(c,1482,584,82,320/active,WORK,.72*a)
        path(c,[(1482,264),(1482,584),(1564,584),(1564,264)],NOTE,.64*a,2,True)
        txt(c,"分段复测" if cut else "电势能",(1523,646),28,NOTE,a)
        for j,word in enumerate("AB"):
            y1=264+160*j
            guide(c,pt(1470,y1),pt(1588,y1),NOTE,.72*a)
            eq(c,word,(1614,y1),33,a*(1-fade(divide,0,.22)))
        eq(c,r"W_{\rm p}",(1523,194),44,b.f(2,.68)*gauge)
        drop=b.f(2,.73)*(1-cut)
        drop*=1-b.f(24,.56,-.58)
        if double:
            # B 处的能量从一槽翻倍，再把第二份沿等高线取下。
            X2=1482+195*divide
            Y2=424+160*divide
            block(c,X2,Y2,82,160*double,SKY,.79,SKY)
            guide(c,(1564,424),(1759,424),NOTE,divide)
            txt(c,"每份对应一个 q",(1620,709),30,STAR,double*divide)
            eq(c,"q",(X2+40,Y2-80),41,divide*double)
            eq(c,"q",(1523,504),41,divide*double)
        if drop:
            block(c,1482,424,82,160,STAR,.24*drop)
            arrow(c,(1653,264),(1653,424),STAR,drop,4,16)
            eq(c,"W_{AB}",(1745,335),41,drop,color=STAR)
        if cut:
            for j in range(5):
                a0=pt(A[0]+349*j/4,517)
                line(c,a0-[0,13],a0+[0,13],STAR,cut*a,2.2)
                if j<4:
                    f=passes[j]
                    w=4/(1+j/4)-4/(1+(j+1)/4)
                    start=584-320/(1+j/4)
                    line(c,(1483,start),(1564,start),MILK,cut*gauge,.95)
                    if f>0:
                        transfer=b.f(7,.95,j*3.05+1.72)
                        xo=mix(1482,a0[0]+1,transfer)
                        dest=248+(48-80*(4-4/(1+j/4)))*fade(pile,0,.30)+128*fade(pile,.72,1)
                        bottom=mix(min(top,start+80*w),dest,transfer)-68*sin(pi*transfer)
                        xx=mix(xo,1267,fade(pile,.28,.73))
                        ht=min(80*w,max(0,top-start))
                        col=[JADE,SKY,STAR,LILAC][j]
                        block(c,xx,bottom,82,ht,col,.69*gauge,col)
                        line(c,a0,a0+[87.25*f,0],col,.95*gauge,6)
                        mid=a0+[41,0]
                        guide(c,mid-[0,252],mid-[0,20],col,.37*transfer*(1-pile)*gauge)
                        if pile:line(c,(1267,dest),(1349,dest),MILK,pile*gauge,1.3)
                        if j<3:eq(c,"+",(a0[0]+87,274),28,transfer*gauge*(1-pile))
            eq(c,r"\sum_i\Delta W_i",(1308,489),43,pile*gauge)
            guide(c,(1350,264),(1482,264),WORK,pile*gauge)
            guide(c,(1350,424),(1482,424),WORK,pile*gauge)
    link={"W":pt(1305,330),"l":L+[44,0],"F":h,"E":s.project(1.74*X),"q":p,"U":A}
    for j,nextj,src in [(1,2,r"W_{AB}>0"),(2,24,r"W_{{\rm p}B}-W_{{\rm p}A}=-W_{AB}"),
          (24,25,r"W_{\rm p}(2q)=2W_{\rm p}(q)"),(25,3,r"\frac{2W_{\rm p}}{2q}=\frac{W_{\rm p}}{q}"),
          (3,5,r"U=\frac{W_{\rm p}}{q}"),(9,26,r"W_{AB}=\sum_i\Delta W_i"),
          (10,20,r"U_A-U_B=\frac{W_{AB}}{q}")]:
        b.math(c,j,src,link,(960,819),58,until=nextj,d=1.34,delay=.75 if j in (9,24,25) else 0)
        # v13：公式显示期间让分母的 q 缓慢脉冲，对应“除以电荷量”，画面不空转。
        if j==10 and b.f(10):
            # v13：公式显示期间用红圈三次圈住分母的 q，圈径与线宽一起脉动，对应“除以电荷量”。
            for k0 in range(3):
                u0=span(t,b.m[10]+1.2+2.3*k0,b.m[10]+3.1+2.3*k0,.5)
                if u0:
                    rr=27+7*sin(pi*u0)
                    path(c,[pt(1082+rr*cos(a0),848+rr*sin(a0)) for a0 in np.linspace(0,TAU,44)],Q,.95,2.0+2.2*u0)
                    halo(c,pt(1082,848),72,Q,.42*u0)
    if b.m[26]+.08<=t<b.m[10]-.30:
        # v12：先照原样摆出“终点减起点”，配音说到“换成”时两块交换；下一句用红色弧线指出它们各自走过的路。
        f=b.f(26,1.25,.95)
        hot=b.pulse(27)
        for j in range(2):
            pos=pt(mix(718,945,f if not j else 1-f),814+(1-2*j)*58*sin(pi*f))
            name=[r"W_{{\rm p}B}",r"W_{{\rm p}A}"][j]
            if hot:
                # 弧线从起点上方出发，到终点上方结束，两端都不进入方块，避免压字。
                w=v.typeset(name,57)[0]
                full=[pt(mix(718,945,g if not j else 1-g),814+(1-2*j)*58*sin(pi*g)) for g in np.linspace(0,1,60)]
                # 只保留离开起点方块、尚未进入终点方块的那一段（按参数截取）。
                g0=[g for g in np.linspace(0,1,80) if min(g,1-g)>.19]
                trail=[pt(mix(718,945,g if not j else 1-g),814+(1-2*j)*58*sin(pi*g)) for g in g0]
                for k0 in range(len(trail)-1):
                    u=fade(hot,k0/(len(trail)-1)*.62,(k0+1)/(len(trail)-1)*.62)
                    line(c,trail[k0],trail[k0+1],Q,.85*u,2.6)
                d=norm(trail[-1]-trail[-2])
                arrow(c,trail[-1]-d*18,trail[-1],Q,hot,2.8,10)
                dot(c,trail[0],3.2,Q,.9*u)
                w=v.typeset(name,57)[0]
                path(c,[pos+[-w/2-12,-34],pos+[w/2+12,-34],pos+[w/2+12,30],pos+[-w/2-12,30]],Q,.80*hot,2.2,True)
            eq(c,name,pos,57,1,color=STAR if j else SKY)
        eq(c,"-",(831,816),54)
        eq(c,"=",(1065,816),54)
        eq(c,"-",(1125,816),54,1-f,color=Q)
        eq(c,"W_{AB}",(1237-30*f,816),57)
        if hot:txt(c,"下标交换位置",(960,905),27,Q,hot)
    if inset:
        zoom=inset
        # 从 A、B 之间截取一小步。力和场强同向，投影垂足由内积计算。
        origin=pt(824,y0)
        if zoom:
            bend=b.f(20,1.27,-.12)*(1-b.f(22,1.45,-.37))
            ang=pi/3*bend
            direction=pt(cos(ang),-sin(ang))
            perp=pt(sin(ang),cos(ang))
            near=b.f(21,.7,-.48)
            col=E if near>.5 else STAR
            tip=origin+direction*35
            shine(c,origin,JADE,zoom,5)
            arrow(c,origin,tip,JADE,zoom,3.5,10)
            guide(c,tip,pt(1205,330),JADE,.5*zoom)
            board(c,1181,314,593,407,zoom)
            txt(c,"这一步 · 局部放大",(1578,358),26,NOTE,zoom)
            basept=pt(1279,639)
            head=basept+pt(325,0)
            foot=basept+325*cos(ang)*direction
            end=basept+283*direction
            draw=b.f(20,.92,1.16)
            reach=zoom*draw*bend
            arrow(c,basept,head,col,zoom,4.1,17)
            eq(c,r"\vec E" if near>.5 else r"\vec F",head+[42,0],42,zoom)
            arrow(c,basept,end,JADE,zoom*bend,4.6,16)
            eq(c,r"d\vec l",end+[-53,-1],36,zoom*fade(bend,.46,.76),color=EDGE)
            guide(c,head,mix(head,foot,draw),NOTE,reach)
            path(c,[foot-17*direction,foot-17*direction+17*perp,foot+17*perp],NOTE,reach,2.1)
            path(c,[basept+71*pt(cos(a),-sin(a)) for a in np.linspace(0,ang,30)],NOTE,zoom*bend,2.3)
            eq(c,r"\alpha",basept+[85,-48],35,zoom*bend,color=NOTE)
            line(c,basept,mix(basept,foot,draw),col,reach,8.4)
            shine(c,foot,col,reach,6)
            eq(c,(r"E\cos\alpha" if near>.5 else r"F\cos\alpha"),basept+[-16,-104],33,reach,color=col)
            eq(c,r"\alpha=0^\circ",basept+[196,-148],39,zoom*(1-fade(bend,.03,.30))*near,color=NOTE)
            if near*(1-bend):
                arrow(c,basept+[0,36],basept+[283,36],JADE,near*zoom*(1-bend),4,15)
                eq(c,"dx",basept+[330,35],32,near*zoom*(1-bend),color=EDGE)
            link.update({"F":head,"E":head,"l":end,"α":basept+[85,-48]})
        for j,end0,src in [(20,21,r"dW=\vec F\cdot d\vec l=F\,dl\cos\alpha"),
                     (21,22,r"\frac{dW}{q}=\vec E\cdot d\vec l=E\,dl\cos\alpha"),
                     (22,28,r"\alpha=0^\circ\qquad\frac{dW}{q}=E(x)\,dx")]:
            b.math(c,j,src,link,(960,835),60,until=end0,d=1.44,delay=.99 if j!=21 else .23)
    if b.m[28]<=t<b.m[13]+1:
        eq(c,r"\sum_i\frac{\Delta W_i}{q}=U_A-U_B",(960,826),56,1-b.f(13,.85),b.f(28,1.9),link)
    if not down:return
    # 左端高矩形；珊瑚色只着在台阶与函数之间，矩形和不会冒充精确功。
    gy=mix(517,645,down)
    board(c,425,326,1070-328*inset,404,down)
    line(c,(609,gy),(1342-197*inset,gy),R,down,3.1)
    for d,label in [(0,"A"),(1,"B")]:
        at=pt(781+d*349,gy)
        guide(c,at,pt(at[0],y0+87),LILAC,.66*down)
        line(c,at-[0,10],at+[0,10],LILAC,down,3)
        eq(c,label,at+[0,44],38,down,color=LILAC)
    arrow(c,(609,gy),(609,gy-275*down),NOTE,down,2.1,14)
    eq(c,"E",(556,gy-244*down),42,down)
    if split:
        start=pt(781,mix(y0,gy,split))
        end=start+pt(cos(pi/2*split),-sin(pi/2*split))*256
        alpha=1-b.f(29,.64,-.5)
        arrow(c,start,end,E,alpha,4.5,18)
        line(c,start,start+[87.25,0],STAR,alpha,6)
        line(c,start+[87.25,0],start+[87.25,-16],STAR,alpha,2)
        eq(c,r"\Delta x",start+[45,-46],36,alpha*(1-b.f(14)),color=STAR)
        eq(c,r"E(x)",end+[-81,-12],38,alpha*fade(split,.92,1))
    if b.f(28) and split<1:
        for j,col in enumerate((JADE,SKY,STAR,LILAC)):
            val=4/(1+j/4)-4/(1+(j+1)/4)
            block(c,1267,424-80*(4-4/(1+j/4)),82,80*val,col,.68*(1-gauge)*(1-b.f(13,1.36,.65+.49*j)),col)
    if split>.8:
        def xy(u):return pt(781+349*(u-1),gy-256/u**2)
        curve=b.f(13,1.61,1.06)
        if curve:
            path(c,[xy(a0) for a0 in np.linspace(1,1+curve,112)],E,curve,3)
        make=b.f(16,2.11,-2.29)
        err=b.f(14,1.52,.87)
        exact=b.f(23,1.43,-.52)
        tint=(JADE,SKY,STAR,LILAC)
        # 从已测得的能量堆栈逐个取块；宽度固定为四分之一，先等面积展成平均高，再贴上曲线。
        if not b.f(17):
            for j,col in enumerate(tint):
                x1=1+j/4; x2=x1+.25
                val=4/x1-4/x2
                slide=b.f(13,1.48,.58+.49*j)
                settle=b.f(13,1.15,2.16+.49*j)
                opacity=(1-b.f(17))*min(1,3*slide)
                center=mix(pt(1267,424-80*(4-4/x1)),pt(xy(x1)[0],gy),slide)
                if settle<1:
                    height=val*mix(80,256,slide)
                    block(c,*center,87.25,height,col,.65*opacity*(1-settle),col)
                if settle:
                    pts=[pt(xy(d)[0],mix(gy-val*256,xy(d)[1],settle)) for d in np.linspace(x1,x2,41)]
                    face(c,[pt(xy(x1)[0],gy)]+pts+[pt(xy(x2)[0],gy)],col,.62*opacity*settle)
                    path(c,pts,col,opacity*settle,3.2)
            focus=b.f(28,.83,-1.07)*(1-b.f(17,.87,-1.04))
            eq(c,"1",(781,350),31,focus,color=LILAC)
            eq(c,r"5/4",(869,350),31,focus,color=LILAC)
            guide(c,(868,362),(868,639),LILAC,focus*.78)
            txt(c,"第一段",(1312,371),28,NOTE,focus)
            txt(c,"实测",(1221,443),28,EDGE,focus)
            eq(c,r"\frac{4}{5}",(1370,443),49,focus,color=EDGE)
            txt(c,"左端估计",(1221,525),27,STAR,focus*err)
            eq(c,"1",(1370,525),41,focus*err,color=STAR)
            txt(c,"多算",(1221,600),28,Q,focus*err)
            eq(c,r"\frac{1}{5}",(1370,600),47,focus*err,color=Q)
            guide(c,pt(1170,603),pt(844,416),Q,err*focus*.88)
        n=4
        for step in (17,18,19):
            if b.f(step,1.84,-.4)>=.3:
                n=(8,32,128)[step-17]
        count=err+3*make if n==4 else n
        for j in range(n):
            a0=1+j/n;d=1/n
            vis=fade(count-j,0,1)*fade(split,.8,1)*(1-exact)
            if vis<=0:continue
            top=xy(a0);width=349*d
            # 各新分段的高度从前一轮台阶连续收敛到新的左端值。
            if n>4:
                m={8:4,32:8,128:32}[n]
                prev=xy(1+(j*m//n)/m)
                top[1]=mix(prev[1],top[1],b.f({8:17,32:18,128:19}[n],1.36,.16))
            if n>4:block(c,top[0],gy,width,gy-top[1],JADE,.38*vis)
            path(c,[(top[0],gy),top,top+[width,0],(top[0]+width,gy)],EDGE,.83*vis,min(2.1,14/n))
            if err:
                face(c,[top,top+[width,0]]+[xy(u) for u in np.linspace(a0+d,a0,11)],Q,.80*err*vis)
        if exact:
            face(c,[(781,gy)]+[xy(u) for u in np.linspace(1,2,145)]+[(1130,gy)],JADE,.44*exact)
            path(c,[xy(u) for u in np.linspace(1,2,132)],E,exact,3.6)
        if err and n>4:
            txt(c,"多算的面积",(1310,441),28,Q,err*(1-exact))
            txt(c,str(n)+" 段",(1310,518),36,EDGE,err*(1-exact))
            if n<=8:guide(c,(1227,439),xy(1+1/n)+[0,-16],Q,err*.72)
        link.update({"x":pt(824,gy),"E":pt(781,392),"W":pt(825,505),"∫":pt(945,550)})
        if exact:
            shine(c,xy(1+b.f(23,2.61)),STAR,span(t,b.m[23],b.m[23]+2.82,.25),6)
        for j,nextj,src in [(28,14,r"U(1)-U(5/4)=\frac{\Delta W_1}{q}=\frac{4}{5}"),
               (14,15,r"E(1)\,\Delta x=4\times\frac{1}{4}=1"),(15,16,r"1-\frac{4}{5}=\frac{1}{5}"),
               (16,23,r"U_A-U_B=\frac{W_{AB}}{q}\approx\sum_i E(x_i)\,\Delta x"),
               (23,None,r"U_A-U_B=\frac{W_{AB}}{q}=\int_A^B\vec E\cdot d\vec l=\int_A^B E(x)\,dx")]:
            b.math(c,j,src,link,(960,837),57,until=nextj,d=1.65,delay=.97 if j==23 else 0)
SCENES.append(work)
# 除以单位试探电量后，一份图上面积等于一份电位。r 与图的下限共用坐标。
def chart(s,c,b):
    t=b.t
    formal=b.i==12
    entry=1 if formal else fade(t,0,1.66)
    wide=b.f(6,1.97,-2.42)*(1-fade(t,b.dur-2,b.dur-.12)) if formal else 0
    x0=432-89*entry
    z=349-131*entry-76*wide
    y0=239+19*entry
    gy=645-31*entry
    mag=64-14*entry
    def x(j):return x0+j*z
    def point(j):return pt(x(j),gy-mag*4/j**2)
    def curve(a,h,num=148):return [point(j) for j in np.linspace(a,h,num)]
    def area(a,h):
        return [pt(x(a),gy)]+curve(a,h)+[pt(x(h),gy)]
    right=(1655-x0)/z
    r=1
    if formal:
        # 先露出待比较的两段；随后回到原刻度对全区间分组。
        r+=b.mov-b.f(6,1.9,-2.45)+b.f(28,1.58,-1.96)+2*b.f(29,1.42,-1.75)
    # 只在反向测量时让积分下限移动；上方探点和紫色垂线始终共用 r。
    if formal:
        # v13：按播放顺序触发。反向求导四句依次是句 36、37、20、21，到句 22（常量取四）结束。
        verify=b.f(36,.94,-.5)*(1-b.f(22,.85,-1.0))
        shrink=b.f(21,2.79,-.54)
        step=b.f(36,1.88,4.03)*(1-shrink)
        r+=step
    far=right if formal else 2+(right-2)*b.mov
    s.cam(x0,y0,z)
    s.charge(O,.145+.045*entry,Q)
    s.aura(size=.7,a=.35)
    s.ray(O,(right+.15)*X,.82,1.4)
    witness=0 if formal else 1-b.f(2,.91)
    new=1 if formal else b.f(5,1.02)
    if not formal:
        # 终点电荷留在 B 原地淡出，蓝色测量标志接替它；起点始终是一。
        s.charge(2*X,.064*(1-entry),Q)
    s.charge(r*X,.077*new,Q)
    foot=(r+.082)*X
    s.vec(foot,foot+mag*4/z/r**2*X,E,new,3.6)
    if witness:
        s.ball(far*X,.041,SKY,witness*entry)
        s.vec(far*X,(far+mag*4/z/far**2)*X,E,witness*entry,3.45)
    s.paint(c)
    eq(c,"Q",(x0,y0-74),45)
    eq(c,"q",(x(r),y0-56),40,new)
    eq(c,r"\vec E",(x(r)+45+mag*4/r**2,y0-48),42,new)
    xr=x(r)
    bounds={"r":pt(xr,gy),"E":point(1),"x":pt(x(1.1),gy),"Q":pt(x0,y0),
            "U":pt(xr,y0),"∫":pt(xr+78,gy-34),"∞":pt(1650,gy)}
    dim=0 if formal else b.f(2,.84)*(1-b.f(8,1.39))
    board(c,425-213*entry,326+23*entry,1070+426*entry,404-59*entry,1-dim)
    start=pt(609-266*entry,gy)
    axis=1-.96*dim
    arrow(c,start,pt(1342+335*entry,gy),LILAC,axis,3.15,16)
    arrow(c,start,start-[0,253-20*entry],NOTE,axis,2.3,14)
    if not formal:verify=0
    eq(c,"E",start+[-56-29*verify,-213],39,axis)
    if verify:
        eq(c,",",start+[-56,-206],32,fade(verify,.91,1),color=NOTE)
        eq(c,"U",start+[-26,-213],39,fade(verify,.74,1),color=SKY)
    eq(c,"x",(1670,gy+36),37,axis*entry,color=LILAC)
    scale=1 if formal else b.f(8,1.12)
    if not formal:
        for j,txt0 in [(1,"A"),(far,"B")]:
            focus=1-fade(scale,0,.43) if j==1 else witness
            col=SKY if j>1 else LILAC
            guide(c,pt(x(j),y0+27),pt(x(j),gy),col,focus*.77)
            shine(c,(x(j),gy),col,focus,6)
            eq(c,txt0,(x(j),y0+62),40,focus,color=col)
            if j>1:eq(c,"E_B",(x(j),y0-66),38,witness*entry)
        if witness and b.mov:
            for j in (2,3,4):
                u=witness*fade(far,j,j+.46)
                arrow(c,pt(x(j),y0),pt(x(j)+200/j**2,y0),E,.65*u,3.1,9)
            txt(c,"向右无限延伸",(1394,163),28,NOTE,fade(b.mov,.97,1)*witness)
        if b.f(5) and dim:
            back=b.f(5,2.65,-.36)
            pp=pt(x(2+back*(right-2)),y0)
            shine(c,pp,SKY,dim*(1-back),7)
            eq(c,"B",pp+[0,61],40,dim*(1-back),color=SKY)
        if dim:
            eq(c,r"B\rightarrow\infty",(1523,423),51,dim*(1-b.f(3,.39)+b.f(5,.75)),color=SKY)
            eq(c,r"U(\infty)=0",(937,469),58,dim*(1-b.f(3,.43)+b.f(5,.7)),b.f(2,1.4),bounds)
            if b.f(3):
                # 物理高度不动，标尺零点上移；两个读数同时平移，括号长度固定。
                a=b.f(3,.94)*(1-b.f(5,.82,-1.14))
                slide=b.f(4,1.36,-2.01)*(1-b.f(16,1.56,.16))
                shine(c,(x(2),y0),SKY,a,6)
                eq(c,"B",(x(2),y0+62),40,a,color=SKY)
                zero=706-62*slide
                for k in range(5):
                    yy=zero-62*k
                    line(c,(675,yy),(706,yy),NOTE,a,2.6)
                    eq(c,str(k),(631,yy),34,a,color=EDGE if k==0 else NOTE)
                line(c,(675,zero),(675,zero-248),NOTE,a,2.4)
                line(c,(676,zero),(1110,zero),EDGE,a*.85,3)
                txt(c,"零刻度",(1206,zero),27,EDGE,a)
                for j,k in enumerate([4,2]):
                    yy=706-k*62
                    line(c,(704,yy),(1121,yy),STAR,a,2.1)
                    shine(c,(874,yy),STAR,a,6)
                    eq(c,"U_"+("A" if not j else "B")+(f"={k-int(slide)}" if slide in (0,1) else ""),(960,yy-30),39,a)
                path(c,[(1133,458),(1151,458),(1151,582),(1133,582)],LILAC,a,3.4)
                eq(c,r"U_A-U_B=2",(1354,520),42,a,color=LILAC)
                txt(c,"恢复无穷远零点" if b.f(16) else "回到原来的两点",(909,371),28,NOTE,a)
            if b.f(6):
                pos=pt(x(1.12+1.43*b.between(6,8)),y0+142)
                arrow(c,pos,pos+[98,0],JADE,b.f(6)*dim,5.1,16)
                eq(c,r"d\vec l",pos+[50,-41],39,b.f(6)*dim,color=EDGE)
    for j in (1,2,4,8):
        alpha=scale*(fade(wide,.78,1) if j==8 else 1)
        if alpha:
            line(c,(x(j),y0+30),(x(j),y0+46),R,alpha,3)
            eq(c,str(j),(x(j),y0+69),33,alpha,color=LILAC)
            guide(c,(x(j),350),(x(j),gy),NOTE,.24*alpha)
            line(c,(x(j),gy-8),(x(j),gy+11),LILAC,alpha,2.4)
            eq(c,str(j),(x(j),gy+40),36,alpha,color=LILAC)
    if scale:
        line(c,(xr,y0+86),(xr,gy),R,scale*.9,2.75)
        shine(c,(xr,gy),LILAC,scale,6)
        if formal and verify and step:
            eq(c,"r",(x(1)-28,gy-34),36,verify,color=LILAC)
            eq(c,"r+h",(xr+63,gy-37),35,verify*fade(step,.25,.54),color=LILAC)
        else:eq(c,"r",(xr-29,gy-26),41,scale,color=LILAC)
    if not formal:
        first=1-b.f(2,.82)
        turn=b.f(9,2.58)
        k=b.f(13,2.21)
        move=b.f(14,3.24,.08)
        if first or k:
            u=first if first else k
            stop=far if first else 2+move*(right-2)
            face(c,area(1,stop),JADE,.46*u)
            path(c,curve(1,2+(right-2)*entry if first else 1+k*(right-1)),E,u,3.6)
            shine(c,(x(stop),gy),EDGE,u,5)
            if not first:
                line(c,(x(stop),gy-115),(x(stop),gy),STAR,.72*span(move,0,1,.15),2)
                eq(c,r"E(x)=\frac{kQ}{x^2}",(1291,435),48,k)
            if stop>=right-.01:
                arrow(c,(1614,gy-17),(1671,gy-17),EDGE,u,3.6,14)
                eq(c,r"\to\infty",(1587,gy-65),44,u,color=EDGE)
        if turn:
            for j,val in [(1,"4"),(2,"1"),(4,r"\frac{1}{4}")]:
                p=pt(x(j),mix(y0,gy,turn))
                h=p+(mag*4/j**2)*pt(cos(pi/2*turn),-sin(pi/2*turn))
                a=(1-k)*fade(turn,0,.22)
                arrow(c,p,h,E,a,3.5,min(15,95/j**2))
                shine(c,h,E,a,5)
                j0={1:10,2:11,4:12}[j]
                eq(c,val,h+[53,-19 if j!=4 else -39],44,b.f(j0,.32,-.46)*a,color=STAR)
                halo(c,h,64,E,.29*b.pulse(j0))
        eq(c,r"U_A-U_B=\int_A^B\vec E\cdot d\vec l",(960,835),64,1-b.f(2,.54))
        b.math(c,2,r"U_A-0=\int_A^\infty\vec E\cdot d\vec l",bounds,(960,839),63,until=3)
        b.math(c,3,r"(U_A-C)-(U_B-C)=U_A-U_B",bounds,(960,839),54,until=5,delay=4.8)
        b.math(c,5,r"U(r)=\int_r^\infty\vec E\cdot d\vec l",bounds,(960,834),64,until=7)
        b.math(c,7,r"\vec E\cdot d\vec l=E(x)\,dx",bounds,(960,834),64,until=9)
        b.math(c,14,r"U(r)=\int_r^\infty E(x)\,dx",bounds,(960,812),69,d=2.39,delay=2.09)
        return
    # 曲线之外的尾项由相似分块得到，不把绘图区右边界误作无穷远。
    colors=[JADE,SKY,LILAC,STAR]
    part=b.f(6,1.4,-2.12)*(1-b.f(11,.65,-.81))
    # v12：句 30 起彩色分块淡出，换回整片绿色面积，让电位曲线看清楚。
    numeric=b.f(23,1.13,-2.34)*(1-fade(t,b.dur-2.64,b.dur-2.02))*(1-b.f(30,.7))
    whole=b.f(32,1.11,-.68)*(1-b.f(5,.91,-.86))
    compare=b.f(1,1.72)*(1-b.f(32,.64,-1.29))
    label=1-compare
    if not (part or numeric) and (t<b.m[11] or t>=b.m[22]-.21):
        face(c,area(r,right),JADE,.43*(1-.78*verify))
    path(c,curve(1,right),E,1,3.65)
    eq(c,r"\rightarrow\infty",(1591,gy-65),44,(1-.90*max(part*b.f(9,.6),numeric*b.f(26,.7,-.84)))*(1-b.f(14,.5,-.21)+b.f(18,.6,-.21)),color=EDGE)
    arrow(c,(1613,gy-17),(1675,gy-17),EDGE,1,3.2,12)
    if compare:
        # 三个小段取自不同位置，逐个由 [a,a+h] 映射到 [2a,2a+2h]。
        for j,u in enumerate([1,1.34,1.77]):
            ax=b.f(2,1.38,.93*(2-j))
            ay=b.f(3,1.42,.65*(2-j))
            w=.185*z
            h=200/u**2
            orig=x(u)
            left=x(u*(1+ax))
            height=h*(1-.75*ay)
            width=w*(1+ax)
            col=colors[j]
            a=compare*b.f(1,.77,.52*j)
            block(c,orig,gy,w,h,col,.28*a,col)
            block(c,left,gy,width,height,col,a*(.18+.44*(1-4*ax*(1-ax))*ay),col)
            if ax:
                guide(c,pt(orig+w/2,gy-h),pt(left+width/2,gy-height),col,.55*a)
                line(c,(left,gy+8),(left+width,gy+8),col,a,3.1)
                shine(c,(left,gy-height),col,a,4)
        txt(c,"测量副本",(1356,487),27,NOTE,b.f(2)*compare)
        txt(c,"宽 × 2",(1238,408),31,STAR,b.f(2)*compare)
        txt(c,"高 × ¼",(1476,408),31,STAR,b.f(3)*compare)
    eq(c,r"U(r)=\int_r^\infty E(x)\,dx",(960,812),69,1-b.f(4,.53,-.54))
    b.math(c,4,r"2\times\frac{1}{4}=\frac{1}{2}",{"2":pt(1238,408),"4":pt(1476,408)},(960,818),68,until=32)
    if whole:
        # x -> λx, E -> E/λ²。对每个窄条同时变换，并在右边界裁去屏外部分。
        k=b.f(32,3.88,.3)
        lam=1+k
        face(c,area(1,right),SKY,whole*.12)
        # v12：先摆出“从两倍远处开始”的淡色参照面积（原曲线下 x≥2 的部分），虚线勾边。
        # 变换后的窄带逐条落进这块参照里，两者形状相同，所以面积相等，是原面积的一半。
        ref=b.f(33,1.2,.15)*(1-b.f(5,.91,-.86))
        if ref>0:
            # 参照面积用紫色粗虚线勾边：左沿在 x=2，上沿沿场强曲线，下沿是横轴。
            # 参照面积先抬高一截出现，句 34 再落到变换后的面积上，表示两者重合。
            grip=b.f(34,1.1,.3)
            lift=62*(1-grip)
            top=[q0+[0,-lift] for q0 in curve(2,right)]
            poly=[pt(x(2),gy-lift)]+top+[pt(x(right),gy-lift)]
            face(c,poly,LILAC,.24*ref)
            rim=poly
            path(c,rim,LILAC,.95*ref,3.4,True)
            if grip:halo(c,pt(x(2),gy-48),70,LILAC,.26*sin(pi*min(1,grip*1.3)))
            txt(c,"从两倍远处开始的面积",(1420,344),27,LILAC,ref)
        for j in range(63):
            left=lam*(1+j/10)
            if left>=right:break
            stop=min(right,left+lam/10)
            # 句 34：窄带自左向右逐条发亮，显示它们与参照面积逐块重合。
            hot=b.f(34,2.6,.1)
            lit=fade(hot,j/63*.92,(j+.6)/63*.92) if hot else 0
            face(c,area(left,stop),EDGE if lit<.5 else STAR,(.62+.34*lit)*whole)
            path(c,area(left,stop),EDGE,.85*whole*(.55+.45*lit),1.6,False)
            if lit and lit<1:halo(c,pt((x(left)+x(stop))/2,gy-14),46,STAR,.30*sin(pi*lit)*whole)
            line(c,point(left),(x(left),gy),NOTE,.7*whole,1.5)
        for val,col in [(1,STAR),(1.5,SKY),(2,LILAC)]:
            shine(c,point(val*lam),col,whole,6)
            guide(c,point(val),point(val*lam),col,whole*.7)
        eq(c,r"x\to2x\qquad dx\to2\,dx",(1207,407),41,whole,color=LILAC)
        eq(c,r"E(2x)=E(x)/4",(1207,492),42,whole,color=E)
        txt(c,"整片面积一起变换",(912,738),29,NOTE,whole*(1-b.f(33,.6)))
        txt(c,"逐块重合",(912,738),29,EDGE,whole*b.f(34,.7))
        eq(c,r"U(2r)=\frac{1}{2}\,U(r)",(960,828),59,whole,b.f(34,1.1,-.34),{"U":point(2),"r":pt(x(2),gy)})
    if part or numeric:
        # 顶部单位条按每块的真实面积分配像素。首轮以首块为基准，第二轮用 kQ=4。
        total=0
        ticks=[1,2,4,8,right]
        unit=273
        bar=pt(393,747)
        group=part+numeric
        path(c,[bar,bar+[4*unit,0],bar+[4*unit,-39],bar+[0,-39]],NOTE,.65*group,2,True)
        for i,(u,nm) in enumerate([(2,"2"),(1,"1"),(.5,r"\frac{1}{2}"),(.5,r"\frac{1}{2}")]):
            a,h=ticks[i:i+2];color=colors[i]
            on=b.f(23+i,.65,-1.94) if numeric else b.f(6+i,.81,-.38)
            if on:
                poly=area(a,h)
                active=1-fade(r,a,h) if i<3 else 1
                face(c,poly,color,.57*group*on*(.14+.86*active))
                path(c,curve(a,h),color,.97*group*on,4)
                center=pt((x(a)+x(h))/2,gy-81-85*(i==0)-26*(i==1))
                if i==0:center[0]+=7
                if i==3:center+=pt(42,-90)
                guide(c,center+[0,31],point((a+h)/2),color,group*on*.71)
                item=nm if numeric else ["1",r"\frac{1}{2}",r"\frac{1}{4}",r"\cdots"][i]
                if not numeric and i==3:
                    item=r"\frac{1}{4}" if b.f(10,2.63)>.97 else item
                units=group*on*active
                eq(c,item,center+[-16,0],42,units,color=color)
                if item!=r"\cdots":txt(c,"份" if numeric else "格",center+[25,1],27,color,units)
                # 从图中每段取出面积条。第 4 段的尾巴用等比细条填满。
                if i<3 or numeric:
                    f=b.f(23+i,1.41,-1.64) if numeric else b.f(6+i,1.48,.26)
                    anchor=bar+[unit*(total+u/2),-19.5]
                    d=mix(center,anchor,f)
                    length=mix(35,u*unit,f)
                    block(c,d[0]-length/2,d[1]+19.5,length,39,color,group*.76*f*active)
                    if f<1:shine(c,d,color,.80*sin(pi*f),6)
                else:
                    for j in range(7):
                        frac=b.f(10,.84,j*.48)
                        width=.5*unit/(2**(j+1))
                        if j==6:width*=2
                        rel=.5*(1-2**(-j))
                        a0=bar+[unit*(3.5+rel),0]
                        p=mix(center,a0,frac)
                        block(c,p[0],p[1],width,39,STAR,.79*part*frac,STAR)
                if numeric and i==3:
                    eq(c,r"U(8)=\frac{1}{2}",(1441,416),43,on*group*(1-b.f(27)),color=STAR)
                if i==3 and not numeric:
                    eq(c,r"\frac{1}{8}+\frac{1}{16}+\cdots=\frac{1}{4}",(1236,423),50,group,b.f(10,2.73))
            total+=u
        txt(c,"1 格 = 2 份",(1634,191),31,NOTE,numeric)
        if not numeric:
            txt(c,"以第一块为一格",(958,861),29,NOTE,part*(1-b.f(10)))
            eq(c,r"1+\frac{1}{2}+\frac{1}{4}+\frac{1}{4}=2",(960,856),55,part,b.f(10,1.74,2.69))
            txt(c,"格",(1176,856),33,NOTE,part*b.f(10,.42,4.05))
        if numeric:
            read=b.f(27,.65,-.73)
            for j,amount in [(1,"4"),(2,"2"),(4,"1"),(8,r"\frac{1}{2}")]:
                eq(c,"U="+amount,(x(j),128),38,numeric*read,color=STAR if r==j else NOTE)
            done=r in (1,2,4)
            if done:
                eq(c,fr"U({int(r)})=\int_{{{int(r)}}}^\infty E(x)\,dx={int(4/r)}",(944,855),57,read*numeric)
                eq(c,str(int(4/r)),(1595,725),61,read*numeric,color=STAR)
                shine(c,point(r),STAR,read*numeric,7)
                txt(c,"份",(1650,727),30,STAR,read*numeric)
                txt(c,"总面积",(1590,791),25,NOTE,read*numeric)
            eq(c,r"U(r)=\frac{4}{r}",(1163,411),53,numeric)
            if not read:
                names=[r"4-2=2",r"2-1=1",r"1-\frac{1}{2}=\frac{1}{2}",r"\frac{1}{2}-0=\frac{1}{2}"]
                for j,label in enumerate(names):
                    u=b.f(23+j,1.52,-1.88)
                    v0=1-b.f(24+j,.47,-2.32 if j<3 else -1.25)
                    eq(c,label,(930,856),55,v0,u,{"4":point(1),"2":point(2),"1":point(4)})
                    txt(c,"份",(1094,857),27,NOTE,v0*fade(u,.85,1))
    # 电位降是一块面积。R 只跟横轴上的端点绑定，原函数在独立的一把标尺上读。
    if t<b.m[11]:
        if not part and not whole and not compare:
            eq(c,r"E(x)=\frac{kQ}{x^2}",(1287,418),49,1-b.f(1))
        return
    if t<b.m[36]:
        advance=b.f(12,2.86,-.5)
        faraway=b.f(18,4.21,.24)
        u=1-b.f(36,.73,-.8)
        R0=2+2*advance
        inverse=(1-faraway)/R0
        upper=min(right,1/max(1e-9,inverse))
        face(c,area(1,upper),JADE,.49*u)
        face(c,area(upper,right),SKY,.36*u)
        if advance and not faraway:face(c,area(2,R0),STAR,.45*u*b.pulse(12))
        path(c,curve(1,right),E,u,3.5)
        pos=pt(x(upper),gy)
        col=SKY
        line(c,pos,pt(pos[0],y0+19),col,u*(1-faraway),3.2)
        shine(c,pos,col,u*(1-faraway),6)
        eq(c,"R",pos+[-35,-145],44,u*(1-faraway),color=col)
        bounds.update({"R":pos,"G":pt(1000,739)})
        intro=1-b.f(14,.5,-.54)
        eq(c,r"E(x)=kQ\,\frac{1}{x^2}",(1210,442),48,intro,color=E)
        # kQ 已在积分号外。用独立的零线比较 1/x² 与 -1/x，避免把负值画成正高。
        inset=b.f(14,.86)*(1-b.f(18,.71,-.84))
        if inset:
            board(c,963,353,689,244,inset)
            def ant(a):return pt(1008+93*(a-1),450+126/a)
            line(c,(990,450),(1334,450),NOTE,.52*inset,2)
            eq(c,"0",(984,427),27,inset,color=NOTE)
            ask=inset*(1-b.f(15,.54))
            eq(c,r"G'(x)=\frac{1}{x^2}",(1482,421),39,ask,color=E)
            eq(c,"G(x)=?",(1482,525),42,ask,color=GRAD)
            fill=b.f(15,2.85,.16)
            if fill:
                hi=1+3.38*fill
                path(c,[ant(a) for a in np.linspace(1,hi,74)],GRAD,.97*inset,3.4)
                shine(c,ant(hi),GRAD,inset*(1-b.f(16)),5)
                eq(c,r"G(x)=-\frac{1}{x}",(1480,399),40,inset*b.f(15,.7,1.2),color=GRAD)
            if fill==1:
                scan=(t-b.m[15]-2.97)/3.51
                if 0<scan<1:
                    end=1+3.38*fade(scan,0,1)
                    a=span(scan,0,1,.25)*inset
                    path(c,[ant(v0) for v0 in np.linspace(max(1,end-1.27),end,39)],STAR,a*.8,4.8)
                    halo(c,ant(end),89,GRAD,.32*a)
            tan=b.f(16,2.6,-.13)
            at=ant(2)
            if tan:
                d=pt(93,-126/4)
                col=fade(tan,0,.46)
                line(c,at-.94*d*col,at+2.02*d*col,GRAD,inset,3.3)
                shine(c,at,STAR,inset,5)
                foot=at+pt(93,0);tip=at+d
                line(c,at,mix(at,foot,fade(tan,.30,.62)),JADE,.91*inset,3)
                line(c,foot,mix(foot,tip,fade(tan,.61,.99)),STAR,inset,3.7)
                eq(c,"1",at+[46,31],30,inset*fade(tan,.62,.79),color=EDGE)
                eq(c,r"\frac{1}{4}",tip+[33,22],37,inset*fade(tan,.82,1),color=STAR)
                eq(c,"x=2",(1110,565),26,inset*fade(tan,.12,.51),color=NOTE)
                eq(c,r"G'(x)=\frac{1}{x^2}",(1480,478),38,inset*b.f(16,.65,2.22),color=STAR)
                eq(c,r"E(x)=kQ\,G'(x)",(1470,554),35,inset*b.f(35,1.45,.21),color=E)
                trace(c,at,foot,JADE,(t-b.m[16]-2.38)/2.25)
                trace(c,foot,tip,STAR,(t-b.m[16]-4.22)/2.0)
                spotlight(c,(1480,478),128,STAR,(t-b.m[35]-.54)/3.8)
            if b.f(17):
                for j,i in enumerate((4,1)):
                    shine(c,ant(i),SKY if not j else LILAC,b.pulse(17)*b.f(17,.61,.52+1.1*j),7)
        # 绿色累计，蓝色余量。右端离开横轴后仍保留余量，直到极限。
        bar=b.f(12,1.18,-.52)*u
        mid=552+810*(1-inverse)
        block(c,552,735,mid-552,25,JADE,bar*.87,EDGE)
        block(c,mid,735,1362-mid,25,SKY,bar*.72,SKY)
        txt(c,"已累加",(453,723),27,EDGE,bar)
        txt(c,"剩余面积",(1481,723),27,SKY,bar)
        shine(c,(mid,723),STAR,bar,5)
        if b.f(18):
            eq(c,r"kQ/r-kQ/R",(783,682),31,b.f(18)*u,color=EDGE)
            eq(c,r"kQ/R" if not faraway else r"kQ/R\to0",(1347,681),31,b.f(18)*u,color=SKY)
            eq(c,r"R\to\infty",(1290,405),53,faraway*u,color=SKY)
        for j,end0,src,delay in [
            (12,13,r"\int_r^R E(x)\,dx",4.36),
            (13,17,r"U(r)-U(R)=kQ\int_r^R \frac{1}{x^2}\,dx",.9),
            (17,18,r"U(r)-U(R)=kQ\,[G(x)]_r^R",0),
            (18,19,r"kQ\,[G(R)-G(r)]=kQ\left[-\frac{1}{R}-\left(-\frac{1}{r}\right)\right]",0),
            (19,36,r"U(r)=\int_r^\infty E(x)\,dx=\frac{kQ}{r}",0)]:
            b.math(c,j,src,bounds,(960,839),59,until=end0,d=1.62,delay=delay)
    if verify:
        # 将积分下限向右移动 h。电位差是抽走的条带的负面积，条带平均高为 4/(1+h)。
        active=b.f(37,.69,-2.43)*verify
        face(c,area(r,right),JADE,.52*verify)
        if step:
            face(c,area(1,r),Q,.70*active)
            path(c,curve(1,r),Q,active,4)
            line(c,(x(1),gy+68),(xr,gy+68),LILAC,active,3.4)
            eq(c,"h",((x(1)+xr)/2,gy+93),37,active,color=LILAC)
        secant=b.f(20,1.62,-.9)*verify
        if secant:
            path(c,[pt(x(i),gy-200/i) for i in np.linspace(1,right,164)],SKY,secant,3.4)
            p=point(1);q=pt(xr,gy-200/r)
            line(c,p-pt(.17*z,-.17*200/r),p+pt(1.18*z,1.18*200/r),GRAD,secant,3.5)
            guide(c,p,(xr,p[1]),SKY,secant)
            line(c,(xr,p[1]),q,SKY,secant,3.2)
            shine(c,q,SKY,secant,5.5)
            arrow(c,pt(x(1),gy),pt(x(1),gy-200/r),STAR,secant,4.8,15)
            line(c,(x(1),gy-200/r),(xr,gy-200/r),STAR,secant,4)
            for k0,(color,fn) in enumerate([(SKY,"U(x)"),(E,"E(x)")]):
                line(c,(1120,400+64*k0),(1195,400+64*k0),color,secant,4)
                eq(c,fn,(1274,400+64*k0),41,secant,color=color)
            txt(c,"归一化刻度",(1439,432),24,NOTE,secant)
        txt(c,"移走一条面积",(1005,470),30,Q,active*(1-b.f(20,.63,-.8)))
        b.math(c,37,r"\Delta U=U(r+h)-U(r)=-\int_r^{r+h} E(x)\,dx",bounds,(960,835),59,until=20,d=1.93)
        b.math(c,20,r"-\frac{\Delta U}{h}=\frac{1}{h}\int_r^{r+h} E(x)\,dx",bounds,(960,835),58,until=21)
        b.math(c,21,r"E_r=\lim_{h\to0}\left(-\frac{\Delta U}{h}\right)=-\frac{dU}{dr}=\frac{kQ}{r^2}",bounds,(960,835),60,until=22,d=2.17,delay=1.53)
    # v12：电位随距离的曲线不再只给公式。把三个已算出的电位（半径 1、2、4 处的 4、2、1 份）
    # 按同一把高度尺落到图上，再连成曲线，与金色场强曲线共用横轴。
    fadeout=1.0   # 这两句是本镜头最后两句，曲线保持到镜头结束。
    d0=b.f(30,1.1,.35)
    if d0>0 and fadeout>0:
        ups=lambda a0: pt(x(a0),gy-200/a0)
        for j,(rad,val) in enumerate([(1,"4"),(2,"2"),(4,"1")]):
            f0=fade(d0,.30*j,.30*j+.62)
            if f0<=0:continue
            top=pt(x(rad),128);dest=ups(rad)
            guide(c,top,dest,GRAD,.55*f0*(1-b.f(31,.5))*fadeout)
            pos=mix(top,dest,f0)
            shine(c,pos,GRAD,min(1,4*f0)*fadeout,6)
            eq(c,"U="+val,top,38,min(1,5*(1-f0))*fade(1-numeric,.72,1)*(1-b.f(31,.6))*fadeout,color=STAR)
            if f0>=1:
                shine(c,dest,GRAD,fadeout,6.5)
                eq(c,val,dest+[24,-4],34,b.f(31,.5,.9+.3*j)*fadeout,color=GRAD)
        link=b.f(31,2.2,.2)
        if link>0:
            # 曲线只画到当前刻度的右边界以内。镜头收尾时横轴会拉宽，x=8 的点会移出画面。
            stop=min(8,right-.05)
            path(c,[ups(a0) for a0 in np.linspace(1,1+link*(stop-1),160)],GRAD,.96*link**.3*fadeout,3.8)
            shine(c,ups(1+link*(stop-1)),GRAD,link**.3*fadeout,5)
            eq(c,r"U=\frac{4}{r}",(1050,411),53,b.f(31,.6,1.6)*fadeout,color=GRAD)
            if link>.97 and x(8)+40<1655:
                eq(c,r"\frac{1}{2}",ups(8)+[-46,-14],34,b.f(31,.5,2.0)*fadeout,color=GRAD)
    if t>=b.m[22] and t<b.m[23] and not numeric:
        eq(c,r"kQ=4\qquad U=\frac{4}{r}\qquad E=\frac{4}{r^2}",(960,814),60,1-b.f(23,.55,-2.87),b.f(22,1.22),bounds)
SCENES.extend([chart,chart])
def equipotential(s,c,b):
    t=b.t
    if t>=b.m[44]-1:
        recap(s,c,b)
        return
    pull=fade(t,0,2.15);sweep=fade(t,1.58,5.78)
    turn=fade(t,1.70,7.2)
    split=b.f(23,2.38)
    trial=b.f(5,1.07,-.78)
    add=b.f(5,2.27)*(1-b.f(12,.82,-1.38))
    measure=b.f(6,2.2)*(1-b.f(12,1.42,-1.25))
    limit=b.f(12,1.28,-.69)*(1-b.f(17,.65,-2.34))
    zoomout=b.f(5,1.65)*(1-b.f(17,1.58,-1.58))
    direction=b.f(17,1.54,-1.45)*(1-split)
    showstep=b.f(18,.9,-.19)
    # 扫过所有方向，再回到刚才上升率的最大值。投影与标尺使用同一个有向长度。
    phi=pi/2*(b.f(19,2.35,-2.56)+b.f(20,2.66,-2.95))+pi*b.f(21,3.05,-2.37)
    phi-=pi*b.f(21,1.89,1.02)
    flat=fade(t,b.begin-1.95,b.begin+.04)-.30*trial+.30*b.f(5,1.61)
    rot=(1-flat)*(-.46*pull+.72*turn)
    # 同一平面内看大小；移出平面时，围绕半径缓慢转到斜视。
    oblique=b.f(29,1.77,-.18)*(1-b.f(32,1.64,-1.72))
    along=b.f(29,1.72,2.35)*(1-b.f(31,1.79,-.18))
    s.cam(343+544*pull-309*split-213*limit,258+212*pull+13*split-105*zoomout,218-138*pull+5*split-21*zoomout,
          rot-.12*oblique*(1-along),.28*pull*(1-flat)+.63*oblique+(pi/2-.63)*along,
          1-.94*pull*(1-flat)-.63*oblique*(1-along),sweep=sweep,openq=fade(t,2.4,5.8))
    s.aura(size=3.81,a=.29*pull,n=18)
    s.charge(O,.19+.164*pull,Q)
    s.ray(O,(6.15-1.98*pull)*X,.77-.56*trial)
    def unit(theta):return X*cos(theta)+Y*sin(theta)
    replay=sin(pi*b.between(1,2))**2
    theta=-.96*(1-b.mov)*fade(t,2.71,5.72)-.95*replay
    r=4-2*fade(t,2.73,5.72)
    N=unit(theta);T=unit(theta+pi/2)
    P=r*N
    tangent=P+1.12*T
    H=P+1.26*4*N/r**2;G=P-1.26*N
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
    # v12：测量副本分三段转动。先起步，再转到九十度停住（与梯度还差一半），最后转满半圈与梯度重合。
    flip=(45*b.f(32,.9,.2)+45*b.f(33,1.1,.55)+90*b.f(34,1.15,.35))/180
    field=turn*(1-trial+split+limit)
    assert abs(float(N@T))<1e-12 and np.dot(P,H-P)>0 and np.linalg.norm(np.cross(P,H-P))<1.e-10
    s.vec(P,H,E,field*(1-.60*b.f(32,.85)),3.85)
    if flip:
        # 只转动同一支测量副本，真实的场保留在固定点。
        s.vec(P,P+1.26*unit(pi*flip),E,1,4.83)
    if not trial:
        s.rod(O,P,1.27/s.zoom,LILAC,turn*.86)
    else:assert abs(theta)<1.e-7
    s.vec(P,tangent,JADE,b.mov*(1-trial),4.26)
    s.vec(P,G,GRAD,b.f(21,1.15,2.52)*(1-.88*b.f(38,.83)*(1-b.f(24,1.6))),4.42)
    for a,h in zip(np.linspace(-.96,theta,44)[:-1],np.linspace(-.96,theta,44)[1:]):
        if abs(a-h)>1e-5:s.rod(2*unit(a),2*unit(h),.024,JADE,b.mov*(1-trial))
    if add:
        for j in (1,4/3,2,4):s.ball(j*X,.058,STAR,add)
    # 外端 P 固定。内端 a 从 1 靠近 2；差商化简为 2/a，避免零除。
    steps=[b.f(14,1.85,.10),b.f(15,1.74,-1.79),b.f(16,1.75,-1.99)]
    near=1+steps[0]/3+4*steps[1]/15+2*steps[2]/5
    dr=2-near
    loss=4/near-2
    avg=2/near
    if limit:
        if 1<near<2:s.shell(O,ONES*near,STEEL,limit*steps[0]*(1-steps[2])*.82)
        s.ball(near*X,.121,EDGE,limit*(1-steps[-1]))
        s.rod(near*X,P,.036,EDGE,limit)
        # 平均值只出现在独立的尺上，P 处的真实场不因另一点移动而改变。
    if direction:
        U=unit(phi)
        track=showstep*direction*(1-b.f(21,.48,2.63))
        s.vec(P,P+1.70*U,JADE,track,4.23)
        arc=np.linspace(0,phi,40)
        for a,h0 in zip(arc,arc[1:]):
            if h0-a>.0001:s.rod(P+1.70*unit(a),P+1.70*unit(h0),.009,EDGE,.49*direction)
    # 验证方向：x、y、(-x+√3 z)/2。第三支带非零深度分量。
    test=b.f(24,1.52)*(1-b.f(32,1.05,-.99))
    a0=pi/4*b.f(24,2.51)*(1-b.f(27,1.67,-1.82))+pi/2*b.f(28,1.69,-1.85)
    a1=pi/2*b.f(29,2.62,.16)
    unitstep=cos(a1)*unit(a0)+sin(a1)*(-.5*X+sqrt(.75)*Z)
    probe=P+1.94*unitstep
    brief=split*b.f(38,.85,-.21)*(1-b.f(24,.76,-.88))
    walk=b.f(38,1.91,.36)
    ells=.79-.64*b.f(41,2.0,-.12)
    if brief:
        s.ball(P+X*walk*ells,.073,STAR,brief)
        s.vec(P+.35*Y,P+.35*Y+ells*X,JADE,brief,3.78)
    if test:
        s.vec(P,mix(P,probe,test),JADE,test,5.6)
        assert abs(unitstep@unitstep-1)<1e-8
        for j,d0 in enumerate((X,Y,-.5*X+sqrt(.75)*Z)):
            s.vec(P,P+d0*1.94,JADE,b.f(31,1.4,.32*j)*test*.61,2.1)
    s.paint(c)
    A=s.project(O);p=s.project(P);h=s.project(H);g=s.project(G);tp=s.project(tangent)
    if pull<1:
        y=mix(614,A[1],pull)
        scale_r(c,A[0],y,A[0]+s.zoom*6.1,1-pull)
        board(c,212,349,1496,345,1-fade(t,0,.61))
        line(c,p,pt(p[0],y),R,1-pull,2.6)
    eq(c,"Q",A+[0,-59],39,1-pull)
    for j,number,angle,dy in [(1,"4",2.43,-142),(2,"2",pi,0),(4,"1",3.73,185)]:
        a=fade(t,1.72,3.43)*(1-trial)
        origin=s.project(j*X)
        end=s.project(j*unit(angle))
        point=mix(origin,end,a)
        shine(c,point,LILAC,1-trial,5.5)
        eq(c,str(j),origin+[0,66],35,1-fade(t,1.72,3.43),color=LILAC)
        dest=A+[-478,dy]
        guide(c,dest+[74,0],point,SKY,a*.79)
        eq(c,"U="+number,dest,47,a,color=STAR)
    eq(c,r"\vec E",h+[32,-29],42,field*(1-.61*flip))
    eq(c,r"d\vec l",tp+[0,-34],40,b.mov*(1-trial),color=JADE)
    if 0<b.mov and trial<1:
        # 正视之后才标直角。半径、场强和微位移均由当前点的局部正交基产生。
        if abs(np.dot(T,H-P))<1e-9 and flat>.999:
            path(c,[s.project(P+.29*d) for d in (N,N+T,T)],STAR,b.mov*(1-trial),3.2)
        explain=b.f(1,.78)*(1-trial)
        eq(c,r"\vec E\perp d\vec l",(1475,506),51,explain,b.f(1,1.83,.55),{"E":h,"l":tp})
        eq(c,r"E\cos90^\circ=0",(1475,592),43,explain,b.f(37,1.26),{"E":h},color=STAR)
        if b.f(37):
            guide(c,h,p,STAR,explain)
            shine(c,p,STAR,explain,6)
    link={"E":h,"∇":g,"U":p,"l":tp,"W":p}
    txt(c,"沿球面走，半径不变",(1452,426),30,STAR,b.f(1)*(1-trial))
    b.math(c,3,r"dW=q\vec E\cdot d\vec l=0",link,(960,871),58,until=5,d=1.18)
    if add:
        radii=[1,4/3,2,4]
        pts=[s.project(j*X) for j in radii]
        txt(c,"相邻两层 · 电位都降一份",(960,656),31,STAR,add*(1-b.f(12,.54,-2.02)))
        for j,(rad,val) in enumerate(zip(radii,["4","3","2","1"])):
            anchor=pts[j]
            mark=pt(429+354*(rad-1),806)
            d=mix(anchor,mark,measure)
            loc=A+pt(-498,[-138,-42,60,169][j])
            dotpos=s.project(rad*unit([2.20,2.87,3.40,3.79][j]))
            # 对应数值与球壳上的同一纬线一起亮起，尚未取下距离尺时不给出大小顺序。
            ph=(t-b.m[4]+2.72-1.75*j)/2.95
            if 0<ph<1:
                phase=sin(pi*ph)**2*add
                halo(c,loc,113,STAR,.22*phase)
                angle=np.linspace(0,TAU,101)
                ring=[s.project(rad*unit(a0)) for a0 in angle]
                path(c,ring,SKY,.59*phase,3.8,True)
                shine(c,anchor,EDGE,phase,8)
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
        a=s.project(near*X)
        txt(c,"固定 P    半径 2",p+[164,-136],29,STAR,limit)
        guide(c,p+[127,-111],p+[2,-22],NOTE,limit*.50)
        eq(c,"P",p+[10,-42],37,limit)
        shine(c,a,EDGE,limit*(1-steps[2]),6)
        # 两条等比例尺，0 在正下方；箭头长度在独立的场强刻度上读取。
        stable=all(k in (0,1) for k in steps)
        index=round(sum(steps))
        col0=LILAC
        focus=limit*(1-steps[2])
        board(c,131,169,258,263,focus)
        txt(c,"内侧测量点",(260,209),27,EDGE,focus)
        path(c,[(389,298),(490,298),(a[0],298),a],EDGE,.8*focus,1.96)
        if stable and index<3:
            eq(c,["r=1",r"r=\frac{4}{3}",r"r=\frac{8}{5}"][index],(260,287),49,limit,color=LILAC)
            eq(c,["U=4","U=3",r"U=\frac{5}{2}"][index],(260,376),52,limit,color=STAR)
        eq(c,"U=2",p+[69,72],38,limit,color=STAR)
        for i,(name,d,co) in enumerate([(r"\Delta r",dr,col0),(r"|\Delta U|",loss,STAR)]):
            y=686+i*85
            right=pt(p[0],y);left=right-pt(204*d,0)
            line(c,right-[410,0],right,NOTE,.32*limit,1.8)
            for k in range(3):
                dest=right-[204*k,0]
                line(c,dest-[0,10],dest+[0,10],co,limit*.74,2.5)
            if i==0:
                guide(c,a,left,EDGE,limit*.67)
                guide(c,p,right,LILAC,limit*.67)
            line(c,left,right,co,limit,7)
            shine(c,left,co,limit,6)
            eq(c,name,pt(273,y),43,limit,color=co)
            if stable:
                val=[["1",r"\frac{2}{3}",r"\frac{2}{5}",r"\to0"],["2","1",r"\frac{1}{2}",r"\to0"]][i][index]
                eq(c,val,(929,y),42,limit,color=co)
        origin=pt(1174,433)
        txt(c,"沿半径的平均场强",(1398,239),32,E,limit)
        guide(c,h,origin+[209,-101],E,limit*.34)
        arrow(c,origin+[0,-101],origin+[209,-101],E,limit,5,20)
        guide(c,origin+[209,-101],origin+[209,0],E,limit)
        txt(c,"P 点真实场强",(1528,333),27,E,limit)
        txt(c,"区间平均",(1080,434),27,STAR,limit)
        for k in (0,1,2):
            pos=origin+[209*k,0]
            line(c,pos-[0,26],pos+[0,29],NOTE,.69*limit,2)
            eq(c,str(k),pos+[0,66],36,limit,color=NOTE)
        arrow(c,origin,origin+[209*avg,0],STAR,limit,6,21)
        if stable:
            val=["2",r"\frac{3}{2}",r"\frac{5}{4}","1"][index]
            eq(c,(r"\overline{E}_r=\frac{|\Delta U|}{\Delta r}=" if index<3 else r"E(P)=")+val,(1395,620),56,limit)
        else:
            eq(c,r"\overline{E}_r=\frac{|\Delta U|}{\Delta r}",(1395,620),54,limit)
        if steps[2]==1:
            eq(c,r"E(P)=\lim_{\Delta r\to0}\frac{|\Delta U|}{\Delta r}=1",(1062,872),56,limit,
               b.f(16,1.61,-.33),{"U":pt(278,771),"r":pt(273,686),"E":origin})
    if direction:
        amt=-cos(phi)*showstep
        col=E if amt<-.01 else GRAD if amt>.01 else JADE
        foot=s.project(P+1.7*cos(phi)*X)
        tip=s.project(P+1.7*unit(phi))
        guide(c,tip,foot,EDGE,track)
        mid=pt(960,876)
        txt(c,"沿半径的投影",(536,339),27,EDGE,track)
        txt(c,"每单位路程的电位变化",(960,800),30,NOTE,direction)
        # 读数始终左负右正。电位的径向变化率与电场投影反号。
        line(c,mid-[289,0],mid+[289,0],SKY,direction*.52,3)
        for u0 in (-1,0,1):line(c,mid+[289*u0,-11],mid+[289*u0,11],NOTE,direction*.76,2)
        end=mid+[289*amt,0]
        line(c,p,foot,col,.83*track,6)
        guide(c,foot,end,col,.46*track)
        line(c,mid,end,col,direction,8);shine(c,end,col,direction,7)
        for word,x1,co in [("下降  −",560,E),("上升  ＋",1360,GRAD)]:txt(c,word,(x1,878),30,co,direction)
        txt(c,"零",(960,915),22,NOTE,direction)
        shine(c,p,STAR,direction,5)
        eq(c,"P",p+[20,43],34,direction)
        if phi in (0,pi/2,pi):
            j=round(2*phi/pi)
            txt(c,["向外 · 电位降低","切向 · 一阶不变","向内 · 电位升高"][j],(1472,401),33,col,direction*b.f(18+j,.39))
            eq(c,[r"\frac{dU}{dl}<0",r"\frac{dU}{dl}=0",r"\frac{dU}{dl}>0"][j],(1472,491),49,direction*b.f(18+j,.62),color=col)
        eq(c,r"\nabla U",g+[-13,52],42,b.f(21,1.05,2.62)*direction*(1-fade(split,0,.35)),color=GRAD)
        if b.f(20):
            shine(c,mid+[289,0],GRAD,b.f(20)*direction,6)
            txt(c,"最大上升率",(1249,822),24,GRAD,b.f(20)*direction)
    if not split:return
    label=fade(split,.48,1)*(1-.9*brief)
    eq(c,r"\nabla U",g+[-8,57 if oblique<.50 else -57],41,label*abs(2*oblique-1),color=GRAD)
    if brief:
        # 电位槽的基线共用。B 由同一测量步的终点决定，沿途电位始终取 4/r。
        eq(c,"A",p+[-24,52],33,brief)
        dest=s.project(P+X*walk*ells)
        eq(c,"B",dest+[32,52],33,brief*walk)
        eq(c,r"d\vec l",p+[46,-84],38,brief,color=EDGE)
        yA=271
        yB=562-582/(2+walk*ells)
        board(c,1020,152,726,420,brief)
        txt(c,"同一步 · 两端电位",(1372,203),29,NOTE,brief)
        for j,(col,y) in enumerate(((LILAC,yA),(SKY,yB))):
            block(c,1152+375*j,562,104,562-y,col,.58*brief,col)
            eq(c,["U_A","U_B"][j],(1204+375*j,y+46),45,brief,color=MILK)
            guide(c,(1256,y),(1527,y),col,brief)
        if walk:
            arrow(c,(1387,yA),(1387,yB),STAR,brief,4.4,14)
            txt(c,"电位下降",(1387,468),30,STAR,brief)
        eq(c,r"dW>0",(592,784),55,brief*b.f(38,.86,1.48),color=STAR)
        for j,end0,src in [(37,38,r"U_A-U_B=W_{AB}/q"),
                 (38,39,r"\Delta U=U_B-U_A=-W_{AB}/q"),
                 (39,40,r"dU=-\frac{dW}{q}=-\vec E\cdot d\vec l"),
                 (40,24,r"\frac{dU}{dl}=-\vec E\cdot\frac{d\vec l}{dl}=-\vec E\cdot\hat l")]:
            b.math(c,j,src,{"U":pt(1204,yA),"W":pt(586,784),"E":h,"l":p+[36,-61]},(1382,705),53,until=end0,d=2.03)
        txt(c,"终点减起点",(1387,829),30,EDGE,b.f(40)*brief*(1-b.f(42)))
        txt(c,"位移除以步长，留下单位方向",(1387,829),28,EDGE,b.f(42,1.3,1.96)*brief)
    if test:
        tip=s.project(probe)
        link["l"]=tip
        eq(c,r"\hat l",tip+[31,-33+79*oblique],41,test,color=JADE)
        shine(c,p,STAR,test,5)
        if oblique:
            quad=v.g.corners(lambda x,y:s.project(P+2.04*x*X+2.05*y*Y))
            face(c,quad,SKY,.05*oblique)
            path(c,quad,SKY,.36*oblique*(1-along),1.8,True)
            txt(c,"转出原平面",(552,874),28,EDGE,oblique*(1-along))
        guide(c,s.project(P-1.75*unitstep),p,EDGE,test*.72)
        # 原矢量尖端投向单位方向轴。保留正负，场强取反后才送入第二根滑尺。
        for row,(vec,col,src) in enumerate([(G-P,GRAD,r"\frac{dU}{dl}=\nabla U\cdot\hat l"),
                                  (H-P,E,r"\frac{dU}{dl}=-\vec E\cdot\hat l")]):
            scalar=float(vec@unitstep)
            result=scalar/1.26*(-1 if row else 1)
            origin=s.project(P+vec)
            fpt=s.project(P+scalar*unitstep)
            assert abs((vec-scalar*unitstep)@unitstep)<1e-8
            drop=b.f(25+row,1.34,.24)
            show=test*b.f(25+row,1.31,.71)
            if show:
                guide(c,origin,mix(origin,fpt,drop),col,show)
                line(c,p,fpt,col,show*.88,5.2)
                shine(c,fpt,col,show,5)
                if np.linalg.norm(fpt-origin)>31 and np.linalg.norm(p-fpt)>29 and (oblique==0 or along>.999):
                    axis=norm(p-fpt);side=norm(origin-fpt)
                    path(c,[fpt+axis*13,fpt+(axis+side)*13,fpt+side*13],NOTE,show,1.86)
            y=174+198*row
            b.math(c,25+row,src,link,(1363,y),53,until=32,d=1.75,delay=.83)
            begin=pt(1365,y+94)
            out=begin+pt(190*result,0)
            line(c,begin-[190,0],begin+[190,0],NOTE,.65*show,2.6)
            for sign in [-1,0,1]:
                k=begin+[190*sign,0]
                line(c,k-[0,9],k+[0,9],NOTE,.82*show,2.1)
            f=b.f(25+row,1.27,1.33)
            line(c,begin,mix(begin,out,f),col,show,8)
            shine(c,mix(begin,out,f),col,show,6)
            if 0<f<1:shine(c,mix(fpt,out,f),col,test*sin(pi*f),6)
            for sign,word in [(-1,"下降 −"),(1,"上升 +")]:
                txt(c,word,begin+[sign*262,0],27,NOTE,show)
            for num,val in [(-1,"-1"),(0,"0"),(.5,r"+\frac{1}{2}")]:
                if abs(result-num)<1e-7:eq(c,val,(1792,y+94),44,show*f,color=col)
        if along>.96:
            a=fade(along,.96,1)*test
            path(c,[p+55*pt(-cos(w),sin(w)) for w in np.linspace(0,pi/3,41)],STAR,a,2.3)
            eq(c,r"60^\circ",p+[-76,46],29,a,color=STAR)
            eq(c,r"|\nabla U|\cos60^\circ=\frac{|\nabla U|}{2}",(574,865),45,a,b.f(30,1.1,-.27),color=STAR)
        note=test*(1-b.f(27,.84,-1.27))
        eq(c,r"|\hat l|=1",(1376,640),44,note,color=EDGE)
        txt(c,"沿同一个方向，比较每单位路程的电位变化",(1376,725),26,NOTE,note)
    # 三个不共面的单位向量构成一组基，保留每次测量，不把三次演示当成一般性的证明。
    results=b.f(27,.72,-.81)*(1-b.f(35,1,-.97))
    if results:
        board(c,1010,548,739,301,results)
        txt(c,"所选方向",(1149,592),27,NOTE,results)
        eq(c,r"\nabla U\cdot\hat l",(1383,592),36,results,color=GRAD)
        eq(c,r"-\vec E\cdot\hat l",(1613,592),36,results,color=E)
        for j,(key,word,val) in enumerate(((27,"向外","-1"),(28,"切向","0"),(30,"斜向内",r"+\frac{1}{2}"))):
            y=655+69*j; f=b.f(key,.75,.15)*results
            txt(c,word,(1149,y),27,NOTE,f)
            for x,col in ((1383,GRAD),(1613,E)):
                eq(c,val,(x,y),39,f,color=col)
            eq(c,"=",(1495,y),38,b.f(key,.58,.88)*results,color=STAR)
        txt(c,"三对投影分别相同",(1379,895),27,EDGE,b.f(31)*results)
        eq(c,r"(\nabla U+\vec E)\cdot\hat l_i=0",(575,780),44,b.f(43)*(1-b.f(32)),color=STAR)
    if b.f(32):
        tip=s.project(P+1.26*unit(pi*flip))
        mid=pt(1378,330)
        live=1-b.f(36,.9)
        txt(c,"同一支测量副本 · 转动",(565,854),28,STAR,b.f(32,.65,.72)*live)
        eq(c,r"-\vec E",g+[0,-63],42,fade(flip,.90,1)*live,color=E)
        # 走过的弧线保留，已转过的角度用刻度标出。
        if flip:
            arc=[s.project(P+1.26*unit(z)) for z in np.linspace(0,pi*flip,72)]
            path(c,arc,STAR,.62*live,2.3)
            if pi*flip>=pi/2-.02:
                top90=s.project(P+1.26*Y)
                dot(c,top90,4.5,STAR,.9*live)
                eq(c,"90°",top90+[-6,-30],30,b.f(33,.3)*live,color=STAR)
            if 0<flip<1:shine(c,tip,STAR,.9*live,6)
        # 九十度处停住时，用粉色弧线标出它与梯度之间的夹角。
        hold=fade(flip,.47,.5)*(1-fade(flip,.5,.53))
        if hold:
            halo(c,tip,58,STAR,.40*hold*live)
            path(c,[s.project(P+.62*unit(z)) for z in np.linspace(pi*.5,pi,24)],GRAD,.85*hold*live,2.4)
            txt(c,"还差 90°",(698,646),30,GRAD,hold*live)
        # 转满半圈：副本与梯度重合，一起发亮。
        done=fade(flip,.93,1)*live
        if done:
            halo(c,g,62,GRAD,.42*done)
            halo(c,g,92,STAR,.16*done)
            txt(c,"与梯度重合",(698,646),30,STAR,done*(1-b.f(35,.6)))
        eq(c,r"\nabla U=-\vec E",mid,66,1-b.f(35,.87),b.f(34,.9,1.25),{"∇":g,"E":tip})
        b.math(c,35,r"\vec E=-\nabla U",{"E":h,"∇":g},(1378,389),84,d=2.16,delay=.68)
        txt(c,"垂直等位面，指向低电位",(1378,542),32,STAR,b.f(36,.91))
        ink(c,NIGHT,b.f(44,.76,-1.76));c.paint()
def recap(s,c,b):
    u=b.t-b.m[44]
    pull=fade(u,1.20,3.21)
    slope=b.f(45,1.68)
    s.cam(557,479,193,-.30+.29*pull,.13*(1-pull),.44+.56*slope)
    s.charge(O,.211,Q)
    s.aura(size=1.57,a=.74,n=30)
    s.shell(O,1.44*ONES,STEEL,pull)
    s.shell(O,1.96*ONES,STEEL,slope*.69)
    r=1.0+.44*pull+.52*slope
    s.charge(X*r,.077*(1-pull),Q)
    s.ball(X*r,.045,STAR,pull)
    s.vec(X*r,X*(r+.87/r**2),E,1,4)
    s.paint(c)
    p=s.project(r*X)
    txt(c,"测量点",p+[25,-36],25,STAR,pull)
    guide(c,p,p+[0,123],LILAC,slope)
    sc=s.center
    line(c,sc+[0,123],p+[0,123],LILAC,slope,3.6)
    for j,(a,src,caption) in enumerate([(fade(u,-.61,.57),r"\vec E=\frac{\vec F}{q}","单位电荷受力"),
            (pull,r"\oiint_S\vec E\cdot d\vec S=\frac{Q_{\rm in}}{\varepsilon_0}","闭合面上的净通量"),
            (slope,r"U_A-U_B=\int_A^B\vec E\cdot d\vec l","沿途累加得到电位降"),
            (b.f(45,1.04,1.42),r"\vec E=-\nabla U","变化率给出电场")]):
        y=179+206*j
        txt(c,caption,(1325,y),27,NOTE,a)
        eq(c,src,(1325,y+83),51,a,a,{"E":p,"Q":sc,"U":p+[0,123]})
        if a>=.97:
            focus=span(u,[.48,2.1,4.72,6.53][j],[2.1,4.33,6.54,9.24][j],.58)
            halo(c,(1325,y+82),154,[E,PHI,EDGE,GRAD][j],.14*focus)
    if slope:
        trace(c,sc+[0,123],p+[0,123],LILAC,(u-4.74)/2.31)
        arrow(c,p,p-pt(87,0),GRAD,fade(u,6.65,7.92),4.1,14)
    ink(c,NIGHT,1-fade(u,-1,-.33));c.paint()

SCENES.append(equipotential)

if __name__=="__main__":
    track()
    render(range(len(SCENES)))
    finish()

