"""第一章慢讲版。与 ch1_derivation.py 放在同一目录，用 Python 3.11 运行。
沿用第一版依赖，另需 edge-tts、imageio-ffmpeg 和 soundfile。首次合成语音需联网。
"""
import asyncio
from pathlib import Path
import subprocess
import tempfile
from math import pi

import edge_tts
import imageio_ffmpeg
import numpy as np
import soundfile as sf
from manim import Scene, Camera, UpdateFromAlphaFunc, linear, tempconfig

import ch1_derivation as art
from ch1_derivation import (BLUE, GOLD, MINT, VIOLET, WHITE, SOFT, INK, MID, LEFT,
                            RIGHT, fade, span, mix, label, equation, number, row,
                            separator, dot, halo, line, arrow, orbit, arc_arrow)

ROOT = Path(__file__).resolve().parent
STEM = "ch1-derivation-v2"
FPS, SR = 30, 24000
VOICE = "zh-CN-XiaoxiaoNeural"
RATE = "-4%"
# 每句结尾的留白，单位为秒。首尾静音在合成后另行裁掉。
DIV = [
    ("想象水从一点往外冒，散度告诉我们冒得有多强。", .55),
    ("先看盒子，蓝色箭头流进来，金色箭头流出去。", .55),
    ("每秒流出十立方米，流入六立方米。", .42),
    ("十减六，净通量就是每秒四立方米。", .65),
    ("那每立方米，平均净流出多少呢？", .44),
    ("用净通量除以体积，四除以八，得到零点五。", .8),
    ("盯住这个比值，慢慢缩小盒子。", .42),
    ("盒子越小，比值越接近一。", .85),
    ("体积趋近于零，比值的极限就是这一点的散度。", .95),
    ("再看这两个盒子，把它们拼起来。", .6),
    ("从左边流出去的，正好流进右边。", .46),
    ("公共面上的通量相互抵消，只剩外表面的净通量。", .75),
    ("把整个体积内的散度积分，结果就等于这个净通量。", .38),
    ("这就是高斯散度定理。", 1.28),
]
CURL = [
    ("想知道水流会不会打转，放个小桨轮试试。", .52),
    ("看金色桨叶，转得越快，这里的旋度就越大。", .65),
    ("在中心，指向屏幕外的旋度分量，是桨轮角速度的两倍。", .8),
    ("现在看金色圆圈，沿着它逆时针走。", .48),
    ("每一小段，用沿着走向的速度分量，乘以这段的长度。", .38),
    ("把这些数加起来，就得到环量。", .52),
    ("环量除以圆的面积，这里得到一。", .7),
    ("注意这个比值，慢慢缩小圆圈。", .35),
    ("圆圈越小，比值越接近二。", .85),
    ("这个极限，就是旋度在法线方向的分量。", .9),
    ("再把两个小回路拼起来。", .5),
    ("看公共边，一边向上，一边向下。", .5),
    ("方向相反，两项抵消，只剩外圈的环量。", .65),
    ("把旋度的法向分量在曲面上积分，就得到边界的环量。", .35),
    ("这就是斯托克斯定理。", 1.26),
]


async def synthesize(cache):
    limit = asyncio.Semaphore(3)

    async def sentence(text):
        path = cache / (text+".mp3")
        if path.exists() and path.stat().st_size > 1000:
            return
        async with limit:
            # “分量”在矢量分析里读 fēn liàng，字幕仍用正确的数学术语。
            spoken = text.replace("分量", "芬亮")
            await edge_tts.Communicate(spoken, VOICE, rate=RATE).save(str(path))

    await asyncio.gather(*(sentence(text) for text, _ in DIV+CURL))


def speech(cache, text):
    data, rate = sf.read(cache / (text+".mp3"), dtype="float32")
    assert rate == SR
    active = np.flatnonzero(abs(data) > .003)
    x = data[max(0, active[0]-720):active[-1]+960].copy()
    x[:120] *= np.linspace(0,1,120)
    x[-120:] *= np.linspace(1,0,120)
    return x


def stamp(t):
    seconds, ms = divmod(round(t*1000),1000)
    return f"00:{seconds//60:02}:{seconds%60:02},{ms:03}"


def soundtrack(cache):
    """字幕和动画共用同一组音频采样位置。每句末尾留白，动作保持终态。"""
    audio = [np.zeros(round(.6*SR))]
    cues, captions = [], []
    for i,(text,gap) in enumerate(DIV+CURL):
        x = speech(cache,text)
        x *= min(.095 / np.sqrt(np.mean(x*x)), .88 / np.max(abs(x)))
        start = sum(map(len,audio))/SR
        end = start + len(x)/SR
        cues.append((start,end,text))
        captions.append(f"{i+1}\n{stamp(start)} --> {stamp(end+.13)}\n{text}\n")
        audio.extend((x,np.zeros(round(gap*SR))))
    samples = np.concatenate(audio)
    frames = int(np.ceil(len(samples)*FPS/SR))
    assert 90*FPS <= frames <= 120*FPS
    sf.write(cache/"voice.wav",np.pad(samples,(0,frames*SR//FPS-len(samples))),SR)
    (cache/(STEM+".srt")).write_text("\n".join(captions),encoding="utf8")
    return cues, frames


def angular_motion(t, start, slow):
    # 对中心角速度关于真实秒数积分。讲解停顿不改变转速。
    k, angle = .6, .6*t
    for a, duration, change in [(start,80/FPS,.8),(slow,40/FPS,-.4)]:
        v = max(0,t-a)
        u = min(v,duration)
        k += change*u/duration
        angle += change*(u*u/(2*duration)+v-u)
    return k, angle


def title(c, s, a, color=WHITE):
    label(c,s,MID,294,46,color,a,"bold",maxw=702)


def subtitle(c, text, elapsed, left):
    a = min(fade(elapsed,-.04,.075),fade(left,-.13,0))
    if a:
        label(c,text,960,985,44,WHITE,a,"bold",maxw=1740)


def meters(c, q, curl, r):
    """先引入分子，再给分母。收缩期间只保留同一组量的动态读数。"""
    n, size, ratio = art.readings(r,curl)
    first = 5 if curl else 3
    end = 9 if curl else 8
    a = span(q,first+.46,end-.03,.23)
    if a <= 0:
        return
    if curl:
        row(c,478,"环量",r"\Gamma",n,"m²/s",a,GOLD)
        row(c,588,"面积","A",size,"m²",span(q,6.12,end-.03,.22))
    else:
        row(c,478,"净通量",r"\Phi",n,"m³/s",a,GOLD)
        row(c,588,"体积","V",size,"m³",span(q,4.12,end-.03,.22))
    b = span(q,6.53 if curl else 5.5,end-.03,.23)
    col = VIOLET if curl else MINT
    separator(c,664,b,col)
    row(c,751,"比值",r"\Gamma/A" if curl else r"\Phi/V",ratio,"s⁻¹",b,col,True)


def limit(c, q, curl):
    a = span(q,0,.995,.14)
    if not a:
        return
    title(c,"旋度的法向分量" if curl else "散度的定义",a)
    col = VIOLET if curl else MINT
    formula = (r"(\nabla\times\mathbf{F})_z(P)=\lim_{A\to0}\frac{\Gamma}{A}"
               if curl else r"(\nabla\cdot\mathbf{F})(P)=\lim_{V\to0}\frac{\Phi}{V}")
    equation(c,formula,490,66,a,col)
    separator(c,620,a)
    label(c,"本例中，比值趋近于",MID-115,720,33,SOFT,a)
    equation(c,("2" if curl else "1")+r"\ \mathrm{s}^{-1}",720,58,a,GOLD,MID+195)
    label(c,"法线垂直屏幕向外" if curl else "盒子的中心保持不动",540,631,31,SOFT,a)


def div_demo(c,t,q,center,end,r):
    if q < 1.15:
        # 开头只画“水往外冒”的直觉示意，随后切到可计算的盒子例子。
        a = 1-fade(q,.89,1.08)
        halo(c,center,190,MINT,.27*a)
        for i in range(16):
            theta = i*pi/8
            for j in range(3):
                d = 33+((t*113+114*j+15*(i%3)) % 342)
                strength = a*fade(d,33,92)*fade(375-d,0,72)
                arrow(c,orbit(center,d,theta),orbit(center,d+37,theta),
                      MINT if i%2 else BLUE,strength,4,16)
        dot(c,center,10,WHITE,a)
        dot(c,center,31+9*art.sin(t*4),MINT,.73*a,3)
    if q < 1:
        return
    a = fade(q,1,1.2)
    # h 在 6、7 两句之间连续缩小，盒子其余时间保持不动。
    p = art.projection(*center,229,3.3+.7*fade(q,6,8))
    art.winds(c,t,p,r,end,a*(1-.68*fade(q,7.76,8)))
    if q < 8:
        art.box(c,p,[(-r,r)]*3,a*fade(r,.015,.10))
        for side,word,col,enter in ((-1,"流入",BLUE,1.24),(1,"流出",GOLD,1.61)):
            k = span(q,enter,6.45,.15)
            x,y = p(side*r,r,r)
            tip = (x+side*80,max(y-44,202))
            line(c,(x,y),tip,col,k)
            dot(c,(x,y),5,col,k)
            label(c,word,tip[0]+side*48,tip[1]-6,32,col,k,"bold")
        for axis in range(3):
            b = span(q,4.14,5.89,.3)
            if b:
                art.plane(c,p,[(-1,1)]*3,axis,0,MINT,.12*b,.85*b,3)
        label(c,"8 个单位立方体",540,895,30,MINT,span(q,4.36,5.89,.22),"bold")
    art.mark_point(c,center,span(q,6,8.91,.18),MINT)
    for y,word,val,col,on in [(383,"流出",10,GOLD,2.02),(546,"流入",6,BLUE,2.54)]:
        b = span(q,on,3.18,.2)
        if b:
            label(c,word,LEFT+82,y,43,col,b,"bold")
            number(c,val,RIGHT-187,y,62,col,b,0)
            label(c,"m³/s",RIGHT-130,y,37,WHITE,b,"cn",0)
    equation(c,r"10-6=4",323,71,span(q,3.17,4,.13),GOLD)
    title(c,"每立方米净流出多少？",span(q,4,5,.16))
    equation(c,r"\frac{\Phi}{V}=\frac{4}{8}",298,62,span(q,5.03,6,.2))
    title(c,"净通量 ÷ 体积",span(q,6,7.98,.18),MINT)
    meters(c,q,False,r)
    limit(c,q-8,False)


def curl_demo(c,t,q,center,end,r,k,theta):
    art.vortex(c,7.55 if q>=3 else 4,center,end,theta)
    a = fade(q,.55,.81)*(1-fade(q,2.85,3))
    if a:
        art.paddle(c,center,theta,a)
    art.mark_point(c,center,span(q,3.14,9.95,.18),VIOLET)
    if q < 3.05:
        row(c,441,"角速度",r"\Omega",k,"rad/s",span(q,1.25,2.98,.17),GOLD,digits=2)
        row(c,574,"中心旋度",r"(\nabla\times\mathbf{F})_z",2*k,"s⁻¹",
            span(q,1.66,2.98,.17),VIOLET,digits=2)
        equation(c,r"(\nabla\times\mathbf{F})_z(P)=2\,\Omega",753,59,span(q,2.54,3,.14))
        a = span(q,2.14,3,.16)
        dot(c,(1260,283),22,VIOLET,a,3)
        dot(c,(1260,283),6,VIOLET,a)
        label(c,"正方向指向屏幕外",MID+47,283,35,VIOLET,a,"bold")
        return
    if 3 <= q < 9:
        radius = 301*r
        a = fade(q,3.03,3.28)*fade(r,.01,.10)
        dot(c,center,radius,VIOLET,.10*a)
        dot(c,center,radius,GOLD,.11*a,15)
        dot(c,center,radius,GOLD,a,3.2)
        for j in range(4):
            arc_arrow(c,center,radius,.53*t+j*pi/2,.36,GOLD,a,5,min(23,radius*.28))
        # 光点先走一圈，再单独放大一段切向运动。
        if q < 4:
            angle = 2*pi*fade(q,3.36,3.93)
            point = orbit(center,radius,angle)
            halo(c,point,37,GOLD,a)
            dot(c,point,9,WHITE,a)
        b = span(q,4,5.53,.14)
        if b:
            for i in range(16):
                strength = b*(1 if not i else fade(q,5+i*.018,5.16+i*.018))
                if strength:
                    phi = i*pi/8
                    arc_arrow(c,center,301,phi+.352,.31,MINT,strength,9,18)
            tip = orbit(center,301,.35)
            label(c,"一小段",tip[0]+80,tip[1]-29,32,MINT,b,"bold")
    title(c,"沿回路的速度分量",span(q,4.21,5.2,.21))
    equation(c,r"F_{\parallel}\,\Delta\ell",480,78,span(q,4.57,5.25,.18),MINT)
    label(c,"切向速度 × 小段长度",MID,673,35,SOFT,span(q,4.63,5.22,.16))
    equation(c,r"\Gamma=\oint\,\mathbf{F}\cdot d\mathbf{\ell}",296,61,span(q,5.35,6,.16),GOLD)
    title(c,"环量 ÷ 面积",span(q,6.02,8.97,.2),VIOLET)
    meters(c,q,True,r)
    limit(c,q-9,True)


def combine(c,t,q,curl,angle,summary_start):
    # q=0 拼合，1 检查公共部分，2 抵消，3 解释等式，4 点出定理名称。
    center = (540,526)
    u = float(np.interp(q,[0,.38,.50,.94,2.12,2.32,2.46,2.55,2.72,3],
                        [17.16,18.55,19.25,20.68,20.72,21.4,22.99,23.88,25.72,26]))
    if curl:
        art.vortex(c,20,center,1082,angle)
        art.loops(c,u+.4*max(0,t-summary_start),center)
        for sign,delay,col in ((-1,1.18,MINT),(1,1.56,art.CORAL)):
            a = span(q,delay,delay+.39,.07)
            p = (540+sign*9,526+sign*240*(2*fade(q,delay,delay+.39)-1))
            halo(c,p,35,col,a)
            dot(c,p,9,WHITE,a)
    else:
        p = art.projection(*center,229,20)
        art.winds(c,t,p,1,1082,.13+.30*fade(q,2.63,2.93))
        art.pair_boxes(c,p,u,fade(u,17.15,18.55))
        # 用一条连续的流线穿过公共面，显示同一份流量在两个盒子中的符号。
        a = span(q,1,2,.13)
        if a:
            arrow(c,p(-.88,0,0),p(.88,0,0),GOLD,a,6,26)
            point = p(mix(-.8,.8,fade(q,1.11,1.88)),0,0)
            halo(c,point,38,GOLD,a)
            dot(c,point,10,WHITE,a)
    a = span(q,.98,2.18,.15)
    if a:
        title(c,"同一条公共边" if curl else "同一个公共面",a)
        for i,word in enumerate(("A  向上","B  向下") if curl else ("A  流出","B  流入")):
            y = 452+148*i
            b = span(q,1.19+.38*i,2.18,.14)
            col = (MINT,art.CORAL)[i] if curl else (BLUE,MINT)[i]
            label(c,word,MID,y,44,col,b,"bold")
            if curl:
                arrow(c,(MID-149,y+30-60*i),(MID-149,y-30+60*i),col,b,5,19)
            else:
                label(c,("＋","−")[i],MID-156,y,48,col,b,"bold")
    a = span(q,2.18,3,.13)
    if a:
        title(c,"公共边上的两项抵消" if curl else "公共面上的通量抵消",a)
        equation(c,r"\Gamma_A+\Gamma_B=0" if curl else r"\Phi_A+\Phi_B=0",499,70,a)
        label(c,"只剩外圈的环量" if curl else "只剩外表面的净通量",MID,701,43,GOLD,
              span(q,2.6,3,.12),"bold")
    if q >= 3:
        col = VIOLET if curl else MINT
        title(c,"斯托克斯定理" if curl else "高斯散度定理",fade(q,4,4.26))
        lhs = (r"\iint_S(\nabla\times\mathbf{F})\cdot\hat{\mathbf{n}}\,dS" if curl
               else r"\iiint_V\nabla\cdot\mathbf{F}\,dV")
        rhs = (r"\oint_{\partial S}\mathbf{F}\cdot d\mathbf{\ell}" if curl
               else r"\oiint_{\partial V}\mathbf{F}\cdot\hat{\mathbf{n}}\,dS")
        equation(c,lhs,452,66,fade(q,3.02,3.24),col)
        equation(c,"=",571,60,fade(q,3.46,3.61))
        equation(c,rhs,696,66,fade(q,3.57,3.79),GOLD)


def draw(c,t,cues,duration):
    chapter = cues[len(DIV)][0]-.45
    curl = t >= chapter
    segment = cues[len(DIV):] if curl else cues[:len(DIV)]
    i = max((i for i,(a,_,_) in enumerate(segment) if t>=a),default=0)
    start, stop, text = segment[i]
    f = min(.99999,max(0,(t-start)/(stop-start)))
    # 需要读数或读公式时，等语音结束后再淡出，最后 0.30 秒留给转场。
    if f>.84 and i in ((2,5,8,9,12) if curl else (3,4,5,7,8,11)):
        f = .84+.16*fade(t,segment[i+1][0]-.30,segment[i+1][0])
    q = i+f
    split = 10 if curl else 9
    move = fade(q,.82,1.24) if curl else fade(q,1.59,2.00)
    center = (mix(960,540,move),526)
    end = mix(1920,1082,move)
    art.background(c,curl)
    art.grid(c,center,end,curl)
    k,angle = angular_motion(t,round((segment[1][0]+1.06)*FPS)/FPS,
                             round((segment[2][0]+.85)*FPS)/FPS)
    if q >= split:
        combine(c,t,q-split,curl,angle,segment[split+3][0])
    else:
        shrink = 7 if curl else 6
        r = (1-.98*fade(q,shrink+.46,shrink+1.88))*(1-fade(q,shrink+1.98,shrink+2))
        if curl:
            curl_demo(c,t,q,center,end,r,k,angle)
        else:
            div_demo(c,t,q,center,end,r)
    progress = (t-chapter)/(duration-chapter) if curl else t/chapter
    art.heading(c,progress*30,curl)
    subtitle(c,text,t-start,stop-t)
    art.ink(c,"071220",max(1-fade(abs(t-chapter),0,.38),fade(t,duration-.52,duration)))
    c.paint()


class LessonCamera(Camera):
    def display_vectorized(self,mob,ctx):
        if not isinstance(mob,art.FieldLayer):
            return super().display_vectorized(mob,ctx)
        ctx.save()
        ctx.identity_matrix()
        ctx.scale(self.pixel_width/1920,self.pixel_height/1080)
        draw(ctx,mob.time,self.cues,self.duration)
        ctx.restore()
        return self


class Lesson(Scene):
    def __init__(self,cues,duration):
        super().__init__(camera_class=LessonCamera)
        self.camera.cues = cues
        self.camera.duration = duration

    def construct(self):
        layer = art.FieldLayer()
        self.add(layer)
        seconds = self.camera.duration
        self.play(UpdateFromAlphaFunc(layer,lambda m,a:setattr(m,"time",float(seconds*a))),
                  rate_func=linear,run_time=seconds)


def render(cache):
    asyncio.run(synthesize(cache))
    cues,frames = soundtrack(cache)
    with tempconfig({"media_dir":str(cache),"pixel_width":1920,"pixel_height":1080,
                     "frame_rate":FPS,"disable_caching":True,"renderer":"cairo",
                     "output_file":STEM,"progress_bar":"none"}):
        scene = Lesson(cues,frames/FPS)
        scene.render()
        movie = scene.renderer.file_writer.movie_file_path
    subprocess.run([imageio_ffmpeg.get_ffmpeg_exe(),"-hide_banner","-loglevel","error",
                    "-y","-i",str(movie),"-i",str(cache/"voice.wav"),
                    "-c:v","copy","-c:a","aac","-b:a","128k","-ar","48000",
                    "-movflags","+faststart",str(ROOT/(STEM+".mp4"))],check=True)
    (ROOT/(STEM+".srt")).write_bytes((cache/(STEM+".srt")).read_bytes())


if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as folder:
        render(Path(folder))
