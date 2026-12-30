import math, random, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H, FPS = 1280, 720, 30
dur = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
    "format=duration", "-of", "csv=p=0", str(ROOT / "narasi-swarm.mp3")]))
frames = int(dur * FPS)
rng = random.Random(42)
agents = [(rng.uniform(80, 1200), rng.uniform(150, 560),
           rng.choice(["BULL", "BASE", "BEAR"])) for _ in range(200)]
# bobot akhir sesuai simulasi: BEAR 60, BASE 35.5, BULL 4.5
agents = [(x, y, "BEAR" if i < 120 else "BASE" if i < 191 else "BULL")
          for i, (x, y, _) in enumerate(agents)]
COLORS = {"BULL": (46, 204, 113), "BASE": (241, 196, 15), "BEAR": (231, 76, 60)}
TARGET = {"BULL": (1050, 430), "BASE": (640, 430), "BEAR": (230, 430)}

def font(size):
    for p in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",):
        try: return ImageFont.truetype(p, size)
        except OSError: pass
    return ImageFont.load_default()

with tempfile.TemporaryDirectory() as tmp:
    for f in range(frames):
        t = f / frames
        img = Image.new("RGB", (W, H), (10, 10, 14))
        d = ImageDraw.Draw(img)
        d.text((60, 40), "TRACAS SWARM XAUUSD", font=font(52), fill=(212, 175, 55))
        d.text((60, 105), "200 agen analis · 12 ronde · EDUKASI · BELUM TERBUKTI",
               font=font(26), fill=(220, 220, 220))
        ease = min(1.0, t * 1.6)
        ease = ease * ease * (3 - 2 * ease)
        for i, (x, y, s) in enumerate(agents):
            tx, ty = TARGET[s]
            tx += ((i * 37) % 160) - 80
            ty += ((i * 53) % 120) - 60
            px, py = x + (tx - x) * ease, y + (ty - y) * ease
            px += math.sin(f / 9 + i) * 3
            d.ellipse([px - 5, py - 5, px + 5, py + 5], fill=COLORS[s])
        labels = [("BEAR 60%", 230), ("BASE 35,5%", 640), ("BULL 4,5%", 1050)]
        for txt, cx in labels:
            d.text((cx - 90, 590), txt, font=font(34), fill=(255, 255, 255))
        d.text((60, 665), "Simulasi skenario, bukan ramalan, bukan saran transaksi",
               font=font(24), fill=(170, 170, 170))
        img.save(f"{tmp}/{f:04d}.png")
        if f == frames // 2:
            img.save(ROOT / "poster-swarm.png")
    subprocess.run(["ffmpeg", "-y", "-framerate", str(FPS), "-i", f"{tmp}/%04d.png",
                    "-i", str(ROOT / "narasi-swarm.mp3"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-c:a", "aac", "-shortest",
                    str(ROOT / "contoh-tracas-swarm-xauusd.mp4")],
                   check=True, capture_output=True)
print("durasi", round(dur, 1), "detik")
