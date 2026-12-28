"""交付回归。仅从最终 MP4 读取画面与 AAC；按 SRT 比对字形、按原始句音频核对相位。"""
from studio15 import *
from cuts import load_srt,NAME,write_table
from scipy.signal import resample_poly,correlate
import soundfile as sf
import hashlib,re
from itertools import groupby
from pathlib import Path

def runs(ids):
    return [(grp[0],grp[-1]) for key,g1 in groupby(ids,key=lambda e:e[1]-e[0]) for grp in [[x[1] for x in g1]]]
def subtitle_pattern(title):
    a=np.zeros((74,1920,4),dtype='u1')
    img=cairo.ImageSurface.create_for_data(a,cairo.FORMAT_ARGB32,1920,74)
    c=cairo.Context(img);c.translate(0,-950)
    boxes.clear()
    m.subtitle(c,title,1);img.flush()
    return a[:,:,1]>138
def probe(f):
    exe=D/"node_modules/@ffprobe-installer/win32-x64/ffprobe.exe"
    if not exe.exists():exe=shutil.which('ffprobe')
    cmd=[str(exe),'-v','error','-of','json','-show_entries',
         'stream=index,codec_name,codec_type,width,height,avg_frame_rate,r_frame_rate,nb_frames,duration,sample_rate,channels,pix_fmt:format=size,duration',str(f)]
    return json.loads(subprocess.check_output(cmd))
def reportdir(n):return (HERE/(f'复核{n:02}-'+NAME[n].split('-')[-1] if n<=2 else f'复核{n:02}'))
def review(n,ts,tag,w=432,cols=3):
    out=reportdir(n)
    out.mkdir(exist_ok=True)
    fps=30
    h=round(w*9/16)
    img=Image.new("RGB",(w*cols,(h+20)*((len(ts)+cols-1)//cols)),(21,35,51))
    draw=ImageDraw.Draw(img)
    with av.open(str(output(n).with_suffix('.mp4'))) as mov:
        st=mov.streams.video[0];st.thread_type='AUTO';st.thread_count=4
        for j,t in enumerate(ts):
            k=round(t*fps)
            mov.seek(int(k/fps/st.time_base),stream=st)
            for fr in mov.decode(st):
                if round(fr.time*fps)>=k:break
            x=(j%cols)*w;y=(j//cols)*(h+20)
            img.paste(fr.to_image(width=w,height=h),(x,y))
            draw.text((x+7,y+h+2),clock(fr.time),fill='white',font=ImageFont.load_default(size=14))
    img.save(out/(tag+".jpg"),quality=92,subsampling=0)
def verify(n):
    work=D/f'{n:02}'
    out=reportdir(n)
    out.mkdir(exist_ok=True)
    data=movie_data(n)
    file=output(n).with_suffix('.mp4')
    stats=probe(file)
    stream=stats['streams'][0];nb=int(stream['nb_frames'])
    assert (stream['width'],stream['height'],stream['avg_frame_rate'])==(1920,1080,'30/1')
    assert nb==sum(b['frames'] for b in data)
    srt=load_srt(file.with_suffix('.srt'))
    src=[(b['start']+i,b['start']+j,s) for b in data for i,j,s in b['rows']]
    assert len(srt)==len(src) and all(t==q and max(abs(i-l),abs(j-r))<.00051 for (i,j,t),(l,r,q) in zip(src,srt))
    assert not any(re.search(r'\d\.\d',title) for _,_,title in srt)
    target=np.full(nb,-1,'i4')
    for j,(a,b,k) in enumerate(srt):target[int((a+.12)*30+.999):int((b-.12)*30)]=j
    mids=[round((a+b)/2*30) for a,b,k in srt]
    layouts=[]
    for j,b in enumerate(data):
        count,ls=json.loads((work/f'{j:02}.layout.json').read_text(encoding='utf8'))
        assert count==b['frames']
        if ls:layouts.append([j,ls])
    thumb=330;th=round(thumb*9/16)
    pos=0;sub=[];edges=[];label=-1;last=None;steady=[]
    starts=np.cumsum([0]+[t0['frames'] for t0 in data]);header_flags=[]
    j0=0;head=None
    scores=np.ones(len(srt))
    print(n,'查验视频',nb,'帧',len(srt),'句',flush=True)
    with av.open(str(file)) as mov:
        st=mov.streams.video[0];st.thread_type='AUTO';st.thread_count=5
        for k,fr in enumerate(mov.decode(st)):
            assert not fr.is_corrupt and abs(fr.time-k/30)<.0001,(k,fr.time)
            pl=fr.planes[0]
            y=np.frombuffer(pl,dtype='u1').reshape(-1,pl.line_size)[:1080,:1920]
            if max(y[:12].max(),y[-12:].max(),y[:,:12].max(),y[:,-12:].max())>125:edges.append(k)
            if k>=starts[j0+1]:j0+=1;head=None
            scene=data[j0]
            if scene['name']=='estimate' and k==starts[j0]+int(np.ceil(30*scene['m'][20])):head=None
            if 25<=k<nb-25:
                # 比较真实亮度增量。H.264 对同一笔画的边缘有轻微量化抖动。
                top=y[12:98,36:1881].astype('i2')
                if head is None:head=top.copy()
                if np.count_nonzero(abs(top-head)>50)>18:header_flags.append(k)
            vis=(y[950:1024]>136)
            if vis.sum()>125:sub.append(k)
            ix=target[k]
            if ix!=-1:
                if label!=ix:
                    ref=subtitle_pattern(srt[ix][2]);label=ix
                dice=2*(vis&ref).sum()/(ref.sum()+vis.sum())
                scores[ix]=min(dice,scores[ix])
            if pos<len(srt) and k==mids[pos]:
                slot=pos%20
                if slot==0:
                    grid=Image.new('RGB',(thumb*4,(th+17)*5),(20,32,50))
                    draw=ImageDraw.Draw(grid)
                x=slot%4*thumb;y0=slot//4*(th+17)
                grid.paste(fr.to_image(width=thumb,height=th),(x,y0))
                draw.text((x+6,y0+th+1),f'{pos+1}  {clock(k/30)}',fill='white',font=ImageFont.load_default(size=12))
                if slot==19 or pos==len(srt)-1:grid.save(out/f'逐句-{pos//20+1:02}.jpg',quality=90,subsampling=0)
                pos+=1
            if k%6==0:
                curr=y[100:930:4,75:1840:4].astype('i2')
                if last is not None and np.count_nonzero(abs(curr-last)>12)<22:steady.append(k//6)
                last=curr
            if k%6000==5999:print(n,k+1,'帧通过',flush=True)
    assert k+1==nb and pos==len(srt)
    fixed=[(clock((i-1)/5),clock(j/5),round((j+1-i)/5,2)) for i,j in runs(enumerate(steady)) if j+1-i>=25]
    holds=[(clock((i-1)/5),clock(j/5),round((j+1-i)/5,2)) for i,j in runs(enumerate(steady)) if j+1-i>=15]
    questions=[[clock(a),t,round(srt[i+1][0]-b+.09,3)] for i,(a,b,t) in enumerate(srt[:-1]) if '？' in t]
    (out/'提问与视线.json').write_text(json.dumps(dict(questions=questions,holds=holds),ensure_ascii=False,indent=1),encoding='utf8')
    actual=runs(enumerate(sub))
    print('烧录分组',len(actual),'边缘',len(edges),'字形最低',round(scores.min(),3),'长静止',len(fixed),flush=True)
    if len(actual)!=len(srt):
        print('多余段',[(clock(i/30),clock(j/30)) for i,j in actual if not any(a-.15<i/30<b+.15 for a,b,t0 in srt)][:10])
        print('缺漏',[t0 for a,b,t0 in srt if not any(a-.15<i/30<b+.15 for i,j in actual)][:15])
    with av.open(str(file)) as mov:
        au=mov.streams.audio[0]
        raw=np.concatenate([fr.to_ndarray()[0] for fr in mov.decode(au)])
        assert au.sample_rate==48000 and au.codec_context.channels==1 and np.isfinite(raw).all()
    baseX,sr=sf.read(work/'master.wav',dtype='float32')
    assert sr==SR and abs(len(raw)-2*len(baseX))<=1024
    peak=0
    for j in range(0,len(raw),480000):
        sample=resample_poly(raw[max(0,j-20):j+480020],4,1)
        peak=max(peak,float(max(abs(sample).max(),1e-9)))
    wav=resample_poly(raw,1,2)
    check=[];delta=[];cc=[];lag=[]
    for j,(a,b,title) in enumerate(srt):
        lo=round(a*sr);hi=round((b-.09)*sr)
        refx=baseX[lo:hi]
        t0=max(lo-3*sr//20,0)
        ax=wav[t0:hi+3*sr//20]
        curve=correlate(ax,refx,mode='valid',method='fft')
        shift=curve.argmax()
        block0=ax[shift:shift+len(refx)]
        value=curve[shift]/(np.linalg.norm(block0)*np.linalg.norm(refx))
        lag.append(round(1000*(t0+shift-lo)/sr,3));cc.append(round(float(value),5))
        ia,ib=min(actual,key=lambda q:abs((q[0]+q[1])/30-a-b))
        delta.extend([round(ia/30-a,4),round((ib+1)/30-b,4)])
        check.append(f'{j+1}\t{clock(a)}\t{clock(b)}\t{clock(ia/30)}\t{clock((ib+1)/30)}\t{scores[j]:.4f}\t{lag[-1]}\t{cc[-1]}\t{title}')
    (out/'逐句回归.tsv').write_text('句号\tSRT开始\tSRT结束\t首个可读帧\t可读段结束\t字形最低Dice\t声轨时差毫秒\t声轨相关系数\t字幕\n'+'\n'.join(check)+'\n',encoding='utf-8-sig')
    metrics=dict(frames=nb,clips=len(data),cues=len(srt),burned_groups=len(actual),bad_frames=0,edge_frames=len(edges),
        edge_times=[clock(q/30) for q in edges[:10]],header_intrusions=len(header_flags),header_times=[(clock(l/30),clock(r/30)) for l,r in runs(enumerate(header_flags))][:10],max_caption_error=max(map(abs,delta)),min_dice=round(float(scores.min()),5),
        peak_db=round(20*np.log10(float(abs(raw).max())),3),true_peak_db=round(20*np.log10(peak),3),clipped=int(np.count_nonzero(abs(raw)>=1)),
        max_shift_ms=max(map(abs,lag)),min_correlation=min(cc),layout=layouts,low_motion=fixed,ffprobe=stats,
        sha256=hashlib.sha256(file.read_bytes()).hexdigest())
    (out/'时间轴.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding="utf8")
    (out/'回归结果.json').write_text(json.dumps(metrics,ensure_ascii=False,indent=2),encoding='utf8')
    print({k:v for k,v in metrics.items() if k not in ['ffprobe','sha256','low_motion']},flush=True)
    print('低动态段',fixed[:25],flush=True)
    return metrics

if __name__=='__main__':verify(int(sys.argv[1]))

