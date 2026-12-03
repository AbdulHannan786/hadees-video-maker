    audio = ASSETDIR / "background.mp3"
    if audio.exists():
        subprocess.run([
            "ffmpeg", "-y", "-i", str(silent_out),
            "-stream_loop", "-1", "-i", str(audio),
            "-map", "0:v:0", "-map", "1:a:0",
            "-c:v", "copy", "-c:a", "aac", "-b:a", "128k",
            "-t", str(DURATION), "-shortest",
            "-movflags", "+faststart", str(OUT)
        ], check=True)
        print("Background music added.")
    else:
        silent_out.replace(OUT)
        print("No assets/background.mp3 found. Video created without music.")
