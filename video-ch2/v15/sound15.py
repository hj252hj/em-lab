"""v14 原声按字幕切分，补录使用相同的晓晓、采样率和响度。"""
import asyncio, hashlib, json, re, tempfile, time
from pathlib import Path
import numpy as np
import av, edge_tts
from cuts import old,SOURCE,output

D=Path(tempfile.gettempdir())/'em15'
D.mkdir(exist_ok=True)
A=D/'voice'
A.mkdir(exist_ok=True)
SR=24000
FPS=30
SP=SR//FPS
def voicepath(sentence):
    return A/(hashlib.sha256(sentence.encode()).hexdigest()[:24]+'.mp3')
def spoken(text):
    return text.replace('分量','芬亮').replace('净电荷除以','净电荷，除以')
def parts(sentence):
    # 用同一位晓晓的英语字母发音，单独取最后一个 R，不让中文数字混入。
    return [q for q in re.split(r'(R|r)',spoken(sentence)) if q.strip('，。 ')]
LETTER='R. radius. R.'
def sentences(text):
    for q in parts(text):
        yield LETTER if q in ('r','R') else q

async def record(words):
    pool=asyncio.Semaphore(3)
    async def say(t):
        path=voicepath(t)
        if path.exists() and path.stat().st_size>900:return
        async with pool:
            for k in range(6):
                try:
                    await edge_tts.Communicate(t,'zh-CN-XiaoxiaoNeural',rate='-6%' if t==LETTER else '-7%').save(str(path))
                    with av.open(str(path)) as v: assert sum(f.samples for f in v.decode(audio=0))>1200
                    return
                except Exception as exc:
                    if k==5:raise RuntimeError('语音生成失败 '+t+' '+type(exc).__name__) from None
                    await asyncio.sleep(2+k*2)
    await asyncio.gather(*(say(q) for q in dict.fromkeys(words)))
def original():
    p=D/'v14-24k.npy'
    if not p.exists():
        from scipy.signal import resample_poly
        with av.open(str(SOURCE)) as v:
            x=np.concatenate([f.to_ndarray()[0] for f in v.decode(audio=0)])
            x=resample_poly(x,SR,v.streams.audio[0].rate)
        np.save(p,x)
    return np.load(p,mmap_mode="r")
def sample(text):
    with av.open(str(voicepath(text))) as v:
        assert v.streams.audio[0].rate==SR
        x=np.concatenate([f.to_ndarray().flatten() for f in v.decode(audio=0)])
    if text==LETTER:
        x=x[int(SR*1.52):]
        assert .38<len(x)/SR<2.2
    act=np.flatnonzero(abs(x)>.003)
    x=x[max(0,act[0]-720):act[-1]+960].copy()
    x[:120]*=np.linspace(0,1,120)
    x[-120:]*=np.linspace(1,0,120)
    x*=min(.096/np.sqrt(np.mean(x*x)),.74/max(abs(x)))
    return x
def say(text):
    if isinstance(text,int):
        a,b,title=old[text-1]
        return original()[round(a*SR):round((b-.09)*SR)].copy(),title
    blocks=[]
    for q in sentences(text):
        if blocks:blocks.append(np.zeros(1800,np.float32))
        blocks.append(sample(q))
    return np.concatenate(blocks),text
def stamp(t):
    s,ms=divmod(round(t*1000),1000)
    return f'{s//3600:02}:{s//60%60:02}:{s%60:02},{ms:03}'

# 一个段落可以直接切自原声画面，也可让复用镜头按新录音的时间锚点重演。
def segment(name,topic,lines,origin=(),lead=.65):
    return dict(name=name,topic=topic,lines=lines,from_cues=origin,lead=lead)
def clip(name,topic,a,b,origin):
    return dict(name=name,topic=topic,lines=[],from_cues=origin,source=(a,b))
def pieces(line):
    # 同一动作可包含先后两句或多句独立字幕，例如读题、留白、再公布答案。
    return line if isinstance(line[0],tuple) else (line,)
def arrange(n,segments):
    import soundfile as sf
    dest=output(n)
    dest.parent.mkdir(exist_ok=True)
    work=D/f'{n:02}'
    work.mkdir(exist_ok=True)
    texts=[row[0] for info in segments for line in info['lines'] for row in pieces(line) if isinstance(row[0],str)]
    needed=list(dict.fromkeys(w for text in texts for w in sentences(text)))
    print('需要补录',sum(not voicepath(t).is_file() for t in needed),'条',flush=True)
    asyncio.run(record(needed))
    frames=0; data=[]; pcm=[]; captions=[]; notes=[]
    for i,s in enumerate(segments):
        start=frames/FPS
        rows=[];marks=[];ends=[];notes.extend(['',f'{i+1:02}　{stamp(start)}　{s["topic"]}'])
        if 'source' in s:
            a,b=s['source']
            for l,r,t in old:
                if r<=a/FPS or l>=b/FPS:continue
                assert l>=a/FPS and r<=b/FPS,(a,b,t)
                rows.append((l-a/FPS,r-a/FPS,t))
                marks.append(l-a/FPS);ends.append(r-a/FPS-.09)
            dur=b-a
            sampledata=original()[a*SP:b*SP]
        else:
            u=round(s['lead']*SR)
            parts0=[np.zeros(u,np.float32)]
            for line in s['lines']:
                marks.append(u/SR)
                for text,wait in pieces(line):
                    x,title=say(text)
                    rows.append((u/SR,(u+len(x))/SR+.09,title))
                    gap=round(wait*SR)
                    assert gap>=SR*.16
                    parts0.extend([x,np.zeros(gap,np.float32)])
                    u+=len(x)+gap
                ends.append(rows[-1][1]-.09)
            dur=(u+SP-1)//SP
            sampledata=np.pad(np.concatenate(parts0),(0,dur*SP-u))
        assert len(sampledata)==dur*SP
        pcm.append(sampledata)
        item={k:v for k,v in s.items() if k!='lines'}
        item.update(index=i,start=start,frames=dur,dur=dur/FPS,rows=rows,m=marks,ends=ends)
        data.append(item)
        for a,b,title in rows:
            assert not re.search(r'\d\.\d',title)
            captions.append((start+a,start+b,title))
            if s['name']=='estimate' and a==marks[20]:
                notes.append(f'\n{1+i:02}B　{stamp(start+a)}　路径无关性')
            notes.append(f'{stamp(start+a)}　{title}')
        print(f'{i:02}',s['name'],stamp(start),stamp(dur/FPS),len(rows),flush=True)
        frames+=dur
    sf.write(work/'master.wav',np.concatenate(pcm),SR,subtype='PCM_24')
    (work/'story.json').write_text(json.dumps(data,ensure_ascii=False,indent=1),encoding='utf8')
    dest.with_suffix('.srt').write_text(''.join(f'{j}\n{stamp(a)} --> {stamp(b)}\n{t}\n\n' for j,(a,b,t) in enumerate(captions,1)),encoding='utf8')
    dest.with_name(dest.name+'-旁白稿.txt').write_text(dest.name+'　晓晓\n'+'\n'.join(notes)+'\n',encoding='utf-8-sig')
    print('合计',len(captions),frames,stamp(frames/FPS),flush=True)

