import json, os, math, subprocess, textwrap
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

W, H = 1080, 1920
ROOT = Path(__file__).parent
DATA = ROOT / "data" / "hadiths.json"
OUTDIR = ROOT / "videos"
OUTDIR.mkdir(exist_ok=True)
OUT = OUTDIR / "latest.mp4"

def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except Exception:
        return ImageFont.load_default()

def draw_frame(entry, frame_no, total):
    im = Image.new("RGB", (W, H), (5, 25, 20))
    px = im.load()
    # Subtle animated emerald radial glow.
    cx = W * (0.5 + 0.035 * math.sin(frame_no / 18))
    cy = H * (0.36 + 0.025 * math.cos(frame_no / 23))
    for y in range(H):
        for x in range(W):
            d = math.sqrt(((x-cx)/W)**2 + ((y-cy)/H)**2)
            glow = max(0, 1-d*2.1)
            px[x,y] = (int(5+3*glow), int(24+38*glow), int(19+22*glow))
    d = ImageDraw.Draw(im)
    gold = (218, 184, 103)
    d.rounded_rectangle((55,65,W-55,H-65), radius=38, outline=gold, width=4)
    d.arc((180,145,W-180,620), 195, 345, fill=(142,115,57), width=3)
    d.ellipse((W//2-58,155,W//2+58,271), outline=gold, width=4)
    d.ellipse((W//2-20,135,W//2+95,250), fill=(5,35,27))
    d.text((W//2,355), "✦  JUMMAH MESSAGE  ✦", fill=gold, anchor="mm",
           font=font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 32))
    arabic_font = font("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf", 64)
    urdu_font = font("/usr/share/fonts/truetype/noto/NotoNaskhArabic-Regular.ttf", 48)
    basic = font("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 34)
    # Text placement is deliberately simple and legible. Arabic shaping depends on installed libraqm.
    d.multiline_text((W//2,690), entry["arabic"], fill=(255,239,197), font=arabic_font,
                     anchor="mm", align="center", spacing=24, direction="rtl")
    d.line((220,870,W-220,870), fill=gold, width=3)
    d.multiline_text((W//2,1060), entry["urdu"], fill=(250,244,224), font=urdu_font,
                     anchor="mm", align="center", spacing=24, direction="rtl")
    d.text((W//2,1395), entry["source"], fill=gold, font=basic, anchor="mm")
    d.text((W//2,1455), f"Hadith No. {entry['number']}", fill=(226,216,185), font=basic, anchor="mm")
    d.text((W//2,1655), "اللہ ہمیں عمل کی توفیق عطا فرمائے", fill=gold, font=urdu_font, anchor="mm", direction="rtl")
    d.text((W//2,1775), "JUMMAH MUBARAK", fill=(220,190,117), font=basic, anchor="mm")
    return im

def main():
    entries = json.loads(DATA.read_text(encoding="utf-8"))
    reviewed = [x for x in entries if x.get("reviewed") is True]
    if not reviewed:
        raise SystemExit("No reviewed Hadith entries. Verify the source, then set reviewed=true.")
    # Rotate by ISO week number.
    import datetime
    idx = datetime.date.today().isocalendar().week % len(reviewed)
    entry = reviewed[idx]
    temp = ROOT / "frames"
    temp.mkdir(exist_ok=True)
    count, fps = 90, 15
    for i in range(count):
        draw_frame(entry, i, count).save(temp / f"frame_{i:04d}.png")
    cmd = ["ffmpeg","-y","-framerate",str(fps),"-i",str(temp/"frame_%04d.png"),
           "-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",str(OUT)]
    subprocess.run(cmd, check=True)
    audio = ROOT / "assets" / "background.mp3"
    if audio.exists():
        temp_out = OUT.with_name("latest_with_audio.mp4")
        subprocess.run(["ffmpeg","-y","-i",str(OUT),"-stream_loop","-1","-i",str(audio),
                        "-shortest","-c:v","copy","-c:a","aac","-b:a","128k",str(temp_out)],check=True)
        temp_out.replace(OUT)
    print(f"Created {OUT}")
if __name__ == "__main__":
    main()
