#!/usr/bin/env python3
"""Render actual 20s 9:16 MP4 Reels from the owner's 60 original photoreal JPGs.
Animated-photo editorial videos, not AI-generated subject motion. No GIFs.
"""
import argparse,io,json,math,re,subprocess,urllib.request,wave
from pathlib import Path
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter

BASE='https://nostalgia-exe-media-vault-91fdg5omf-yyyh1.vercel.app'
W,H,FPS=1080,1920,24
HOOKS={
 'white-shoe-sunday':('SUNDAY MORNING.','WHITE SHOES.\nBLUE INK.','SCHOOL TOMORROW.'),
 'the-last-mango':('SUMMER HOLIDAYS.','ONE LAST\nMANGO.','WHO GOT THE SEED?'),
 'tin-roof-orchestra':('FIRST RAIN.','THE TIN ROOF\nWAS OUR MUSIC.','SOUND ON.'),
 'the-good-biscuits':('REMEMBER THIS?','THE GOOD\nBISCUITS.','NEVER JUST BISCUITS.'),
 'radio-repair-drawer':('ONE DRAWER.','A THOUSAND\nMYSTERIES.','DAD KNEW EVERY WIRE.'),
 'monsoon-uniform':('RAINY SCHOOL DAYS.','WET SOCKS.\nHEAVY BAGS.','BEST MEMORIES.'),
 'the-marble-soda':('THAT FIRST SIP.','MARBLE SODA.','YOU CAN HEAR IT.'),
}
def get(url):
 if not url.startswith(BASE + "/"):
  raise ValueError("Untrusted media origin")
 r=urllib.request.Request(url,headers={'User-Agent':'NostalgiaArchiveVideo/1.0'})
 with urllib.request.urlopen(r,timeout=40) as f:return f.read()  # nosec B310
def manifest():
 html=get(BASE+'/').decode('utf-8','replace')
 names=sorted(set(re.findall(r'/images-60/(\d\d-[a-z0-9-]+\.jpg)',html)))
 if len(names)!=60:raise RuntimeError(f'Expected 60 photos, got {len(names)}')
 return names
def original(name,folder):
 folder.mkdir(parents=True,exist_ok=True)
 p=folder/name
 if p.exists() and p.stat().st_size>30000:return p
 raw=get(BASE+'/images-60/'+name)
 if not raw.startswith(b'\xff\xd8') or len(raw)<30000:raise ValueError('Invalid source image '+name)
 with Image.open(io.BytesIO(raw)) as im:
  im.verify()
 p.write_bytes(raw);return p
def background(source,path):
 im=Image.open(source).convert('RGB')
 if min(im.size)<480:raise ValueError('Source image unexpectedly small '+str(im.size))
 zoom=max(W/im.width,H/im.height)
 bg=im.resize((math.ceil(im.width*zoom),math.ceil(im.height*zoom)),Image.Resampling.LANCZOS)
 bg=bg.crop(((bg.width-W)//2,(bg.height-H)//2,(bg.width+W)//2,(bg.height+H)//2))
 bg=bg.filter(ImageFilter.GaussianBlur(42)).convert('RGBA')
 shade=Image.new('RGBA',(W,H),(15,9,6,60));bg=Image.alpha_composite(bg,shade)
 s=min(1040/im.width,1540/im.height)
 fg=im.resize((int(im.width*s),int(im.height*s)),Image.Resampling.LANCZOS)
 border=Image.new('RGBA',(fg.width+12,fg.height+12),(0,0,0,130))
 border.alpha_composite(fg.convert('RGBA'),(6,6))
 bg.alpha_composite(border,((W-border.width)//2,(H-border.height)//2))
 bg.convert('RGB').save(path,quality=92)
def font(size,bold=True):
 preferred='/usr/share/fonts/truetype/dejavu/DejaVuSans'+('-Bold' if bold else '')+'.ttf'
 return ImageFont.truetype(preferred,size)
def overlay(text,label,path,end=False):
 im=Image.new('RGBA',(W,H),(0,0,0,0));d=ImageDraw.Draw(im)
 # HyperFrames vertical-safe area: copy inside x=120..888, y=288..1248.
 d.text((132,320),'NOSTALGIA.EXE',font=font(26),fill=(250,238,211,235))
 d.line((132,370,360,370),fill=(255,221,59,225),width=4)
 lines=text.split('\n')
 if len(lines)==1 and len(lines[0])>18:
  parts=lines[0].split();lines=[];part=''
  for word in parts:
   if len(part)+len(word)+1>17 and part:
    lines.append(part);part=word
   else:part=(part+' '+word).strip()
  if part:lines.append(part)
 yy=970 if end else 830
 size=70
 while size>38:
  face=font(size)
  if max(d.textbbox((0,0),line,font=face)[2] for line in lines)<=730:break
  size-=2
 for k,line in enumerate(lines):
  y=yy+k*(size+18)
  d.text((133,y),line,font=face,fill=(255,223,53),stroke_width=4,stroke_fill=(20,13,8))
 # No footer label or debug/provenance text in the published creative.
 im.save(path)
def soundtrack(path,secs,seed):
 rate=32000;t=np.arange(rate*secs)/rate;track=np.zeros_like(t)
 notes=[146.83,174.61,196.,220.,261.63,220.,196.,174.61]
 for j in range(secs*2):
  start=j*.5;freq=notes[(j+seed)%8]
  a=int(start*rate);b=min(len(t),a+int(.43*rate));tt=t[a:b]-start
  env=np.sin(np.pi*np.clip(tt/.43,0,1))**2
  track[a:b]+=.052*env*(np.sin(2*np.pi*freq*tt)+.17*np.sin(4*np.pi*freq*tt))
 track+=.012*np.sin(2*np.pi*55*t)*np.sin(np.pi*t/secs)
 for k,s in enumerate((0,5,10,15)):
  a=int(s*rate);b=min(len(t),a+int(.15*rate));tt=t[a:b]-s
  track[a:b]+=.04*np.random.default_rng(seed*100+k).normal(0,1,len(tt))*np.exp(-tt*28)
 track=np.tanh(track*1.3)*.7
 pcm=(np.clip(np.column_stack((track,np.roll(track,41))),-.95,.95)*32767).astype('<i2')
 with wave.open(str(path),'wb') as f:
  f.setnchannels(2);f.setsampwidth(2);f.setframerate(rate);f.writeframes(pcm.tobytes())
def render(idx,names,root,secs):
 name=names[idx-1];slug=re.sub(r'^\d\d-','',name)[:-4]
 words=HOOKS.get(slug,('DO YOU REMEMBER?',slug.replace('-',' ').upper()[:24],'THOSE WERE THE DAYS.'))
 source=original(name,root/'originals')
 work=root/'working'/f'{idx:02d}';work.mkdir(parents=True,exist_ok=True)
 photo=work/'photo.jpg';background(source,photo)
 cards=[]
 for k,line in enumerate(words):
  card=work/f'text{k}.png';overlay(line,slug.replace('-',' ').upper(),card,k==2);cards.append(card)
 wav=work/'audio.wav';soundtrack(wav,secs,idx)
 output=root/'videos'/f'{idx:02d}_{slug}.mp4';output.parent.mkdir(parents=True,exist_ok=True)
 cmd=['ffmpeg','-hide_banner','-loglevel','error','-y','-loop','1','-framerate',str(FPS),'-i',str(photo)]
 for p in cards:cmd+=['-loop','1','-framerate',str(FPS),'-i',str(p)]
 cmd+=['-i',str(wav)]
 frames=secs*FPS
 filt=(f"[0:v]scale=1188:2112,zoompan=z='min(zoom+0.00023,1.145)':x='(iw-iw/zoom)/2+sin(on/75)*8':y='(ih-ih/zoom)/2+cos(on/90)*8':d={frames}:s=1080x1920:fps={FPS},setsar=1[bg];"
  "[1:v]format=rgba,fade=t=in:st=0.25:d=0.5:alpha=1,fade=t=out:st=5.8:d=0.5:alpha=1[c1];"
  "[2:v]format=rgba,fade=t=in:st=6.2:d=0.5:alpha=1,fade=t=out:st=12.5:d=0.5:alpha=1[c2];"
  "[3:v]format=rgba,fade=t=in:st=13:d=0.5:alpha=1[c3];"
  "[bg][c1]overlay=shortest=1[t1];[t1][c2]overlay=shortest=1[t2];"
  "[t2][c3]overlay=shortest=1,scale=in_range=full:out_range=limited,format=yuv420p[v]")
 cmd+=['-filter_complex',filt,'-map','[v]','-map','4:a:0','-t',str(secs),
       '-r',str(FPS),'-c:v','libx264','-preset','veryfast','-crf','21',
       '-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709',
       '-color_primaries','bt709','-color_trc','bt709',
       '-af','loudnorm=I=-14:TP=-3.0:LRA=11,aresample=48000',
       '-c:a','aac','-b:a','160k','-ac','2','-ar','48000','-movflags','+faststart',str(output)]
 subprocess.run(cmd,check=True,timeout=900)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration:stream=codec_name,width,height','-of','json',str(output)]))
 v=next(x for x in probe['streams'] if x.get('codec_name')=='h264')
 assert (v['width'],v['height'])==(W,H),probe
 assert any(x.get('codec_name')=='aac' for x in probe['streams']),probe
 assert abs(float(probe['format']['duration'])-secs)<.2,probe
 return {'index':idx,'title':slug,'filename':output.name,'seconds':float(probe['format']['duration']),'size':output.stat().st_size,'source':BASE+'/images-60/'+name,'format':'1080x1920 H264 AAC MP4','type':'animated archival photograph (not AI object motion)'}
def main():
 ap=argparse.ArgumentParser();ap.add_argument('--indices',default='1,3,4,40');ap.add_argument('--seconds',type=int,default=20);ap.add_argument('--output',default='artifacts/nostalgia-archive-reels')
 a=ap.parse_args();assert 15<=a.seconds<=30
 root=Path(a.output);root.mkdir(parents=True,exist_ok=True)
 names=manifest();indices=range(1,61) if a.indices=='all' else [int(x) for x in a.indices.split(',')]
 data=[]
 for idx in indices:
  assert 1<=idx<=60
  print('Rendering',idx,names[idx-1],flush=True)
  data.append(render(idx,names,root,a.seconds))
 (root/'manifest.json').write_text(json.dumps(data,indent=2))
 print(json.dumps({'renders':len(data),'files':[x['filename'] for x in data]},indent=2))
if __name__=='__main__':main()
