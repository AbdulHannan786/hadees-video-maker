
import json
import math
import random
import shutil
import subprocess
import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont

W, H = 1080, 1920
FPS = 15
DURATION = 38
FRAMES = FPS * DURATION

ROOT = Path(__file__).parent
DATA = ROOT / "data" / "hadiths.json"
OUTDIR = ROOT / "videos"
FRAMEDIR = ROOT / "frames"
ASSETDIR = ROOT / "assets"

OUTDIR.mkdir(exist_ok=True)
FRAMEDIR.mkdir(exist_ok=True)
ASSETDIR.mkdir(exist_ok=True)

OUT = OUTDIR / "latest.mp4"

GOLD = (225, 190, 112)
PALE_GOLD = (255, 235, 190)
CREAM = (250, 244, 226)
GREEN = (4, 28, 22)

# Font file paths
ARABIC_FONT_PATH = ASSETDIR / "InkBrushArabic.otf"
URDU_FONT_PATH = ASSETDIR / "JameelNoori.ttf"

LATIN_FONT_PATH = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
)


def load_font(path, size):

    if not Path(path).exists():
        raise SystemExit(
            f"Font file not found: {path}"
        )

    try:
        return ImageFont.truetype(str(path), size)

    except Exception as error:
        raise SystemExit(
            f"Could not load font {path}: {error}"
        )


ARABIC_FONT = load_font(ARABIC_FONT_PATH, 67)
URDU_FONT = load_font(URDU_FONT_PATH, 51)

LATIN_FONT = ImageFont.truetype(
    LATIN_FONT_PATH, 32
)

SMALL_FONT = ImageFont.truetype(
    LATIN_FONT_PATH, 25
)


def get_weekly_hadith_index():

    pakistan = datetime.datetime.now(
        ZoneInfo("Asia/Karachi")
    )

    today = pakistan.date()

    days_since_friday = (today.weekday() - 4) % 7

    friday = today - datetime.timedelta(
        days=days_since_friday
    )

    if today.weekday() == 4 and pakistan.hour < 6:
        friday -= datetime.timedelta(days=7)

    first_friday = datetime.date(2026, 12, 4)

    days_difference = (friday - first_friday).days

    week_index = max(0, days_difference // 7)

    return week_index


def load_hadith():

    if not DATA.exists():
        raise SystemExit("Missing data/hadiths.json")

    try:
        entries = json.loads(
            DATA.read_text(encoding="utf-8")
        )

    except Exception as error:
        raise SystemExit(
            f"Could not read Hadith JSON: {error}"
        )

    if not isinstance(entries, list):
        raise SystemExit(
            "Hadith JSON must contain a list of entries."
        )

    reviewed = []

    for item in entries:

        if not isinstance(item, dict):
            continue

        note = str(item.get("note") or "")

        if (
            item.get("reviewed") is True
            and not note.strip().upper().startswith("DEMO ONLY")
        ):
            reviewed.append(item)

    if not reviewed:
        raise SystemExit(
            "No reviewed Hadith entries. Verify the source first."
        )

    week_index = get_weekly_hadith_index()

    entry = reviewed[week_index % len(reviewed)]

    required_fields = [
        "arabic",
        "urdu",
        "source",
        "number"
    ]

    for field in required_fields:

        if not entry.get(field):
            raise SystemExit(
                f"Selected Hadith is missing: {field}"
            )

    print(
        f"Selected Hadith: {entry.get('id', 'Unknown')}"
    )

    print(
        f"Weekly index: {week_index}"
    )

    return entry


def make_background():

    small_w, small_h = 270, 480

    im = Image.new("RGB", (small_w, small_h))
    px = im.load()

    for y in range(small_h):

        for x in range(small_w):

            glow = max(
                0.0,
                1.0 - math.sqrt(
                    ((x - small_w * 0.5) / (small_w * 0.8)) ** 2 +
                    ((y - small_h * 0.34) / (small_h * 0.9)) ** 2
                )
            )

            px[x, y] = (
                int(3 + 3 * glow),
                int(18 + 37 * glow),
                int(15 + 25 * glow)
            )

    im = im.resize(
        (W, H),
        Image.Resampling.BICUBIC
    )

    d = ImageDraw.Draw(im)

    d.rectangle(
        (0, 1390, W, H),
        fill=(3, 20, 17)
    )

    d.ellipse(
        (-250, 1320, 1330, 1830),
        fill=(5, 31, 25)
    )

    shadow = (3, 18, 16)

    d.rectangle(
        (250, 1120, 830, 1500),
        fill=shadow
    )

    d.rectangle(
        (320, 1040, 760, 1500),
        fill=shadow
    )

    d.pieslice(
        (350, 850, 730, 1260),
        180,
        360,
        fill=shadow
    )

    d.rectangle(
        (350, 1050, 730, 1430),
        fill=shadow
    )

    d.pieslice(
        (445, 760, 635, 1050),
        180,
        360,
        fill=(4, 22, 19)
    )

    d.rectangle(
        (445, 900, 635, 1120),
        fill=(4, 22, 19)
    )

    for cx in (205, 875):

        d.rectangle(
            (cx - 34, 850, cx + 34, 1480),
            fill=shadow
        )

        d.rectangle(
            (cx - 48, 910, cx + 48, 950),
            fill=shadow
        )

        d.pieslice(
            (cx - 50, 790, cx + 50, 960),
            180,
            360,
            fill=shadow
        )

        d.rectangle(
            (cx - 50, 870, cx + 50, 930),
            fill=shadow
        )

        d.polygon(
            [
                (cx - 34, 790),
                (cx, 690),
                (cx + 34, 790)
            ],
            fill=(6, 29, 24)
        )

        d.ellipse(
            (cx - 7, 670, cx + 7, 684),
            fill=GOLD
        )

    d.line(
        (540, 720, 540, 665),
        fill=GOLD,
        width=4
    )

    d.ellipse(
        (531, 650, 549, 668),
        fill=GOLD
    )

    for x in (390, 500, 610, 720):

        d.rounded_rectangle(
            (x - 25, 1210, x + 25, 1370),
            radius=25,
            fill=(18, 55, 43)
        )

        d.rectangle(
            (x - 4, 1260, x + 4, 1370),
            fill=(112, 83, 42)
        )

    d.rounded_rectangle(
        (48, 55, W - 48, H - 55),
        radius=42,
        outline=GOLD,
        width=4
    )

    d.rounded_rectangle(
        (66, 73, W - 66, H - 73),
        radius=34,
        outline=(104, 83, 48),
        width=2
    )

    rng = random.Random(29)
    stars = []

    for _ in range(95):

        x = rng.randint(90, W - 90)
        y = rng.randint(100, 780)
        r = rng.choice((2, 2, 3, 4))

        stars.append((x, y, r))

    return im, stars


BASE, STARS = make_background()


def get_text_bbox(draw, text, font, spacing, language):

    try:

        return draw.multiline_textbbox(
            (0, 0),
            text,
            font=font,
            spacing=spacing,
            align="center",
            direction="rtl",
            language=language
        )

    except Exception:

        return draw.multiline_textbbox(
            (0, 0),
            text,
            font=font,
            spacing=spacing,
            align="center"
        )


def wrap_rtl_text(draw, text, font, max_width, language):

    words = str(text).split()

    lines = []
    current_line = ""

    for word in words:

        test_line = (
            current_line + " " + word
        ).strip()

        try:

            bbox = draw.textbbox(
                (0, 0),
                test_line,
                font=font,
                direction="rtl",
                language=language
            )

        except Exception:

            bbox = draw.textbbox(
                (0, 0),
                test_line,
                font=font
            )

        text_width = bbox[2] - bbox[0]

        if text_width <= max_width:

            current_line = test_line

        else:

            if current_line:
                lines.append(current_line)

            current_line = word

    if current_line:
        lines.append(current_line)

    return "\n".join(lines)


def fit_text(draw, text, font_path, max_width, max_height, language, starting_size):

    for size in range(starting_size, 27, -1):

        font = ImageFont.truetype(
            str(font_path), size
        )

        spacing = max(8, size // 4)

        wrapped = wrap_rtl_text(
            draw,
            text,
            font,
            max_width,
            language
        )

        bbox = get_text_bbox(
            draw,
            wrapped,
            font,
            spacing,
            language
        )

        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        if (
            text_width <= max_width
            and text_height <= max_height
        ):

            return font, wrapped, spacing, text_width, text_height

    font = ImageFont.truetype(
        str(font_path), 27
    )

    spacing = 8

    wrapped = wrap_rtl_text(
        draw,
        text,
        font,
        max_width,
        language
    )

    bbox = get_text_bbox(
        draw,
        wrapped,
        font,
        spacing,
        language
    )

    return (
        font,
        wrapped,
        spacing,
        bbox[2] - bbox[0],
        bbox[3] - bbox[1]
    )


def draw_text_panel(
    im,
    text,
    font_path,
    region,
    color,
    language,
    starting_size
):

    x1, y1, x2, y2 = region

    region_width = x2 - x1
    region_height = y2 - y1

    padding_x = 28
    padding_y = 22

    max_width = region_width - (padding_x * 2)
    max_height = region_height - (padding_y * 2)

    d = ImageDraw.Draw(im)

    font, wrapped, spacing, text_width, text_height = fit_text(
        d,
        text,
        font_path,
        max_width,
        max_height,
        language,
        starting_size
    )

    panel_width = min(
        region_width,
        text_width + padding_x * 2
    )

    panel_height = min(
        region_height,
        text_height + padding_y * 2
    )

    center_x = (x1 + x2) // 2
    center_y = (y1 + y2) // 2

    panel = (
        int(center_x - panel_width / 2),
        int(center_y - panel_height / 2),
        int(center_x + panel_width / 2),
        int(center_y + panel_height / 2)
    )

    # 50 percent transparent dark green background
    overlay = Image.new(
        "RGBA",
        (W, H),
        (0, 0, 0, 0)
    )

    overlay_draw = ImageDraw.Draw(overlay)

    overlay_draw.rounded_rectangle(
        panel,
        radius=24,
        fill=(2, 20, 15, 128)
    )

    im.alpha_composite(overlay)

    d = ImageDraw.Draw(im)

    d.multiline_text(
        (center_x, center_y),
        wrapped,
        font=font,
        fill=color,
        anchor="mm",
        align="center",
        spacing=spacing,
        direction="rtl",
        language=language
    )


def draw_rtl(draw, xy, text, font, fill, language="ur"):

    try:

        draw.multiline_text(
            xy,
            text,
            font=font,
            fill=fill,
            anchor="mm",
            align="center",
            spacing=12,
            direction="rtl",
            language=language
        )

    except Exception:

        draw.multiline_text(
            xy,
            text,
            font=font,
            fill=fill,
            anchor="mm",
            align="center",
            spacing=12
        )


def draw_frame(entry, frame_no):

    # RGBA is used for transparent text backgrounds
    im = BASE.copy().convert("RGBA")

    d = ImageDraw.Draw(im)

    # Twinkling stars
    for i, (x, y, r) in enumerate(STARS):

        pulse = 0.5 + 0.5 * math.sin(
            frame_no * 0.12 + i
        )

        shade = int(95 + 130 * pulse)

        d.ellipse(
            (x-r, y-r, x+r, y+r),
            fill=(
                shade,
                int(shade * 0.83),
                int(shade * 0.53)
            )
        )

    # Crescent moon
    moon_x, moon_y = 540, 245

    d.ellipse(
        (
            moon_x-54,
            moon_y-54,
            moon_x+54,
            moon_y+54
        ),
        fill=GOLD
    )

    d.ellipse(
        (
            moon_x-29,
            moon_y-66,
            moon_x+75,
            moon_y+34
        ),
        fill=(7, 35, 27)
    )

    # Lanterns
    for side, base_x in enumerate((155, 925)):

        swing = math.sin(
            frame_no * 0.055 + side * 1.7
        ) * 15

        x = int(base_x + swing)
        top = 330

        d.line(
            (base_x, 75, x, top),
            fill=(151, 119, 62),
            width=3
        )

        d.polygon(
            [
                (x-27, top),
                (x+27, top),
                (x+20, top+78),
                (x, top+96),
                (x-20, top+78)
            ],
            fill=(116, 82, 37),
            outline=GOLD
        )

        d.rectangle(
            (x-15, top+12, x+15, top+70),
            fill=(242, 185, 83)
        )

        d.ellipse(
            (x-35, top-9, x+35, top+12),
            outline=GOLD,
            width=3
        )

        d.arc(
            (x-20, top+48, x+20, top+90),
            0,
            180,
            fill=(255, 222, 150),
            width=3
        )

    # Floating particles
    for i in range(18):

        x = int(
            (i * 137 + frame_no * (1 + i % 3)) % W
        )

        y = int(
            520 + (i * 89 + frame_no * 2) % 1040
        )

        r = 2 + (i % 3)

        d.ellipse(
            (x-r, y-r, x+r, y+r),
            fill=(181, 145, 75)
        )

    # Header
    d.text(
        (W // 2, 390),
        "JUMMAH MESSAGE",
        font=LATIN_FONT,
        fill=GOLD,
        anchor="mm"
    )

    d.line(
        (315, 435, 765, 435),
        fill=(151, 119, 62),
        width=2
    )

    # Arabic Hadith panel
    draw_text_panel(
        im,
        entry["arabic"],
        ARABIC_FONT_PATH,
        (110, 480, 970, 820),
        PALE_GOLD,
        "ar",
        67
    )

    d = ImageDraw.Draw(im)

    # Divider
    d.line(
        (220, 850, W - 220, 850),
        fill=GOLD,
        width=3
    )

    # Urdu translation panel
    draw_text_panel(
        im,
        entry["urdu"],
        URDU_FONT_PATH,
        (110, 875, 970, 1410),
        CREAM,
        "ur",
        51
    )

    d = ImageDraw.Draw(im)

    # Reference
    d.text(
        (W // 2, 1455),
        entry["source"],
        font=LATIN_FONT,
        fill=GOLD,
        anchor="mm"
    )

    d.text(
        (W // 2, 1510),
        f"Hadith No. {entry['number']}",
        font=SMALL_FONT,
        fill=CREAM,
        anchor="mm"
    )

    # Closing message
    draw_rtl(
        d,
        (W // 2, 1645),
        "اللہ ہمیں عمل کی توفیق عطا فرمائے",
        URDU_FONT,
        GOLD,
        "ur"
    )

    d.text(
        (W // 2, 1765),
        "JUMMAH MUBARAK",
        font=LATIN_FONT,
        fill=GOLD,
        anchor="mm"
    )

    return im.convert("RGB")


def main():

    entry = load_hadith()

    if FRAMEDIR.exists():
        shutil.rmtree(FRAMEDIR)

    FRAMEDIR.mkdir(parents=True)

    print(
        f"Rendering {DURATION} seconds at {W}x{H}..."
    )

    for i in range(FRAMES):

        frame = draw_frame(entry, i)

        frame.save(
            FRAMEDIR / f"frame_{i:04d}.jpg",
            "JPEG",
            quality=88,
            optimize=True
        )

    silent_out = OUTDIR / "silent.mp4"

    subprocess.run([
        "ffmpeg", "-y",
        "-framerate", str(FPS),
        "-i", str(FRAMEDIR / "frame_%04d.jpg"),
        "-c:v", "libx264",
        "-preset", "veryfast",
        "-crf", "21",
        "-pix_fmt", "yuv420p",
        "-movflags", "+faststart",
        str(silent_out)
    ], check=True)

    shutil.copy2(silent_out, OUT)

    print("Video successfully created without audio.")
    print(f"Created {OUT}")


if __name__ == "__main__":
    main()
