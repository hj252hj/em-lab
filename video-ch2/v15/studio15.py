"""沿用 v14 的 Manim/Cairo 帧、ModernGL 相机、数学字形和配色。按原声帧或分镜渲染。"""
from cuts import HERE, V, ROOT, SOURCE, output, clock
from sound15 import D, SR, SP, FPS
import json,sys,subprocess,shutil,os,importlib,warnings
from functools import lru_cache
from math import pi,sqrt,cos,sin,atan2
import av,cairo,numpy as np,imageio_ffmpeg
from PIL import Image,ImageDraw,ImageFont

sys.path.insert(0,str(V))
FF=imageio_ffmpeg.get_ffmpeg_exe()
warnings.filterwarnings("ignore",message="Couldn't find ffmpeg or avconv.*",category=RuntimeWarning)
import ch2_derivation_v14 as m
from ch2_derivation_v14 import (v,g,base,pt,norm,X,Y,Z,O,ONES,TAU,STAR,SKY,LILAC,JADE,EDGE,
    E,Q,GRAD,MILK,NOTE,STEEL,NIGHT,PHI,R,WORK,fade,span,mix,ink,face,dot,guide,line,path,
    arrow,shine,trace,halo,board,spotlight,block,capsule)
from pathlib import Path

m.CACHE.mkdir(exist_ok=True,parents=True)
font=m.CACHE/m.FONT
if not font.exists():
    source=Path("C:/Windows/Fonts/Noto Sans SC Medium (TrueType).otf")
    if source.is_file():shutil.copyfile(source,font)
    else:v.urllib.request.urlretrieve('https://raw.githubusercontent.com/adobe-fonts/source-han-sans/release/OTF/SimplifiedChinese/'+m.FONT,font)
v.CODES.update({'v':E,'G':GRAD,'f':E,'V':SKY,'A':EDGE,'Γ':PHI,'ω':STAR,'ρ':LILAC})
original_eq=m.eq
original_txt=m.txt
boxes=[]
warnings_now={}
now=0
in_header=False
def warn(key):
    rec=warnings_now.setdefault(key,[now,now,0])
    rec[1]=now;rec[2]+=1
def bounds(c,t,rect):
    x0,y0=c.user_to_device(*rect[:2])
    x1,y1=c.user_to_device(*rect[2:])
    if x0<16 or x1>1904 or y0<16 or y1>938 or (not in_header and y0<98):warn('边界 '+t)
    for j,(a,b,e,f) in boxes:
        if min(e,x1)-max(a,x0)>4 and min(f,y1)-max(b,y0)>4:warn(j+' | '+t)
    boxes.append((t,(x0,y0,x1,y1)))
@lru_cache(None)
def mathbox(src,size):
    items=v.typeset(src,size)[1]
    return (min(x+z[0] for _,_,x,y,q,z in items),min(y+z[1] for _,_,x,y,q,z in items),
            max(x+z[2] for _,_,x,y,q,z in items),max(y+z[3] for _,_,x,y,q,z in items))
def eq(c,src,p,size=54,a=1,u=1,links=None,color=None,mark=0):
    if a>.34 and u>.69:
        x,y,r,d=mathbox(src,size)
        bounds(c,src,(x+p[0],y+p[1],r+p[0],d+p[1]))
    original_eq(c,src,p,size,a,u,links,color,mark)
def txt(c,s,p,size=28,col=MILK,a=1,align=.5):
    if a>.34:
        w=base.art.glyph(s,size,"cn").get_width()-4
        x=p[0]-w*align
        bounds(c,s,(x,p[1]-.5*size,x+w,p[1]+.5*size))
    original_txt(c,s,p,size,col,a,align)
m.eq=eq;m.txt=txt
class Shot:
    def __init__(self,info,t):
        self.__dict__.update(info)
        self.t=t
        self.out=fade(t,self.dur-.51,self.dur-.04)
    def f(self,i,d=1.1,offset=0):
        return fade(self.t,self.m[i]+offset,self.m[i]+offset+d)
    def after(self,i,d=1.1,offset=0):
        return fade(self.t,self.ends[i]+offset,self.ends[i]+offset+d)
    def on(self,i,j,soft=.42):
        return span(self.t,self.m[i],self.m[j] if j<len(self.m) else self.dur,soft)
    def offset(self,i,j):
        first=next(k for k,row in enumerate(self.rows) if row[0]==self.m[i])
        return self.rows[first+j][0]-self.m[i]
    def pulse(self,i):
        return self.on(i,i+1)
    def sweep(self,i,extra=.0):
        return (self.t-self.m[i])/(self.ends[i]-self.m[i]+extra)

NAMES=['','数学基础','静电场','电介质','恒定电场','恒定磁场','边值问题','平面波','时变电磁场']
def header(c,n,b,count):
    txt(c,f'{n:02}',(91,67),30,EDGE,1,0)
    line(c,(153,54),(153,80),SKY,.58,1.8)
    txt(c,NAMES[n],(181,67),29,MILK,1,0)
    for i in range(count):
        x=960+min(44,562/count)*(i-count/2)
        line(c,(x,68),(x+min(31,410/count),68),E if i==b.index else SKY,1 if i==b.index else .6 if i<b.index else .19,3 if i==b.index else 2)
    topic='路径无关性' if b.name=='estimate' and b.t>=b.m[20] else b.topic
    txt(c,topic,(1820,67),29,STAR,1,1)
@lru_cache(1)
def bg():
    s=m.studio();s.cam()
    img=cairo.ImageSurface(cairo.FORMAT_ARGB32,1920,1080)
    s.paint(cairo.Context(img))
    return img
def clear(c):
    c.set_source_surface(bg(),0,0); c.paint()
def overlay(c,box,col=NIGHT,a=1):
    c.rectangle(*box);ink(c,col,a);c.fill()
def movie_data(n):
    return json.loads((D/f'{n:02}/story.json').read_text(encoding='utf8'))
class Source:
    def __init__(self):
        self.v=av.open(str(SOURCE));self.st=self.v.streams.video[0]
        self.st.thread_type="AUTO";self.st.thread_count=4;self.cur=-900
    def frame(self,k):
        if k==self.cur:return self.pic.copy()
        if not self.cur<k<=self.cur+90:
            self.v.seek(int(k/30/self.st.time_base),stream=self.st,backward=True)
            self.it=self.v.decode(self.st)
        for f in self.it:
            self.cur=round(f.time*30)
            if self.cur>=k:break
        assert self.cur==k,(self.cur,k)
        self.pic=f.to_ndarray(format="rgba")
        return self.pic.copy()
source=lru_cache(1)(Source)

def frame(n,data,j,k):
    global now,in_header
    info=data[j];b=Shot(info,k/FPS);now=round(b.start+b.t,3);boxes.clear()
    old='source' in info
    if old:
        start=info['source'][0]
        a=source().frame(start+k)
    else:
        a=np.empty((1080,1920,4),dtype='u1')
    img=cairo.ImageSurface.create_for_data(a,cairo.FORMAT_ARGB32,1920,1080)
    c=cairo.Context(img)
    c.set_line_cap(cairo.LINE_CAP_ROUND);c.set_line_join(cairo.LINE_JOIN_ROUND)
    if old:
        c.save();c.rectangle(0,0,1920,97);c.clip();clear(c);c.restore()
    else:
        clear(c)
        module=importlib.import_module(f"scene{n:02}")
        getattr(module,b.name)(m.studio(),c,b)
        for start,end,title in b.rows:
            if start<=b.t<=end:
                assert base.art.glyph(title,38,'cn').get_width()<1744,title
                m.subtitle(c,title,span(b.t,start,end,.075))
    in_header=True
    header(c,n,b,len(data))
    in_header=False
    if j==0:overlay(c,(0,0,1920,1080),NIGHT,1-fade(b.t,0,.56))
    if j==len(data)-1:overlay(c,(0,0,1920,1080),NIGHT,b.out)
    img.flush()
    return a

def export(n,data,j):
    b=data[j];warnings_now.clear()
    out=D/f'{n:02}'/f'{j:02}.mp4'
    print('开始',j,b['topic'],b['frames'],flush=True)
    temp=out.with_suffix('.part.mp4')
    cmd=[FF,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgba','-s','1920x1080','-r','30','-i','-',
         '-an','-c:v','libx264','-threads','5','-crf','16','-preset','veryfast','-pix_fmt','yuv420p','-g','90',
         '-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-vf','scale=out_color_matrix=bt709',str(temp)]
    proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
    try:
        for k in range(b['frames']):
            proc.stdin.write(frame(n,data,j,k))
    finally:
        proc.stdin.close();proc.wait()
    if proc.returncode:raise RuntimeError('编码器退出')
    with av.open(str(temp)) as v0:assert v0.streams.video[0].frames==b['frames']
    temp.replace(out)
    out.with_suffix('.layout.json').write_text(json.dumps([b['frames'],warnings_now],ensure_ascii=False),encoding='utf8')
    print('完成',j,len(warnings_now),list(warnings_now)[:5],flush=True)
def merge(n,data):
    cache=D/f'{n:02}'
    for j,b in enumerate(data):
        with av.open(str(cache/f'{j:02}.mp4')) as inp:assert inp.streams.video[0].frames==b['frames']
    (cache/'join.txt').write_text(''.join(f"file '{j:02}.mp4'\nduration {b['frames']/30:.9f}\n" for j,b in enumerate(data)),encoding="ascii")
    out=output(n).with_suffix(".mp4")
    tmp=out.with_suffix(".tmp.mp4")
    subprocess.run([FF,'-y','-hide_banner','-loglevel','error','-f','concat','-safe','0','-i','join.txt','-i','master.wav',
        '-map','0:v:0','-map','1:a:0','-c:v','copy','-c:a','aac','-ar','48000','-b:a','160k','-movflags','+faststart',
        '-metadata','title='+output(n).name,str(tmp)],check=True,cwd=cache)
    tmp.replace(out)
    print(out,out.stat().st_size)
def preview(n,data,indices,step=2.0):
    for j in indices:
        warnings_now.clear();b=data[j]
        marks=sorted(set([max(0,min(b['frames']-1,round(t*30))) for t in
                   list(np.arange(.65,b['dur'],step))+[t+.65 for t in b['m']]]))
        for k in marks: frame(n,data,j,k)
        print('检查',j,len(marks),json.dumps(warnings_now,ensure_ascii=False),flush=True)
def sheet(n,data,j,marks,w=440,cols=3,tag='pre'):
    h=round(w*9/16)
    pic=Image.new('RGB',(w*cols,(h+17)*((len(marks)+cols-1)//cols)),(25,36,55))
    d=ImageDraw.Draw(pic)
    for ix,t in enumerate(marks):
        k=max(0,min(data[j]['frames']-1,round(t*30)))
        a=frame(n,data,j,k)
        x=ix%cols*w;y=ix//cols*(h+17)
        pic.paste(Image.fromarray(a).resize((w,h)),(x,y))
        d.text((x+4,y+h),f'{k/30:.2f}   {clock(data[j]["start"]+k/30)}',fill='white',font=ImageFont.load_default(size=13))
    pic.save(D/(tag+'.jpg'),quality=91,subsampling=0)
if __name__=='__main__':
    # 保证分镜脚本引用同一组绘图与碰撞检测状态。
    sys.modules['studio15']=sys.modules[__name__]
    n=int(sys.argv[1]);data=movie_data(n)
    action=sys.argv[2]
    indices=[int(q) for q in sys.argv[3:]] or list(range(len(data)))
    if action=='probe':preview(n,data,indices)
    elif action=='merge':merge(n,data)
    elif action=='render':
        for j in indices:export(n,data,j)

