
import json
import math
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

BACKGROUND_VIDEO = ASSETDIR / "golden-sunset.mp4"
MOSQUE_FRAME_PATH = ASSETDIR / "mosque-frame.png"

ARABIC_FONT_PATH = ASSETDIR / "InkBrushArabic.otf"
URDU_FONT_PATH = ASSETDIR / "JameelNoori.ttf"

LATIN_FONT_PATH = (
    "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
)

OUTDIR.mkdir(exist_ok=True)
ASSETDIR.mkdir(exist_ok=True)

OUT = OUTDIR / "latest.mp4"

GOLD = (225, 190, 112)
PALE_GOLD = (255, 235, 190)
CREAM = (250, 244, 226)


def load_font(path, size):

    if not Path(path).exists():
        raise SystemExit(f"Font file not found: {path}")

    try:
        return ImageFont.truetype(str(path), size)

    except Exception as error:
        raise SystemExit(
            f"Could not load font {path}: {error}"
        )


ARABIC_FONT = load_font(ARABIC_FONT_PATH, 67)
URDU_FONT = load_font(URDU_FONT_PATH, 55)

LATIN_FONT = ImageFont.truetype(
    LATIN_FONT_PATH, 32
)

SOURCE_FONT = ImageFont.truetype(
    LATIN_FONT_PATH, 36
)

NUMBER_FONT = ImageFont.truetype(
    LATIN_FONT_PATH, 30
)

JUMMAH_FONT = ImageFont.truetype(
    LATIN_FONT_PATH, 38
)


def load_mosque_frame():

    if not MOSQUE_FRAME_PATH.exists():
        raise SystemExit(
            f"Mosque frame not found: {MOSQUE_FRAME_PATH}"
        )

    try:
        frame = Image.open(
            MOSQUE_FRAME_PATH
        ).convert("RGBA")

    except Exception as error:
        raise SystemExit(
            f"Could not open mosque frame: {error}"
        )

    if frame.width != W:

        new_height = int(
            frame.height * W / frame.width
        )

        frame = frame.resize(
            (W, new_height),
            Image.Resampling.LANCZOS
        )

    print(
        f"Mosque overlay loaded: {frame.width}x{frame.height}"
    )

    return frame


MOSQUE_FRAME = load_mosque_frame()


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


def get_animation_schedule(entry):

    header_duration = 30

    arabic_duration = max(
        24,
        min(75, len(str(entry["arabic"]).split()) * 6)
    )

    urdu_duration = max(
        24,
        min(75, len(str(entry["urdu"]).split()) * 6)
    )

    source_duration = 30
    number_duration = 24

    dua = "اللہ ہمیں عمل کی توفیق عطا فرمائے"

    dua_duration = max(
        24,
        min(48, len(dua.split()) * 7)
    )

    jummah_duration = 30

    schedule = {}

    schedule["header_start"] = 0
    schedule["header_end"] = header_duration

    schedule["arabic_start"] = (
        schedule["header_end"] + 5
    )

    schedule["arabic_end"] = (
        schedule["arabic_start"] + arabic_duration
    )

    schedule["urdu_start"] = (
        schedule["arabic_end"] + 8
    )

    schedule["urdu_end"] = (
        schedule["urdu_start"] + urdu_duration
    )

    schedule["source_start"] = (
        schedule["urdu_end"] + 8
    )

    schedule["source_end"] = (
        schedule["source_start"] + source_duration
    )

    schedule["number_start"] = (
        schedule["source_end"] + 5
    )

    schedule["number_end"] = (
        schedule["number_start"] + number_duration
    )

    schedule["dua_start"] = (
        schedule["number_end"] + 5
    )

    schedule["dua_end"] = (
        schedule["dua_start"] + dua_duration
    )

    schedule["jummah_start"] = (
        schedule["dua_end"] + 5
    )

    schedule["jummah_end"] = (
        schedule["jummah_start"] + jummah_duration
    )

    print("Typing animation schedule:")
    print(schedule)

    return schedule


def get_progress(frame_no, start_frame, end_frame):

    if frame_no < start_frame:
        return 0.0

    if frame_no >= end_frame:
        return 1.0

    duration = max(1, end_frame - start_frame)

    return min(
        1.0,
        (frame_no - start_frame + 1) / duration
    )


def reveal_chars(text, progress):

    text = str(text)

    if progress <= 0:
        return ""

    if progress >= 1:
        return text

    total = len(text)

    visible = max(
        1,
        math.ceil(total * progress)
    )

    return text[:visible]


def reveal_words(text, progress):

    words = str(text).split()

    if progress <= 0:
        return ""

    if progress >= 1:
        return str(text)

    total = len(words)

    visible = max(
        1,
        math.ceil(total * progress)
    )

    return " ".join(words[:visible])


def extract_background_frames():

    if not BACKGROUND_VIDEO.exists():
        raise SystemExit(
            f"Background video not found: {BACKGROUND_VIDEO}"
        )

    bg_dir = FRAMEDIR / "background"

    bg_dir.mkdir(parents=True, exist_ok=True)

    print("Extracting sunset video frames...")

    subprocess.run([
        "ffmpeg",
        "-y",
        "-stream_loop", "-1",
        "-i", str(BACKGROUND_VIDEO),
        "-an",
        "-vf",
        (
            f"scale={W}:{H}:force_original_aspect_ratio=increase,"
            f"crop={W}:{H},fps={FPS},setsar=1"
        ),
        "-frames:v", str(FRAMES),
        "-q:v", "2",
        str(bg_dir / "bg_%04d.jpg")
    ], check=True)

    extracted = list(
        bg_dir.glob("bg_*.jpg")
    )

    if len(extracted) != FRAMES:
        raise SystemExit(
            f"Expected {FRAMES} background frames, "
            f"but found {len(extracted)}."
        )

    print(
        f"Background frames ready: {len(extracted)}"
    )

    return bg_dir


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


def fit_text(
    draw,
    text,
    font_path,
    max_width,
    max_height,
    language,
    starting_size
):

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

            return (
                font,
                wrapped,
                spacing,
                text_width,
                text_height
            )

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

    if not text.strip():
        return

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

    overlay = Image.new(
        "RGBA",
        (W, H),
        (0, 0, 0, 0)
    )

    overlay_draw = ImageDraw.Draw(overlay)

    overlay_draw.rounded_rectangle(
        panel,
        radius=24,
        fill=(2, 20, 15, 150)
    )

    overlay_draw.rounded_rectangle(
        panel,
        radius=24,
        outline=(145, 104, 43, 255),
        width=7
    )

    inner_panel = (
        panel[0] + 4,
        panel[1] + 4,
        panel[2] - 4,
        panel[3] - 4
    )

    overlay_draw.rounded_rectangle(
        inner_panel,
        radius=20,
        outline=(225, 190, 112, 255),
        width=3
    )

    highlight_panel = (
        panel[0] + 8,
        panel[1] + 8,
        panel[2] - 8,
        panel[3] - 8
    )

    overlay_draw.rounded_rectangle(
        highlight_panel,
        radius=17,
        outline=(255, 235, 190, 150),
        width=1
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

    if not text.strip():
        return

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


def draw_footer_panel(im):

    overlay = Image.new(
        "RGBA",
        (W, H),
        (0, 0, 0, 0)
    )

    d = ImageDraw.Draw(overlay)

    panel = (95, 1400, 985, 1845)

    d.rounded_rectangle(
        panel,
        radius=38,
        fill=(2, 20, 15, 215)
    )

    d.rounded_rectangle(
        panel,
        radius=38,
        outline=(145, 104, 43, 255),
        width=6
    )

    inner = (
        panel[0] + 5,
        panel[1] + 5,
        panel[2] - 5,
        panel[3] - 5
    )

    d.rounded_rectangle(
        inner,
        radius=33,
        outline=(225, 190, 112, 210),
        width=2
    )

    im.alpha_composite(overlay)


def draw_footer_text(im, entry, frame_no, schedule):

    d = ImageDraw.Draw(im)

    center_x = W // 2

    # Hadith source, letter by letter
    progress = get_progress(
        frame_no,
        schedule["source_start"],
        schedule["source_end"]
    )

    source_text = reveal_chars(
        entry["source"],
        progress
    )

    if source_text:

        source_y = 1455

        d.text(
            (center_x + 2, source_y + 3),
            source_text,
            font=SOURCE_FONT,
            fill=(0, 0, 0),
            anchor="mm",
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )

        d.text(
            (center_x, source_y),
            source_text,
            font=SOURCE_FONT,
            fill=(255, 220, 135),
            anchor="mm",
            stroke_width=1,
            stroke_fill=(95, 65, 25)
        )

    # Hadith number, letter by letter
    progress = get_progress(
        frame_no,
        schedule["number_start"],
        schedule["number_end"]
    )

    number_text = reveal_chars(
        f"Hadith No. {entry['number']}",
        progress
    )

    if number_text:

        number_y = 1525

        d.text(
            (center_x + 2, number_y + 3),
            number_text,
            font=NUMBER_FONT,
            fill=(0, 0, 0),
            anchor="mm"
        )

        d.text(
            (center_x, number_y),
            number_text,
            font=NUMBER_FONT,
            fill=CREAM,
            anchor="mm",
            stroke_width=1,
            stroke_fill=(40, 35, 20)
        )

    # Urdu closing dua, word by word
    dua = "اللہ ہمیں عمل کی توفیق عطا فرمائے"

    progress = get_progress(
        frame_no,
        schedule["dua_start"],
        schedule["dua_end"]
    )

    visible_dua = reveal_words(
        dua,
        progress
    )

    if visible_dua:

        dua_y = 1640

        draw_rtl(
            d,
            (center_x + 2, dua_y + 3),
            visible_dua,
            URDU_FONT,
            (0, 0, 0),
            "ur"
        )

        draw_rtl(
            d,
            (center_x, dua_y),
            visible_dua,
            URDU_FONT,
            PALE_GOLD,
            "ur"
        )

    # Jummah Mubarak, letter by letter
    progress = get_progress(
        frame_no,
        schedule["jummah_start"],
        schedule["jummah_end"]
    )

    jummah_text = reveal_chars(
        "JUMMAH MUBARAK",
        progress
    )

    if jummah_text:

        jummah_y = 1760

        d.text(
            (center_x + 3, jummah_y + 4),
            jummah_text,
            font=JUMMAH_FONT,
            fill=(0, 0, 0),
            anchor="mm",
            stroke_width=2,
            stroke_fill=(0, 0, 0)
        )

        d.text(
            (center_x, jummah_y),
            jummah_text,
            font=JUMMAH_FONT,
            fill=(255, 220, 135),
            anchor="mm",
            stroke_width=1,
            stroke_fill=(95, 65, 25)
        )


def draw_frame(entry, frame_no, bg_dir, schedule):

    bg_path = (
        bg_dir / f"bg_{frame_no + 1:04d}.jpg"
    )

    if not bg_path.exists():
        raise SystemExit(
            f"Background frame missing: {bg_path}"
        )

    im = Image.open(bg_path).convert("RGBA")

    # Dark transparent layer
    shade = Image.new(
        "RGBA",
        (W, H),
        (0, 0, 0, 38)
    )

    im.alpha_composite(shade)

    # Mosque PNG overlay
    overlay_y = H - MOSQUE_FRAME.height

    im.alpha_composite(
        MOSQUE_FRAME,
        (0, overlay_y)
    )

    d = ImageDraw.Draw(im)

    # Floating golden particles
    for i in range(18):

        x = int(
            (i * 137 + frame_no * (1 + i % 3)) % W
        )

        y = int(
            520 + (i * 89 + frame_no * 2) % 900
        )

        r = 2 + (i % 3)

        d.ellipse(
            (x-r, y-r, x+r, y+r),
            fill=(225, 190, 112, 170)
        )

    # Header typing animation
    progress = get_progress(
        frame_no,
        schedule["header_start"],
        schedule["header_end"]
    )

    header_text = reveal_chars(
        "JUMMAH MESSAGE",
        progress
    )

    if header_text:

        d.text(
            (W // 2, 390),
            header_text,
            font=LATIN_FONT,
            fill=GOLD,
            anchor="mm"
        )

    # Header divider appears after heading finishes
    if frame_no >= schedule["header_end"]:

        d.line(
            (315, 435, 765, 435),
            fill=(225, 190, 112),
            width=2
        )

    # Arabic Hadith typing animation, word by word
    progress = get_progress(
        frame_no,
        schedule["arabic_start"],
        schedule["arabic_end"]
    )

    visible_arabic = reveal_words(
        entry["arabic"],
        progress
    )

    if visible_arabic:

        draw_text_panel(
            im,
            visible_arabic,
            ARABIC_FONT_PATH,
            (110, 480, 970, 820),
            PALE_GOLD,
            "ar",
            67
        )

    # Divider appears after Arabic finishes
    if frame_no >= schedule["arabic_end"]:

        d = ImageDraw.Draw(im)

        d.line(
            (220, 850, W - 220, 850),
            fill=GOLD,
            width=3
        )

    # Urdu translation typing animation, word by word
    progress = get_progress(
        frame_no,
        schedule["urdu_start"],
        schedule["urdu_end"]
    )

    visible_urdu = reveal_words(
        entry["urdu"],
        progress
    )

    if visible_urdu:

        draw_text_panel(
            im,
            visible_urdu,
            URDU_FONT_PATH,
            (110, 875, 970, 1410),
            CREAM,
            "ur",
            51
        )

    # Footer appears when source typing begins
    if frame_no >= schedule["source_start"]:

        draw_footer_panel(im)

        draw_footer_text(
            im,
            entry,
            frame_no,
            schedule
        )

    return im.convert("RGB")


def main():

    entry = load_hadith()

    schedule = get_animation_schedule(entry)

    if not BACKGROUND_VIDEO.exists():
        raise SystemExit(
            "Please upload golden-sunset.mp4 into assets folder."
        )

    if not MOSQUE_FRAME_PATH.exists():
        raise SystemExit(
            "Please upload mosque-frame.png into assets folder."
        )

    if FRAMEDIR.exists():
        shutil.rmtree(FRAMEDIR)

    FRAMEDIR.mkdir(parents=True)

    print(
        f"Rendering {DURATION} seconds at {W}x{H}..."
    )

    bg_dir = extract_background_frames()

    # Render final Hadith frames
    for i in range(FRAMES):

        frame = draw_frame(
            entry,
            i,
            bg_dir,
            schedule
        )

        frame.save(
            FRAMEDIR / f"frame_{i:04d}.jpg",
            "JPEG",
            quality=88,
            optimize=True
        )

        if (i + 1) % 50 == 0:
            print(
                f"Rendered {i + 1}/{FRAMES} frames"
            )

    silent_out = OUTDIR / "silent.mp4"

    subprocess.run([
        "ffmpeg",
        "-y",
        "-framerate", str(FPS),
        "-i", str(FRAMEDIR / "frame_%04d.jpg"),
        "-frames:v", str(FRAMES),
        "-an",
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
