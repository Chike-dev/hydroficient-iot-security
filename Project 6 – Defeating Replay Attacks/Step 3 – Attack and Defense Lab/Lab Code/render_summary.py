"""Render the four experiment SUMMARY blocks into one terminal-style PNG,
plus a quantized copy of the chart. Source: the exp_*.log files + the chart."""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "Screenshots")
FONT = r"C:\Windows\Fonts\consola.ttf"
FS, PAD, LH = 15, 18, 21
BG, FG, TITLE = (12, 12, 12), (220, 220, 220), (120, 200, 255)
GOOD, BAD = (120, 230, 150), (255, 150, 120)


def summary_block(log):
    with open(os.path.join(SHOTS, log), encoding="utf-8-sig", errors="replace") as f:
        lines = f.read().split("\n")
    i = next(k for k, l in enumerate(lines) if "EXPERIMENT SUMMARY" in l)
    # from the "===" above EXPERIMENT SUMMARY through the last data row
    start = i - 1
    end = next(k for k in range(i, len(lines)) if "[SAVED]" in lines[k])
    return [l.rstrip() for l in lines[start:end] if l.strip()]


lines = ["$ python defense_tester.py --defense none --attack all",
         "$ python defense_tester.py --defense timestamp --attack all",
         "$ python defense_tester.py --defense counter --attack all",
         "$ python defense_tester.py --defense all --attack all", ""]
for log in ["exp_none.log", "exp_timestamp.log", "exp_counter.log", "exp_all.log"]:
    lines += summary_block(log) + [""]

font = ImageFont.truetype(FONT, FS)
probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
w = int(max(probe.textlength(l, font=font) for l in lines) + PAD * 2)
h = LH * len(lines) + PAD * 2
img = Image.new("RGB", (w, h), BG)
d = ImageDraw.Draw(img)
for i, l in enumerate(lines):
    c = TITLE if l.startswith("$ ") else (
        GOOD if l.rstrip().endswith("100%") else (
            BAD if l.rstrip().endswith(" 0%") else FG))
    d.text((PAD, PAD + i * LH), l, font=font, fill=c)
out = os.path.join(SHOTS, "p6_s3_terminal_summary.png")
img.save(out)
print("wrote", out, img.size)

# quantized small copy of the chart for embedding
chart = Image.open(os.path.join(SHOTS, "defense_comparison.png")).convert("RGB")
chart.quantize(colors=64, method=Image.MEDIANCUT).save(
    os.path.join(SHOTS, "defense_comparison_small.png"), optimize=True)
print("chart small:", os.path.getsize(os.path.join(SHOTS, "defense_comparison_small.png")))
