"""按镜头分出 45 MiB 以下的外审副本。保留所有 H.264 包，AAC 在分界处预滚，SRT 同步归零。"""
import av,sys,json,hashlib
from fractions import Fraction
from cuts import clock,output,load_srt
from cuts import HERE
from sound15 import stamp
import numpy as np

def digest(movie,audio=False):
    h=hashlib.sha256()
    with av.open(str(movie)) as fs:
        st=fs.streams.audio[0] if audio else fs.streams.video[0]
        for p in fs.demux(st):
            if p.size:h.update(bytes(p))
    return h.hexdigest()

def sound(f):
    with av.open(str(f)) as src:
        return np.concatenate([frame.to_ndarray()[0] for frame in src.decode(audio=0)])

def split(n,points):
    movie=output(n).with_suffix('.mp4')
    out=HERE/(f'复核{n:02}-'+movie.stem.split('-')[-1] if n<=2 else f'复核{n:02}')
    data=json.loads((out/'时间轴.json').read_text(encoding='utf8'))
    folder=out/'外审分段';folder.mkdir(exist_ok=True)
    srt=load_srt(movie.with_suffix('.srt'))
    meta=[f'# {movie.stem} · 本地复查副本','',
        '主片仍以完整 MP4 为准。若播放器有 45 MiB 限制，按序播放本目录小片即可。每段从关键帧开始，已烧录字幕，同名 SRT 另按本段归零。分段内的时刻加上原片起点，即为主片时刻。','',
        '|副本|原片起止|内容|大小（MiB）|画面帧数|字幕数|','|---|---|---|---:|---:|---:|']
    audio=folder/(movie.stem+'-完整原声.m4a')
    with av.open(str(movie)) as src,av.open(str(audio),'w',options={'movflags':'+faststart'}) as dst:
        ch=dst.add_stream(template=src.streams.audio[0])
        for p in src.demux(audio=0):
            if p.dts is None:continue
            p.stream=ch;dst.mux(p)
    assert digest(movie,True)==digest(audio,True)
    master=sound(movie)
    assert np.array_equal(master,sound(audio))
    rows=0;h_all=hashlib.sha256()
    points=[0,*points,len(data)]
    for ix,(l,r) in enumerate(zip(points,points[1:]),1):
        a=sum(x['frames'] for x in data[:l]);b=sum(x['frames'] for x in data[:r])
        file=folder/f'{movie.stem}-审{ix:02}.mp4'
        with av.open(str(movie)) as src,av.open(str(file),'w',options={'movflags':'+faststart','movie_timescale':'48000'}) as dst:
            st=src.streams.video[0]
            streams=[dst.add_stream(template=ch) for ch in src.streams]
            if a:src.seek(int((a/30-1.0)/st.time_base),stream=st)
            for p in src.demux():
                if p.dts is None:continue
                idx=p.stream.index
                lo=round(Fraction(a,30)/p.time_base);hi=round(Fraction(b,30)/p.time_base)
                if p.dts>hi+4096:break
                if p.pts>=hi or p.pts<lo-(2048 if idx else 0):continue
                if idx:p.duration=min(p.duration,hi-p.pts)
                p.pts-=lo;p.dts-=lo;p.stream=streams[idx]
                dst.mux(p)
        size=file.stat().st_size/2**20
        assert size<45,size
        with av.open(str(file)) as fs:
            stream=fs.streams.video[0]
            assert stream.frames==b-a and stream.start_time==0,(stream.frames,b-a)
            for p in fs.demux(stream):
                if p.size:h_all.update(bytes(p))
        short=sound(file);limit=(b-a)*1600
        assert len(short)>=limit-1,(len(short),limit)
        # 分界在无声段内，排除预滚与末尾 AAC 半帧，仅核对带语音的整段。
        compare=np.abs(short[4800:limit-4800]-master[a*1600+4800:b*1600-4800])
        assert compare.max()<1e-5,compare.max()
        lines=[(u-a/30,v-a/30,t) for u,v,t in srt if a/30<=u<b/30]
        assert lines[0][0]>=0 and lines[-1][1]<(b-a)/30
        rows+=len(lines)
        file.with_suffix('.srt').write_text(''.join(f'{j}\n{stamp(u)} --> {stamp(v)}\n{t}\n\n' for j,(u,v,t) in enumerate(lines,1)),encoding='utf8')
        line=f"|[审{ix:02}]({file.name})|{clock(a/30)}–{clock(b/30)}|{data[l]['topic']} → {data[r-1]['topic']}|{size:.2f}|{b-a}|{len(lines)}|"
        print(line,flush=True);meta.append(line)
    assert rows==len(srt) and h_all.hexdigest()==digest(movie)
    meta+=['',f'分段合计 {rows} 句。顺序拼接的 H.264 码包 SHA-256 与原片一致。各段音频和主片的有声区采样对齐。','',
       f'[完整原声]({audio.name})（{audio.stat().st_size/2**20:.2f} MiB）与整片 AAC 的码包及解码采样逐一相同。可单独载入测波形，与主片同起点。']
    (folder/'分段时间.md').write_text('\n'.join(meta)+'\n',encoding='utf8')
if __name__=='__main__':split(int(sys.argv[1]),[int(i) for i in sys.argv[2:]])

