#!/usr/bin/env python3
"""Narrate existing NOSTALGIA.EXE videos, never publish or replace source files.
The voice is the recovered Piper Norman configuration. Spoken phrase timings
are measured from individually synthesized WAVs, not estimated from text.
"""
import argparse, json, re, shutil, subprocess, tempfile, wave
from pathlib import Path

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
VOICE = "en_US-norman-medium"

def run(args):
    subprocess.run(args, check=True, timeout=240)

def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
        "format=duration:stream=codec_type,codec_name,width,height",
        "-of","json",str(path)],timeout=30))

def duration(path):
    return float(probe(path)["format"]["duration"])

def wav_for(lines, temp):
    timings = []
    output = temp / "narration.wav"
    offset = .18
    with wave.open(str(output),"wb") as dest:
        params = None
        for i, line in enumerate(lines):
            part = temp / f"phrase{i}.wav"
            run(["python","-m","piper","-m",VOICE,"-f",str(part),"--",line])
            with wave.open(str(part),"rb") as src:
                if params is None:
                    params = (src.getnchannels(),src.getsampwidth(),src.getframerate())
                    dest.setnchannels(params[0]);dest.setsampwidth(params[1]);dest.setframerate(params[2])
                    dest.writeframes(b"\0" * (int(.18*params[2])*params[0]*params[1]))
                if (src.getnchannels(),src.getsampwidth(),src.getframerate()) != params:
                    raise ValueError("Voice output format changed")
                seconds = src.getnframes()/params[2]
                if seconds < .3: raise ValueError("Missing spoken phrase")
                dest.writeframes(src.readframes(src.getnframes()))
                timings.append((offset,offset+seconds,line))
                gap = .24
                dest.writeframes(b"\0" * (int(gap*params[2])*params[0]*params[1]))
                offset += seconds+gap
    return output,timings

def timestamp(t):
    ms = round(t*1000)
    return f"{ms//3600000:02d}:{ms//60000%60:02d}:{ms//1000%60:02d},{ms%1000:03d}"

def caption_text(line):
    import textwrap
    return "\n".join(textwrap.wrap(line, width=30, break_long_words=False))

def audio_mix_filter(bed, length):
    """Bound both padded streams before mixing to prevent infinite filter tails."""
    if not 0 < length < 300:
        raise ValueError("Invalid audio mix duration")
    seconds = f"{length:.3f}"
    bounded = f"apad=whole_dur={seconds},atrim=duration={seconds}"
    return (f"{bed}aresample=48000,asetpts=PTS-STARTPTS,volume=0.16,{bounded}[bed];"
            f"[1:a]aresample=48000,asetpts=PTS-STARTPTS,volume=1.25,{bounded}[voice];"
            "[bed][voice]amix=inputs=2:duration=longest:normalize=0,"
            f"alimiter=limit=0.85:level=0,atrim=duration={seconds}[a]")

def encode_review(source, voice, temp, vf, length, has_audio, motion=False):
    """Isolate finite audio encoding from video filtering/muxing.
    A combined FFmpeg process timed out on the real archive on CI, even
    after bounding apad; each pass now has an explicit output duration.
    """
    mix = temp / "mixed.wav"
    base = ["ffmpeg", "-nostdin", "-v", "error", "-y",
            "-filter_threads", "1", "-filter_complex_threads", "1", "-threads", "2"]
    audio = base + ["-i", str(source), "-i", str(voice)]
    if not has_audio:
        audio += ["-f", "lavfi", "-i",
                  f"anoisesrc=color=pink:amplitude=0.012:sample_rate=48000:d={length:.3f}"]
    audio += ["-filter_complex", audio_mix_filter("[0:a]" if has_audio else "[2:a]", length),
              "-map", "[a]", "-vn", "-t", f"{length:.3f}",
              "-c:a", "pcm_s16le", "-ar", "48000", str(mix)]
    run(audio)
    if abs(duration(mix) - length) > .15:
        raise ValueError("Mixed audio duration does not match target")
    staged = temp / "review.mp4"
    video = base.copy()
    if motion:
        video += ["-stream_loop", "-1"]
    video += ["-i", str(source), "-i", str(mix), "-map", "0:v:0", "-map", "1:a:0",
              "-vf", vf, "-t", f"{length:.3f}", "-c:v", "libx264", "-threads", "2",
              "-preset", "veryfast", "-crf", "21", "-pix_fmt", "yuv420p",
              "-c:a", "aac", "-b:a", "160k", "-ar", "48000",
              "-movflags", "+faststart", str(staged)]
    run(video)
    run(["ffmpeg", "-nostdin", "-v", "error", "-xerror", "-threads", "2",
         "-i", str(staged), "-f", "null", "-"])
    return staged

def render(source, item, root, motion=False):
    root.mkdir(parents=True,exist_ok=True)
    slug = item["slug"]
    if not re.fullmatch(r"[a-z0-9-]+",slug): raise ValueError("Bad episode slug")
    output = root / f'{item["index"]:02d}_{slug}_narrated.mp4'
    srt = output.with_suffix(".srt")
    original = probe(source)
    original_seconds = float(original["format"]["duration"])
    has_audio = any(s["codec_type"]=="audio" for s in original["streams"])
    with tempfile.TemporaryDirectory() as tmp:
        temp=Path(tmp)
        voice,timings=wav_for(item["lines"],temp)
        voice_secs=duration(voice)
        if motion:
            # Existing 3.5-second model clip plays back more slowly and repeats
            # as needed. No extra generated footage is claimed.
            length=max(12.0,voice_secs+1.2)
        else:
            length=original_seconds
            if voice_secs > length-.5:
                raise ValueError("Narration does not fit original footage: "+slug)
        captions="\n".join(f"{i+1}\n{timestamp(a)} --> {timestamp(b)}\n{caption_text(line)}\n" for i,(a,b,line) in enumerate(timings))
        srt.write_text(captions,encoding="utf-8")
        cap=temp/"captions.srt";cap.write_text(captions,encoding="utf-8")
        style="FontName=DejaVu Sans,FontSize=12,Bold=1,PrimaryColour=&H00FFFFFF,OutlineColour=&H00140D08,BorderStyle=3,Outline=1,Shadow=0,MarginV=42,MarginL=12,MarginR=12,Alignment=2"
        subs=f"subtitles={cap}:force_style='{style}'"
        vf=subs
        if motion:
            # Preserve full model frame rather than crop away archive details.
            title=temp/"title.txt"
            title.write_text(slug.replace("-"," ").upper(),encoding="utf-8")
            vf=("setpts=1.65*PTS,fps=24,scale=1080:1920:force_original_aspect_ratio=decrease,"
                "pad=1080:1920:(ow-iw)/2:(oh-ih)/2:color=0x17110d,setsar=1,"
                f"drawtext=fontfile={FONT}:textfile={title}:fontcolor=0xFFE338:fontsize=43:"
                "x=(w-text_w)/2:y=150:box=1:boxcolor=black@0.65:boxborderw=12,"
                f"drawtext=fontfile={FONT}:text=NOSTALGIA.EXE:fontcolor=white:fontsize=30:"
                "x=(w-text_w)/2:y=1740,"+subs)
        staged=encode_review(source, voice, temp, vf, length, has_audio, motion)
        meta=probe(staged)
        if not any(s["codec_name"]=="h264" and (s.get("width"),s.get("height"))==(1080,1920) for s in meta["streams"]):
            raise ValueError("Review video has incorrect codec or dimensions")
        if not any(s["codec_name"]=="aac" for s in meta["streams"]):
            raise ValueError("Review video has no AAC stream")
        if abs(float(meta["format"]["duration"])-length)>=.3:
            raise ValueError("Review video duration mismatch")
        shutil.move(str(staged), str(output))
        result={"index":item["index"],"slug":slug,"file":output.name,"voice":VOICE,"narration":item["lines"],
            "voice_seconds":round(voice_secs,3),"source_seconds":original_seconds,
            "output_seconds":float(meta["format"]["duration"]),"size":output.stat().st_size,
            "source_type":"slowed/repeated genuine Wan motion" if motion else "original animated-photo reel",
            "publication":"REVIEW_ONLY"}
        print("PASS:",output.name,"voice seconds",round(voice_secs,2),flush=True)
        return result

def main():
    p=argparse.ArgumentParser()
    p.add_argument("--source",type=Path,required=True)
    p.add_argument("--stories",type=Path,required=True)
    p.add_argument("--output",type=Path,required=True)
    p.add_argument("--motion",action="store_true")
    p.add_argument("--expected",type=int,default=0)
    p.add_argument("--indices", help="Comma-separated episode numbers for targeted review renders")
    a=p.parse_args()
    data=json.loads(a.stories.read_text(encoding="utf-8"))
    items=data["episodes"]
    assert len(items)==60 and len({i["slug"] for i in items})==60
    assert [i["index"] for i in items]==list(range(1,61))
    if a.indices:
        if not re.fullmatch(r"[0-9]+(?:,[0-9]+)*",a.indices):
            p.error("--indices must be comma-separated integers")
        selected={int(i) for i in a.indices.split(",")}
        if not selected or not selected.issubset(set(range(1,61))):
            p.error("--indices must be within 1..60")
        if a.expected and a.expected!=len(selected):
            p.error("--expected must match the targeted episode count")
        items=[item for item in items if item["index"] in selected]
        a.expected=len(selected)
    report=[]
    a.output.mkdir(parents=True,exist_ok=True)
    for item in items:
        slug=item["slug"]
        name=slug+".mp4" if a.motion else f'{item["index"]:02d}_{slug}.mp4'
        matches=list(a.source.rglob(name))
        if not matches: continue
        if len(matches)!=1: raise ValueError("Ambiguous source: "+name)
        report.append(render(matches[0],item,a.output,a.motion))
        (a.output/"narration-receipt.json").write_text(json.dumps({"publication":"REVIEW_ONLY","reels":report},indent=2)+"\n")
    if not report or (a.expected and len(report)!=a.expected):
        raise RuntimeError(f"Expected {a.expected} real videos; finished {len(report)}")
    print("COMPLETE",len(report),flush=True)

if __name__=="__main__":
    main()
