# usage: compose.py WORKDIR OUT.mp4   (frames at 12 fps, l*.wav, script.json, timeline.json, titles.json)
import json,math,subprocess,wave,sys,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageEnhance
D,OUT=sys.argv[1],sys.argv[2]; F='/home/user/howtohero-studio/.claude/skills/how-to-hero-video/pipeline/lib/anton.woff2'
J=lambda n:json.load(open(f'{D}/{n}.json'))
TL=J('timeline'); SP=TL['lines']; END=TL['end']; RE=TL['render_end']; TXT=J('script'); TITLE=J('titles'); K=len(TXT)
Y='#FFC531'; INK='#05070D'
def text(d,y,s,size,fill):
    f=ImageFont.truetype(F,size)
    while d.textlength(s,font=f)>980: size-=2; f=ImageFont.truetype(F,size)
    d.text(((1080-d.textlength(s,font=f))/2,y),s,font=f,fill=fill,stroke_width=7,stroke_fill=INK)
CAPS=[]
for (a,b),line in zip(SP,TXT):
    g=[];cur=[]
    for x in line.split():
        cur.append(x)
        if len(cur)>=4 or x[-1] in '.,': g.append(' '.join(cur)); cur=[]
    if cur: g.append(' '.join(cur))
    n=sum(map(len,g)); t=a
    for x in g: e=t+(b-a)*len(x)/n; CAPS.append((t,e,x)); t=e
def frame(t):
    im=Image.open(f'{D}/frames/{min(int(t*12),int(RE*12)):04d}.jpg').convert('RGB').resize((1080,1920),Image.LANCZOS)
    if t>=RE:
        k=min(1,(t-RE)/0.3); im=ImageEnhance.Brightness(im).enhance(1-0.75*k); d=ImageDraw.Draw(im)
        m=Image.open('/tmp/l3d/v30/mascot.png'); im.paste(m,(320,520+int(8*math.sin(t*6))),m)
        text(d,1220,'FOLLOW FOR MORE',110,Y); text(d,1370,'HOW TO HERO',90,'#FFFFFF'); return im
    d=ImageDraw.Draw(im); n=max([j for j in range(K) if t>=SP[j][0]-0.25] or [0]); T=TITLE[n]
    if len(T)==2: text(d,200,T[0],104,'#FFFFFF'); text(d,330,T[1],104,Y)
    else: text(d,190,T[0],160,Y)
    for a,b,s in CAPS:
        if a<=t<b: text(d,1470,s.upper(),72,'#FFFFFF')
    return im
sr=44100; N=int(END*sr); buf=np.zeros(N)
def add(t0,x):
    a=int(t0*sr); b=min(N,a+len(x))
    if b>a: buf[a:b]+=x[:b-a]
hz=lambda m:440*2**((m-69)/12)
for i,tt in enumerate(range(0,int(END)+1,6)):
    for m in [[57,60,64],[53,57,60],[48,52,55],[55,59,62]][i%4]:
        x=np.arange(int(7*sr))/sr; add(tt,0.03*np.minimum(1,np.minimum(x/1.2,(7-x)/1.2))*(np.sin(2*np.pi*hz(m)*x)+0.5*np.sin(2*np.pi*hz(m)*1.003*x)))
def pluck(t,m,a,dec):
    x=np.arange(int(dec*4*sr))/sr; f=hz(m); add(t,a*np.minimum(1,x*400)*np.exp(-x/dec*3)*(np.sin(2*np.pi*f*x)+0.35*np.sin(4*np.pi*f*x)))
for j,(a,b) in enumerate(SP): pluck(a-0.15,76+(j%4)*2,0.07,0.25)
pluck(RE+0.3,88,0.06,0.9); pluck(RE+0.45,93,0.05,1.0)
x=np.arange(N)/sr; buf*=np.minimum(1,np.minimum(x/0.5,(END-x)/1.0))*0.35/max(1e-9,np.abs(buf).max())*0.7
with wave.open(f'{D}/bed.wav','wb') as w: w.setnchannels(1); w.setsampwidth(2); w.setframerate(sr); w.writeframes((buf*32767).astype(np.int16).tobytes())
cmd=['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','24','-i','-','-i',f'{D}/bed.wav']
for j in range(K): cmd+=['-i',f'{D}/l{j}.wav']
fc=''.join(f'[{j+2}:a]adelay={int(SP[j][0]*1000)}:all=1[v{j}];' for j in range(K))+'[1:a]'+''.join(f'[v{j}]' for j in range(K))+f'amix=inputs={K+1}:normalize=0,loudnorm=I=-14:TP=-1.5,aresample=48000[a]'
cmd+=['-filter_complex',fc,'-map','0:v','-map','[a]','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',OUT]
p=subprocess.Popen(cmd,stdin=subprocess.PIPE)
for k in range(int(END*24)): p.stdin.write(frame(k/24).tobytes())
p.stdin.close(); assert p.wait()==0; print('done',END)
