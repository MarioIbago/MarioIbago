"""Overlay transparent PNGs according to storyboard timing."""
import json, sys
from pathlib import Path
from editor import ff, media, probe, run

src,plan,out=sys.argv[1:]
video=media(src)
info=probe(video)
duration=float(info['format']['duration'])
width=next(s['width'] for s in info['streams'] if s['codec_type']=='video')
cmd=[*ff,'-i',video]
layers=json.loads(Path(plan).read_text(encoding='utf8'))
if not layers:
    raise ValueError('Faltan capas')
graph=[]
base='0:v'
for i,item in enumerate(layers,1):
    p=media(item['png'])
    a,b=float(item['start']),float(item['end'])
    size=float(item['width'])
    x,y=map(float,item['from'])
    u,v=map(float,item['to'])
    if not (p.suffix.lower()=='.png' and 0<=a<b<=duration+.01 and
            0<size<=1 and all(0<=z<=1 for z in (x,y,u,v))):
        raise ValueError(item)
    print(item.get('panel',i),a,b)
    cmd+=['-i',p]
    ease=f'(0.5-0.5*cos(PI*clip((t-{a})/{b-a},0,1)))'
    graph.append(f'[{i}:v]format=rgba,scale={max(2,round(width*size))}:-1[icon{i}]')
    graph.append(f"[{base}][icon{i}]overlay=x='(W-w)*({x}+({u-x})*{ease})':"
                 f"y='(H-h)*({y}+({v-y})*{ease})':enable='gte(t,{a})*lt(t,{b})'[v{i}]")
    base=f'v{i}'
run(*cmd,'-filter_complex',';'.join(graph),'-map',f'[{base}]','-map','0:a?',
    '-c:a','copy','-c:v','libx264','-crf',17,'-pix_fmt','yuv420p','-movflags','+faststart',out)
run(*ff,'-xerror','-i',out,'-f','null','-')
if abs(float(probe(out)['format']['duration'])-duration)>.12:
    raise ValueError('Revisar duración')
