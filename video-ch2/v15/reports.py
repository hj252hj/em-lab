"""从交付版声画时间轴产生分镜索引和 v14 切割表。"""
from cuts import HERE,NAME,clock,output,write_table
from sound15 import D
import json

def story(n):
    return json.loads((D/f'{n:02}/story.json').read_text(encoding="utf8"))
def cut_table(through=1):
    audio={};added=[]
    for n in range(1,through+1):
        parts=story(n)
        def sub(j,lo=0,hi=None):
            clip=parts[j]
            a=clip['start']+(clip['m'][lo] if lo else 0)
            z=clip['start']+(clip['m'][hi] if hi else clip['dur'])
            return f'{clock(a)}–{clock(z)}'
        for j,clip in enumerate(parts):
            if not clip['from_cues']:added.append(f'|{NAME[n][:-4]}|{sub(j)}|{clip["topic"]}|')
            for i in clip['from_cues']:
                audio[i]=sub(j)
        if n==1:
            audio.update({163:sub(1,0,12),171:sub(1,12),177:sub(2)+'、'+sub(3,0,18),
                          191:sub(3,18),231:sub(7)+'、'+sub(8)})
        if n==2:
            added.append(f'|{NAME[2][:-4]}|{sub(1,8)}|由距离二、场强一标定 kQ=4|')
            added.append(f'|{NAME[2][:-4]}|{sub(11,20)}|换一条路还相等吗？同层投影和往返抵消|')
            audio.update({17:sub(1,0,8),136:sub(11,0,20),187:sub(13,10),196:sub(13,0,10),201:sub(14,0,12),213:sub(14,12),
                          225:sub(15,0,9),240:sub(15,9)})
    write_table(audio)
    with (HERE/'01-02-切割对照表.md').open('a',encoding='utf8') as f:
        f.write('\n## 新增的独立镜头\n\n|模块|成片范围|内容|\n|---|---|---|\n'+'\n'.join(sorted(added))+'\n')

def report(n,appendix=''):
    data=story(n)
    folder=(HERE/(f'复核{n:02}-'+NAME[n].split('-')[-1] if n<=2 else f'复核{n:02}'))
    x=json.loads((folder/'回归结果.json').read_text(encoding='utf8'))
    meta=x['ffprobe']['format']
    assert x['cues']==x['burned_groups'] and not x['bad_frames'] and not x['clipped']
    assert abs(float(meta['duration'])-round(x['frames']/30,3))<.002
    assert not x['layout'] and x['min_dice']>.80 and x['max_caption_error']<=.13 and x['min_correlation']>.98
    head=[f"# {NAME[n]}　交付核对（自评）",'',f"成片 {output(n).with_suffix('.mp4')}",'',
      f"1920 × 1080，30 fps，{clock(x['frames']/30)}，{x['frames']:,} 帧，{int(meta['size']):,} 字节。H.264 / AAC 48 kHz。",'',
      "## 以成片时间为准的分镜索引",'',
      "|章节|成片起止|时长|句数|","|---|---|---:|---:|"]
    for b in data:
        a=b['start'];e=a+b['dur']
        if b['name']=='estimate':
            cut=a+b['m'][20]
            q=sum(row[0]<b['m'][20] for row in b['rows'])
            head.append(f"|{b['topic']}|{clock(a)}–{clock(cut)}|{clock(cut-a)}|{q}|")
            head.append(f"|路径无关性|{clock(cut)}–{clock(e)}|{clock(e-cut)}|{len(b['rows'])-q}|")
        else:
            head.append(f"|{b['topic']}|{clock(a)}–{clock(e)}|{clock(b['dur'])}|{len(b['rows'])}|")
    head.extend(['','## 全片回归','',
        f"- 逐帧检查显示时间和解码标记。坏帧 {x['bad_frames']}，外缘 12 像素异常高亮 {x['edge_frames']} 帧，页眉异常变化 {x['header_intrusions']} 帧。",
        f"- {x['cues']} 句 SRT，检测到 {x['burned_groups']} 段烧录字幕。去掉淡入淡出，逐帧比对字形。最低 Dice {x['min_dice']:.3f}，可读边界和 SRT 最大偏差 {x['max_caption_error']*1000:.1f} 毫秒，包含 75 毫秒的渐显过程。",
        f"- 逐句比较解码音频和剪辑母带，最大时移 {x['max_shift_ms']} 毫秒，最低归一化相关系数 {x['min_correlation']:.5f}。采样峰值 {x['peak_db']:.2f} dBFS，四倍过采样估计真峰值 {x['true_peak_db']:.2f} dBTP，削波 {x['clipped']} 个样本。",
        f"- 新渲染镜头逐帧记录公式与标注矩形。交叠或越出安全区的未处理告警 {len(x['layout'])} 个。直接剪入片段的旧公式用实际画面复查。字幕通过数字小数筛查，物理读数另按镜头核对。",
        f"- 排除字幕和顶栏，每秒取 5 帧，将画面按 4 像素步长取样，相邻样本亮度差超过 12 的点不足 22 个时视为低动态。连续至少 5 秒共 {len(x['low_motion'])} 段。这是节奏辅助指标，不作为教学理解分数。",
        "- 同目录的回归结果.json 含 ffprobe 和 SHA-256，逐句回归.tsv 含每句时间误差，逐句图片是各句中点的实际成片画面。音频相关系数核对的是封装与拼接对齐，语义、发音及动作先后另看原片。",'',
        appendix.strip(),''])
    (folder/'交付说明.md').write_text('\n'.join(head),encoding="utf8")
if __name__=='__main__':
    import sys
    n=int(sys.argv[1])
    if n<=2:cut_table(n)
    report(n,((HERE/(f'复核{n:02}-'+NAME[n].split('-')[-1] if n<=2 else f'复核{n:02}'))/'教学复查.md').read_text(encoding="utf8"))

