import json, os, subprocess, textwrap, datetime, pathlib, random
from PIL import Image, ImageDraw, ImageFont
import arabic_reshaper
from bidi.algorithm import get_display

W,H=1080,1920
ROOT=pathlib.Path(__file__).parent
DATA=ROOT/"data/hadiths.json"
OUT=ROOT/"videos"
OUT.mkdir(exist_ok=True)

def font(paths, size):
    for p in paths:
        if os.path.exists(p):
            return ImageFont.truetype(p,size)
    return ImageFont.load_default()

def rtl(s):
    return get_display(arabic_reshaper.reshape(s))

def wrap(text, fnt, draw, max_width):
    words=text.split()
    lines=[]; line=""
    for word in words:
        test=(line+" "+word).strip()
        if draw.textbbox((0,0),test,font=fnt,direction="rtl" if False else None)[2] <= max_width:
            line=test
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    return lines

def main():
    data=json.loads(DATA.read_text(encoding="utf-8"))
    entries=data.get("hadiths",[])
    if not entries:
        raise SystemExit("No verified Hadith entries found in data/hadiths.json. Add an approved entry before enabling scheduled publishing.")
    today=datetime.date.today()
    # Deterministic weekly rotation, so the same week always uses the same entry.
    week=today.isocalendar().week
    item=entries[(today.isocalendar().year*53+week)%len(entries)]
    required=["arabic","urdu","source","number"]
    if any(not item.get(k) for k in required):
        raise SystemExit("Hadith entry missing Arabic, Urdu translation, source, or number.")
    bg=Image.new("RGB",(W,H),(5,28,22)); d=ImageDraw.Draw(bg)
    # Subtle emerald gradient and gold frame.
    px=bg.load()
    for y in range(H):
        t=y/H
        c=(int(5+3*t),int(35-9*t),int(27-5*t))
        for x in range(W): px[x,y]=c
    d.rounded_rectangle((48,48,W-48,H-48),radius=36,outline=(198,164,94),width=4)
    d.ellipse((W-300,120,W-120,300),outline=(198,164,94),width=5)
    d.ellipse((W-245,90,W-65,270),fill=(5,34,26))
    gold=(224,190,119); ivory=(248,244,229); muted=(210,220,211)
    latin=["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    arabic=["/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf","/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    titlef=font(latin,54); arfont=font(arabic,58); urfont=font(arabic,48); smallf=font(latin,34)
    d.text((W//2,230),"HADITH OF THE WEEK",font=titlef,fill=gold,anchor="mm")
    d.line((230,300,W-230,300),fill=gold,width=3)
    ar=rtl(item["arabic"])
    d.multiline_text((W//2,520),ar,font=arfont,fill=ivory,anchor="mm",align="center",spacing=24,direction="rtl")
    d.text((W//2,850),"ترجمہ",font=urfont,fill=gold,anchor="mm")
    ur=rtl(item["urdu"])
    # Urdu is rendered as shaped text, with conservative line breaks.
    words=ur.split()
    lines=[]; line=""
    for word in words:
        candidate=(line+" "+word).strip()
        if d.textbbox((0,0),candidate,font=urfont)[2] < 850: line=candidate
        else:
            if line: lines.append(line)
            line=word
    if line: lines.append(line)
    y=950
    for ln in lines[:7]:
        d.text((W//2,y),ln,font=urfont,fill=ivory,anchor="mm",direction="rtl")
        y+=78
    d.line((180,1510,W-180,1510),fill=gold,width=2)
    d.text((W//2,1580),f"{item['source']}  |  Hadith No. {item['number']}",font=smallf,fill=muted,anchor="mm")
    d.text((W//2,1710),"Ilm ko aage pohanchaiye",font=smallf,fill=gold,anchor="mm")
    date=today.isoformat()
    stem=f"hadith-{date}"
    png=OUT/(stem+".png"); mp4=OUT/(stem+".mp4")
    bg.save(png)
    cmd=["ffmpeg","-y","-loop","1","-i",str(png),"-t","38","-vf",
         "zoompan=z='min(zoom+0.00025,1.035)':d=950:s=1080x1920:fps=25,format=yuv420p",
         "-r","25","-c:v","libx264","-preset","veryfast","-crf","25",str(mp4)]
    subprocess.run(cmd,check=True)
    (OUT/"index.json").write_text(json.dumps([{"title":"Hadith of the Week","date":date,"file":mp4.name}],ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Rendered {mp4}")
if __name__=="__main__": main()
