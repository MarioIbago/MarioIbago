"""Synthesize a quiet instrumental bed using only Python's standard library."""
import math, random, struct, sys, wave
from pathlib import Path

style,seconds,out=sys.argv[1:]
bpm,roots,pattern={
    'calma':(74,[50,45,47,43],[0,7,12,16,19,16,12,7]),
    'viaje':(104,[48,55,57,53],[12,19,16,24,19,12,16,19]),
    'urbano':(122,[45,41,48,43],[0,12,7,15,12,19,7,12])
}[style]
rate=24000
n=round(float(seconds)*rate)
step=30/bpm
rng=random.Random(91)
tau=math.tau
with Path(out).open('xb') as f, wave.open(f,'wb') as audio:
    audio.setparams((1,2,rate,0,'NONE',''))
    for j in range(math.ceil(n/(step*rate))):
        start=round(j*step*rate)
        root=roots[j//8%4]
        minor=(style in ('viaje','calma') and j//8%4==2) or (style=='urbano' and j//8%4==0)
        note=pattern[j%8]
        if note in (15,16):
            note=15 if minor else 16
        freq=440*2**((root-69)/12)
        high=tau*freq*2**(note/12)
        buf=bytearray()
        for i in range(start,min(n,round((j+1)*step*rate))):
            t=(i-start)/rate
            env=max(0,min(1,t*110,(step-t)*45,(n-i)/rate))
            y=.32*math.sin(high*t)*math.exp(-6*t)+.18*math.sin(math.pi*freq*t)
            if style!='calma':
                if j%2==0:
                    y+=.38*math.sin(tau*(52*t+1-math.exp(-60*t)))*math.exp(-15*t)
                else:
                    y+=.12*rng.uniform(-1,1)*math.exp(-65*t)
            buf.extend(struct.pack('<h',int(32000*y*env)))
        audio.writeframesraw(buf)
print('BPM',bpm)
