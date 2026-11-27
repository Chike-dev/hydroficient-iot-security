"""
render_evidence.py - render the captured Step 2 logs to terminal-style PNGs.
Every character comes from the .log files in ..\\Screenshots.
"""
import os
from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
SHOTS = os.path.join(HERE, "..", "Screenshots")
FONT_PATH = r"C:\Windows\Fonts\consola.ttf"
FONT_SIZE = 15
PAD = 18
BG = (12, 12, 12)
FG = (220, 220, 220)
TITLE_FG = (120, 200, 255)
OK_FG = (120, 230, 150)
BAD_FG = (255, 120, 120)


def clean(lines):
    out, skip = [], False
    for l in lines:
        if "DeprecationWarning" in l:
            skip = True
            continue
        if skip and l.strip().startswith("client ="):
            skip = False
            continue
        skip = False
        out.append(l.rstrip())
    return out


def read_log(name):
    with open(os.path.join(SHOTS, name), encoding="utf-8-sig", errors="replace") as f:
        return clean(f.read().rstrip("\n").split("\n"))


def render(lines, out_name):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    line_h = FONT_SIZE + 6
    width = int(max(probe.textlength(l, font=font) for l in lines) + PAD * 2)
    height = line_h * len(lines) + PAD * 2
    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        if line.startswith(("$ ", "--- ", "# ")):
            colour = TITLE_FG
        elif "[ACCEPTED]" in line or "PASS |" in line:
            colour = OK_FG
        elif "[REJECTED]" in line or "Failed check" in line or "Reason:" in line:
            colour = BAD_FG
        else:
            colour = FG
        draw.text((PAD, PAD + i * line_h), line, font=font, fill=colour)
    img.save(os.path.join(SHOTS, out_name))
    print(f"  wrote {out_name} ({width}x{height})")


def first_block(lines, marker):
    """Index of the line that starts the SUBSCRIBED confirmation (content start)."""
    for i, l in enumerate(lines):
        if marker in l:
            return i
    return 0


def main():
    a = read_log("subscriber_run_a.log")
    # Part 1 accepts: from the [SUBSCRIBED] line through the 5th ACCEPTED block
    start = first_block(a, "[SUBSCRIBED]")
    # find end = line after the 5th "5 accepted, 0 rejected"
    end = next(i for i, l in enumerate(a) if "5 accepted, 0 rejected" in l) + 1
    render(["$ python subscriber_defended.py    # Part 1: fresh messages", ""]
           + a[start:end], "p6_s2_a_accepted.png")

    # Part 2 rejects (TIMESTAMP): the REJECTED blocks
    rej_start = next(i for i, l in enumerate(a) if "[REJECTED]" in l) - 1
    render(["$ python replay_attacker.py --mode replay   # Part 2: replay after 30s",
            "# subscriber rejects every stale replay on the TIMESTAMP check", ""]
           + a[rej_start:], "p6_s2_b_rejected_timestamp.png")

    # Part 3 quick replay (SEQUENCE): run B
    b = read_log("subscriber_run_b.log")
    bstart = first_block(b, "[SUBSCRIBED]")
    render(["$ python subscriber_defended.py   # Part 3: restart (counters reset)",
            "# publisher sends seq 1-3 (accepted); immediate replay within the 30s",
            "# window -> timestamp still fresh, SEQUENCE counter catches the replays", ""]
           + b[bstart:], "p6_s2_c_quick_replay_sequence.png")

    # Publisher view: seq + hmac per message
    p = read_log("publisher_defended.log")
    render(["$ python publisher_defended.py", ""] + p, "p6_s2_d_publisher.png")

    print("Done.")


if __name__ == "__main__":
    main()
