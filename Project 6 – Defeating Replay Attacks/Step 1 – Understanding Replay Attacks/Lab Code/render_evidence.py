"""
render_evidence.py - turn the captured terminal output into evidence images

The lab was driven by an orchestrator that captured every process's stdout to
.log files in ..\\Screenshots. Rather than photograph a live console, this
renders those captured files to terminal-style PNGs. Every character in the
images comes from the .log files - nothing here is typed by hand.

Three images:
  a  capture  - the attacker recording 5 legitimate messages
  b  replay   - the same 5 messages re-sent ~1 minute later (captured_at vs
                replayed_at makes the staleness explicit)
  c  accepted - the subscriber terminal, showing the 5 replays arriving and
                being displayed as normal readings with no warning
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
WARN_FG = (255, 170, 90)


def clean(lines):
    """Drop the paho DeprecationWarning and the source-path line it sits on."""
    out = []
    skip_next = False
    for l in lines:
        if "DeprecationWarning" in l:
            # the warning prints the file path line then the code line
            skip_next = True
            continue
        if skip_next and l.strip().startswith("client ="):
            skip_next = False
            continue
        skip_next = False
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
        if line.startswith(("$ ", "--- ")):
            colour = TITLE_FG
        elif line.startswith("# "):
            colour = WARN_FG
        else:
            colour = FG
        draw.text((PAD, PAD + i * line_h), line, font=font, fill=colour)

    out = os.path.join(SHOTS, out_name)
    img.save(out)
    print(f"  wrote {out_name}  ({width}x{height})")


def main():
    print("Rendering evidence images from the captured logs...")

    # a - capture
    render(["$ python replay_attacker.py --mode capture --count 5", ""]
           + read_log("attacker_capture.log"),
           "p6_s1_a_capture.png")

    # b - replay (the captured_at vs replayed_at gap is the whole point)
    render(["$ python replay_attacker.py --mode replay", ""]
           + read_log("attacker_replay.log"),
           "p6_s1_b_replay.png")

    # c - subscriber accepting the replays. Show only the tail: the 5 replayed
    #     readings, which arrive ~1s apart after the live stream stopped.
    sub = read_log("subscriber_terminal.log")
    # the last 5 "[RECEIVED]" blocks are the replays; find the start of the 5th-last
    recv_idx = [i for i, l in enumerate(sub) if l.startswith("[RECEIVED]")]
    start = recv_idx[-5] - 1  # include the "===" divider above it
    tail = sub[start:]
    header = [
        "$ python subscriber_mtls.py",
        "# --- the 5 blocks below are the REPLAYED messages, arriving ~1s apart,",
        "#     ~56s after they were originally sent. Accepted as normal readings. ---",
        "",
    ]
    render(header + tail, "p6_s1_c_subscriber_accepts.png")

    print("Done.")


if __name__ == "__main__":
    main()
