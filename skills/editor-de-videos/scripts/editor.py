"""Python 3.9+, FFmpeg, ffprobe. Use local media only."""
import json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

def run(*args, **kw):
    return subprocess.run(list(map(str,args)), check=True, **kw)

def probe(path):
    return json.loads(run("ffprobe","-v","error","-show_streams","-show_format",
                          "-of","json",path,stdout=subprocess.PIPE).stdout)

def media(name):
    p=Path(name).resolve(strict=True)
    if not p.is_file() or p.suffix.lower() in ('.m3u8','.m3u','.ffconcat','.sdp'):
        raise ValueError(name)
    return p

ff=["ffmpeg","-nostdin","-hide_banner","-loglevel","error","-n"]
def scan(folder, names):
    folder.mkdir(parents=True,exist_ok=False)
    for i,name in enumerate(names,1):
        p=media(name)
        info=probe(p)
        d=float(info['format']['duration'])
        step=5 if d<=120 else 10
        sub=folder/str(i)
        sub.mkdir()
        cmd=[*ff,'-loglevel','info','-i',p,'-vf',
             f"scale=320:-2,select='isnan(prev_selected_t)+gte(t-prev_selected_t,{step})+gt(scene,0.32)',showinfo",
             '-vsync','vfr','-q:v','4',sub/'%06d.jpg']
        if any(s['codec_type']=='audio' for s in info['streams']):
            cmd+=['-map','0:a:0','-af','silencedetect=n=-35dB:d=0.35','-f','null','-']
        log=run(*cmd,stderr=subprocess.PIPE).stderr.decode(errors='replace')
        info['frames']=dict(zip([a.name for a in sorted(sub.glob('*.jpg'))],
                                map(float,re.findall(r'pts_time:\s*([0-9.e+-]+)',log))))
        info['silences']=re.findall(r'silence_(start|end): ([0-9.e+-]+)',log)
        (sub/'index.json').write_text(json.dumps(info,indent=2))
        print(p,d,len(info['frames']))

def render(plan,out,tmp):
    w,h=plan.get('size',[1920,1080])
    assert all(type(x)==int and x>0 and x%2==0 for x in (w,h))
    total=0
    parts=[]
    for i,(name,start,end,gain) in enumerate(plan['cuts']):
        p=media(name)
        info=probe(p)
        if not 0<=start<end<=float(info['format']['duration'])+.02 or not 0<=gain<=4:
            raise ValueError((name,start,end,gain))
        frames=round((end-start)*30)
        if frames<2:
            raise ValueError("Corte demasiado corto")
        d=frames/30
        total+=d
        sound=gain and any(s['codec_type']=='audio' for s in info['streams'])
        cmd=[*ff,'-ss',start,'-i',p]
        if not sound:
            cmd+=['-f','lavfi','-i','anullsrc=r=48000:cl=stereo']
        fit=(f"scale={w}:{h}:force_original_aspect_ratio=increase,crop={w}:{h}" if plan.get('crop')
             else f"scale={w}:{h}:force_original_aspect_ratio=decrease,pad={w}:{h}:(ow-iw)/2:(oh-ih)/2")
        part=f'part{i}.mkv'
        run(*cmd,'-map','0:v:0','-map','0:a:0' if sound else '1:a:0','-t',d,
            '-vf',fit+',setsar=1,fps=30,tpad=stop_mode=clone:stop_duration=1',
            '-af',f'aresample=48000:async=1:first_pts=0,volume={gain},apad',
            '-ac',2,'-c:a','pcm_s16le','-c:v','libx264','-preset','veryfast',
            '-crf',16,'-pix_fmt','yuv420p',part,cwd=tmp)
        parts.append('file '+part)
    (tmp/'list.txt').write_text('\n'.join(parts))
    cmd=[*ff,'-f','concat','-i','list.txt']
    graph=['[0:a]aresample=48000:async=1:first_pts=0,apad,atrim=duration=%f[base]'%total]
    main='base'
    if plan.get('voice'):
        voice=media(plan['voice'])
        if float(probe(voice)['format']['duration'])>total+.03:
            raise ValueError('Extender montaje para incluir toda la voz')
        cmd+=['-i',voice]
        graph+=['[base][1:a]amix=inputs=2:duration=first:normalize=0[talk]']
        main='talk'
    if plan.get('music'):
        cmd+=['-stream_loop','-1','-i',media(plan['music'])]
        level=float(plan.get('music_gain',.24))
        graph+=[f'[{2 if main=="talk" else 1}:a]aresample=48000,volume={level},atrim=duration={total},afade=in:d=0.25,afade=out:st={max(0,total-1)}:d={min(total,1)}[bed]',
                f'[{main}]asplit=2[key][dry]',
                '[bed][key]sidechaincompress=threshold=0.025:ratio=8:attack=15:release=350[low]',
                '[dry][low]amix=inputs=2:duration=first:normalize=0[mixed]']
        main='mixed'
    graph+=[f'[{main}]alimiter=limit=0.89:level=false:latency=true[a]']
    cmd+=['-filter_complex',';'.join(graph),'-map','0:v:0','-map','[a]']
    if plan.get('srt'):
        shutil.copyfile(media(plan['srt']),tmp/'text.srt')
        family=plan.get('family','DejaVu Sans')
        if plan.get('font'):
            font=media(plan['font'])
            (tmp/'fonts').mkdir()
            shutil.copyfile(font,tmp/'fonts'/('custom'+font.suffix))
            if shutil.which('fc-scan'):
                family=run('fc-scan','--format','%{family[0]}\n',font,stdout=subprocess.PIPE,text=True).stdout.splitlines()[0]
            elif 'family' not in plan:
                raise ValueError('Indicar family interna de la fuente')
        if not re.fullmatch(r"[\w .-]+",family):
            raise ValueError(family)
        style=f"FontName={family},FontSize={int(plan.get('points',15))},Outline=1,Shadow=0,MarginV=38"
        cmd+=['-vf',f"subtitles=text.srt:fontsdir=fonts:force_style='{style}'",
              '-c:v','libx264','-crf',17,'-pix_fmt','yuv420p']
    else:
        cmd+=['-c:v','copy']
    run(*cmd,'-t',total,'-ac',2,'-ar',48000,'-c:a','aac','-b:a','192k',
        '-movflags','+faststart',out,cwd=tmp)
    result=probe(out)
    if abs(float(result['format']['duration'])-total)>.12 or not {'audio','video'}<=set(s['codec_type'] for s in result['streams']):
        raise ValueError('Revisar duración o pistas')
    run(*ff,'-xerror','-i',out,'-f','null','-')
    print(out,total)

if __name__=='__main__':
    mode,path,*args=sys.argv[1:]
    if mode=='scan' and args:
        scan(Path(path),args)
    elif mode=='render' and len(args)==1:
        with tempfile.TemporaryDirectory() as folder:
            render(json.loads(Path(path).read_text(encoding='utf8')),Path(args[0]).resolve(),Path(folder))
    else:
        sys.exit('scan DIR CLIP... | render PLAN.json FINAL.mp4')
