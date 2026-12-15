#!/usr/bin/env python3
"""Compile a voiced shot ledger. Times are draft unless an alignment is supplied."""
import argparse
import csv
import io
import math
from pathlib import Path
import re
import sys

HEAD = ["frames","beat","voice","picture","sound","words"]
WORD = re.compile(r"[^\W_]+(?:[’'\-][^\W_]+)*(?:%)?", re.UNICODE)

def rows(path, head):
    with path.open(encoding="utf-8-sig", newline="") as f:
        rd = csv.reader(f, delimiter="\t", quoting=csv.QUOTE_NONE)
        if next(rd, None) != head:
            raise ValueError("Expected tab-separated header " + " | ".join(head))
        for idx, row in enumerate(rd, 2):
            if not row:
                continue
            if len(row) != len(head):
                raise ValueError(f"Line {idx} needs {len(head)} tab-separated fields")
            yield idx, [s.strip() for s in row]

def in_table(path):
    shots, ends, tokens, timing = [], [0], [], []
    for i, fields in rows(path, HEAD):
        length, beat, voice, pic, sound, words = fields
        if not length.isdecimal() or int(length) < 1 or not all([beat,voice,pic,sound]):
            raise ValueError(f"Check frame count, beat, direction, picture or sound on line {i}")
        length = int(length)
        group = WORD.findall(words)
        if words and not group:
            raise ValueError(f"Invalid speech on line {i}. Leave the final column empty for silence.")
        if length < len(group):
            raise ValueError(f"Fewer frames than spoken tokens on line {i}")
        start, end = ends[-1], ends[-1]+length
        weights = [2+min(len(w),9)**.72 for w in group]
        rem, acc = length-len(group), 0.0
        cuts = [start]
        for j, value in enumerate(weights):
            acc += value
            cuts.append(start+j+1+round(rem*acc/sum(weights)))
        timing.extend(zip(cuts,cuts[1:],group))
        shots.append((start, end, beat, voice, pic, sound, words))
        ends.append(end)
        tokens.extend(group)
    if not shots or not tokens:
        raise ValueError("Supply at least one shot and a spoken word")
    return shots, tokens, timing

def aligned(path, expected, fps, finish):
    out = []
    for j,(i,(t0,t1,token)) in enumerate(rows(path, ["start","end","word"])):
        if j >= len(expected) or token != expected[j]:
            raise ValueError(f"Word mismatch on alignment line {i}. Match the token list exactly.")
        a,b = float(t0),float(t1)
        if not (0 <= a < b <= finish/fps + 1e-6):
            raise ValueError(f"Invalid seconds on alignment line {i}")
        s,e = round(a*fps),round(b*fps)
        if s >= e or (out and a < previous - 1e-6):
            raise ValueError(f"Overlapping or subframe timing on alignment line {i}")
        out.append((s,e,token))
        previous=b
    if len(out) != len(expected):
        raise ValueError("Alignment is shorter than the voiceover")
    return out

def clock(frame, fps, ass=False):
    unit = 100 if ass else 1000
    seconds, ticks = divmod(round(frame*unit/fps), unit)
    minutes,sec = divmod(seconds,60)
    hours,minute = divmod(minutes,60)
    if ass:
        return f"{hours}:{minute:02}:{sec:02}.{ticks:02}"
    return f"{hours:02}:{minute:02}:{sec:02},{ticks:03}"

def tc(frame,fps):
    s,f=divmod(frame,fps)
    m,s=divmod(s,60)
    h,m=divmod(m,60)
    return f"{h:02}:{m:02}:{s:02}:{f:02}"

def table(header, body):
    s=io.StringIO()
    w=csv.writer(s,delimiter="\t",lineterminator="\n",quoting=csv.QUOTE_NONE,quotechar=None)
    w.writerow(header)
    w.writerows(body)
    return s.getvalue()

def compile_plan(args):
    fps=args.fps
    shots, tokens, rough=in_table(args.plan)
    last=shots[-1][1]
    secs=last/fps
    if args.seconds is not None and (not math.isfinite(args.seconds) or args.seconds<=0 or round(fps*args.seconds)!=last):
        raise ValueError(f"Timeline ends on frame {last} ({secs:.3f}s). Target {args.seconds}s.")
    cues=aligned(args.alignment,tokens,fps,last) if args.alignment else rough
    mode="aligned" if args.alignment else "draft"
    clean=" ".join(s[6] for s in shots if s[6])
    clauses=[v for v in re.split(r"[.!?…]+[”’\"']*\s+|[.!?…]+[”’\"']*$",clean) if WORD.search(v)]
    lens=[len(WORD.findall(v)) for v in clauses]
    lines=[]
    def info(label,value):
        lines.append(f"{label}    {value}")
    info("Captions", "Provided word times rounded to frames" if args.alignment else "Draft weighted estimates. Align to final audio.")
    info("Duration", f"{secs:.3f} s | {last} frames | {fps} fps")
    info("Voice tokens",len(tokens))
    info("Words per minute",f"{len(tokens)*60/secs:.1f}")
    info("Mean unit length", f"{sum(lens)/len(lens):.2f} words, punctuation estimate")
    info("Units of 1–4 words",f"{sum(v<=4 for v in lens)}/{len(lens)}")
    info("Question marks",clean.count("?"))
    n=len(shots)
    info("Beat runs",1+sum(a[2]!=b[2] for a,b in zip(shots,shots[1:])))
    info("Shots",f"{n} | mean {secs/n:.2f} s | {(n-1)*60/secs:.1f} planned changes/min")
    info("Caption holds under 3 frames",sum(e-s<3 for s,e,_ in cues))
    info("Caption onsets moved outside assigned shot",sum(not (s[0]<=a<s[1]) for s,(a,b,w) in zip((s for s in shots for _ in WORD.findall(s[6])),cues)))
    info("Words before You see",next((j for j in range(len(tokens)-1) if tokens[j].lower()=="you" and tokens[j+1].lower()=="see"),"phrase absent"))
    info("Shot flags", "Check flagged windows in context. A shot boundary need not be a pause.")
    for i,(s,e,b,v,p,a,words) in enumerate(shots,1):
        count=len(WORD.findall(words))
        if (e-s)<fps*.35 or (e-s)>fps*3.5 or count*fps/(e-s)>6 or (not count and e-s>=fps):
            info(f"Review shot {i}",f"{b} | {(e-s)/fps:.2f}s | {count} words")
    ass="""[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
ScaledBorderAndShadow: yes
WrapStyle: 2

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Voice,Arial,84,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,7,0,5,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
"""
    subs=[]
    for i,(s,e,w) in enumerate(cues,1):
        label=w if w in args.keep or w=="I" or w.startswith(("I'","I’")) else w.lower()
        subs.append(f"{i}\n{clock(s,fps)} --> {clock(e,fps)}\n{label}\n\n")
        ass+=f"Dialogue: 0,{clock(s,fps,True)},{clock(e,fps,True)},Voice,,0,0,0,,{{\\pos(540,1344)}}{label}\n"
    result={
        "voice.txt": clean+"\n",
        "timing.txt": "\n".join(lines)+"\n",
        "edit.tsv":table(["shot","in_frame","out_frame","in_tc","out_tc"]+HEAD[1:],([i,s,e,tc(s,fps),tc(e,fps),*rest] for i,(s,e,*rest) in enumerate(shots,1))),
        mode+"-words.tsv":table(["start","end","word"],([f"{s/fps:.6f}",f"{e/fps:.6f}",w] for s,e,w in cues)),
        mode+".srt":"".join(subs),
        mode+".ass":ass
    }
    if args.out.exists() and (not args.out.is_dir() or any(args.out.iterdir())):
        raise ValueError("Use a new or empty output folder to protect prior work")
    args.out.mkdir(parents=True,exist_ok=True)
    for name,body in result.items():
        with (args.out/name).open("x",encoding="utf-8",newline="") as f:
            f.write(body)
    print(result["timing.txt"],end="")

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("plan",type=Path)
    p.add_argument("out",type=Path)
    p.add_argument("--alignment",type=Path)
    p.add_argument("--fps",type=int,default=30,choices=range(1,61),metavar="FPS")
    p.add_argument("--seconds",type=float)
    p.add_argument("--keep",action="append",default=[],metavar="Name")
    args=p.parse_args()
    try:
        compile_plan(args)
    except (OSError,ValueError,csv.Error) as exc:
        p.error(str(exc))
if __name__=="__main__":
    main()
