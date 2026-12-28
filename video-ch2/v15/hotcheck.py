"""只读取交付文件，检查争议数字、提问时画面和 AAC 两句之间的实际静音。"""
from verify import av,cairo,eq,txt,output,reportdir,load_srt,clock,boxes
import json, math
import numpy as np

def pixels(movie,a,b):
    with av.open(str(movie)) as f:
        st=f.streams.video[0];st.thread_type='AUTO';st.thread_count=4
        f.seek(int(a/st.time_base),stream=st)
        for fr in f.decode(st):
            if fr.time<a:continue
            if fr.time>=b:break
            plane=fr.planes[0]
            yield fr.time,np.frombuffer(plane,dtype='u1').reshape(-1,plane.line_size)[:1080,:1920]

def pause(movie,fragment):
    s=load_srt(movie.with_suffix('.srt'))
    i,= [j for j,e in enumerate(s) if fragment in e[2]]
    a=s[i][1]-.09;b=s[i+1][0]
    with av.open(str(movie)) as f:
        st=f.streams.audio[0];hz=st.rate;d=hz//100
        f.seek(int((a-1)/st.time_base),stream=st)
        samples=[]
        for fr in f.decode(st):
            if fr.time>b+1:break
            if not samples:start=fr.time
            samples.append(fr.to_ndarray()[0])
    vals=np.concatenate(samples)
    rms=np.sqrt(np.mean(vals[:len(vals)//d*d].reshape(-1,d)**2,axis=1))
    active=np.nonzero(rms>10**(-48/20))[0]
    t=start+active/100
    mid=(a+b)/2
    lo=t[t<mid][-1]+.01;hi=t[t>=mid][0]
    return dict(question=s[i][2],srt=clock(s[i][0]),cut=clock(a),resume=clock(b),gap=round(b-a,3),
        rms_start=clock(lo),rms_end=clock(hi),rms_pause=round(float(hi-lo),3))

def glyph(test,roi):
    canvas=np.zeros((1080,1920,4),dtype='u1')
    im=cairo.ImageSurface.create_for_data(canvas,cairo.FORMAT_ARGB32,1920,1080)
    boxes.clear()
    test(cairo.Context(im));im.flush()
    y=canvas[roi][:,:,3].astype('f')
    y-=y.mean()
    return y/np.linalg.norm(y)

def check02():
    f=output(2).with_suffix('.mp4')
    checks={}
    for v,film in [(15,f.with_name('02-静电场-v15.mp4')),(16,f)]:
        for num,y,a,b in ([(4,483,749.4,755.4),(1,571,753.6,755.4)] if v==15 else
                          [(4,483,758.26,769.55),(1,571,762.48,769.55)]):
            roi=np.s_[y-39:y+38,1379:1435] if v==15 else np.s_[y-31:y+31,1420:1460]
            refs=[glyph(lambda c:eq(c,rf'\frac{{{num}}}{{{den}}}',(1407,y),48) if v==15 else
                        txt(c,f'{num} / {den}',(1406,y),42),roi) for den in (5,3)]
            values=[]
            for sec,data in pixels(film,a,b):
                z=data[roi].astype('f');z-=z.mean();z/=max(np.linalg.norm(z),1e-6)
                values.append([float((z*ref).sum()) for ref in refs])
            scores=np.array(values)
            checks[f'v{v} 右栏 {num}/5']={'frames':len(values),'start':clock(a),'end':clock(b),
                     'min_ncc_5':round(float(scores[:,0].min()),4),'max_ncc_3':round(float(scores[:,1].max()),4),
                     'wins_5':int((scores[:,0]>scores[:,1]).sum())}
    for a,b,tex,sz in [(758.28,761.31,r"\int_1^{5/4}\frac{4}{x^2}\,dx=4-\frac{16}{5}=\frac{4}{5}",57),
                        (762.54,765.32,r"1-\frac{4}{5}=\frac{1}{5}",60)]:
        roi=np.s_[753:906,654:1266]
        ref=glyph(lambda c:eq(c,tex,(960,829),sz),roi)
        cc=[]
        for sec,data in pixels(f,a,b):
            z=data[roi].astype('f');z-=z.mean()
            cc.append(float((z*ref).sum()/np.linalg.norm(z)))
        checks[tex]={'frames':len(cc),'min_ncc':round(min(cc),4)}
    checks['pause']=pause(f,'离负电荷越近')
    # 用揭晓帧的实际字形及色柱作检测掩模，排除问号上方转动的思考光圈。
    def region(y):return np.concatenate([y[245:346,1060:1740].ravel(),y[492:920,1050:1840].ravel()])
    revealed=next(region(y).copy() for t,y in pixels(f,1227.65,1227.72))
    mask=revealed>101
    assert mask.sum()>10000
    blank=[]
    for t,y in pixels(f,1206.142,1214.838):
        roi=region(y)
        blank.append((roi[mask].max(),(y[371:435,1290:1535]>140).sum(),(roi>100).sum()))
    checks['no_spoiler']=dict(frames=len(blank),revealed_pixels=int(mask.sum()),max_luma=int(max(i for i,j,k in blank)),
        min_question_ink=int(min(j for i,j,k in blank)),max_distractor=int(max(k for i,j,k in blank)))
    print(checks,flush=True)
    for k,data in checks.items():
        if k.startswith('v16'):assert data['frames']==data['wins_5'] and data['min_ncc_5']>.88
        if 'min_ncc' in data:assert data['min_ncc']>.92
    assert checks['no_spoiler']['max_luma']<100 and checks['no_spoiler']['min_question_ink']>100
    assert 3.35<checks['pause']['rms_pause']<3.7
    (reportdir(2)/'分母与提问复测.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
def check01():
    f=output(1).with_suffix('.mp4')
    srt=load_srt(f.with_suffix('.srt'))
    assert all('r' not in t.lower() and '电场' not in t for a,b,t in srt[:-1])
    asks=['沿着等值球面走','它在梯度方向的投影有多长','散度一定大吗']
    checks={'自由变量发音风险句':sum('r' in t.lower() for _,_,t in srt),
            '片尾三次停顿':[pause(f,q) for q in asks]}
    for row in checks['片尾三次停顿']:
        assert 3.5<=row['gap']<=4 and 3.5<=row['rms_pause']<=4.06
    # 用答案画面采样定位，检查提问与独立思考阶段是否已有结果。
    for q,answer,roi in [(asks[1],1118.2,np.s_[438:682,1180:1600]),(asks[2],1137.7,np.s_[569:704,1060:1720])]:
        j,=[j for j,(_,_,t) in enumerate(srt) if q in t]
        a,b=srt[j][0],srt[j+1][0]
        mask=next(y[roi]>117 for _,y in pixels(f,answer,answer+.07))
        vals=[int(y[roi][mask].max()) for _,y in pixels(f,a,b)]
        checks[q]=dict(frames=len(vals),answer_ink=int(mask.sum()),before=max(vals))
        assert mask.sum()>500 and max(vals)<82
    # 试着用已知投影的独立数值作为字形参照，与影片中三个时刻的两列读数比对。
    tested=[]
    for a,b,count in ((681.6,683.7,1),(690.2,693,2),(722.1,729.7,3)):
        items=[]
        for j in range(count):
            for x in (1343,1541):
                y=643+91*j
                roi=np.s_[y-37:y+38,x-47:x+48]
                val=['-1','0',r'+\frac{1}{2}'][j]
                items.append((roi,glyph(lambda c:eq(c,val,(x,y),43),roi)))
        vals=[]
        for t,y in pixels(f,a,b):
            for roi,ref in items:
                z=y[roi].astype('f');z-=z.mean()
                vals.append(float((z*ref).sum()/np.linalg.norm(z)))
        tested.append({'start':clock(a),'end':clock(b),'rows':count,'samples':len(vals),'min':round(min(vals),4)})
    checks['投影双列']=tested
    # 差矢量的三行等号不能被投影引导光圈穿过，否则会像不等于号。
    eq_checks=[]
    for j,start in enumerate((738.34,739.58,740.82)):
        cy=643+91*j
        roi=np.s_[cy-26:cy+27,1666:1764]
        ref=glyph(lambda c:eq(c,'=0',(1714,cy),45),roi)
        scores=[]
        for t,y in pixels(f,start,766.70):
            z=y[roi].astype('f');z-=z.mean()
            scores.append(float((z*ref).sum()/np.linalg.norm(z)))
        eq_checks.append(dict(start=clock(start),end=clock(766.70),samples=len(scores),min=round(min(scores),4)))
    checks['三行差值']=eq_checks
    print(checks,flush=True)
    assert min(t['min'] for t in tested)>.95
    assert min(t['min'] for t in eq_checks)>.96
    (reportdir(1)/'停顿和投影复测.json').write_text(json.dumps(checks,ensure_ascii=False,indent=2),encoding='utf8')
if __name__=='__main__':
    import sys
    (check01 if sys.argv[1:]==['1'] else check02)()

