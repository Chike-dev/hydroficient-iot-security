"""
3_render_evidence.py - turn the captured terminal output into evidence images

The deliverable asks for a screenshot of each scenario. The runs were captured to
.log files by 2_run_identity_tests.ps1 (Tee-Object), so rather than re-run the
tests to photograph a console, this renders those captured files to PNG in a
terminal style. Every character in the images comes from the .log files in
..\\Screenshots - nothing here types output by hand.

Each scenario image pairs the client-side output with the broker-side lines for
the same run, because for scenarios B, C and D the broker log is where the real
error message appears.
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

# Broker log line ranges (1-based, inclusive) for each individual scenario run.
BROKER_SLICES = {
    "a": (11, 17),
    "b": (18, 23),
    "c": (24, 29),
    "d": (30, 35),
}


def read_log(name):
    with open(os.path.join(SHOTS, name), encoding="utf-8-sig") as f:
        return f.read().rstrip("\n").split("\n")


def broker_lines(key):
    with open(os.path.join(SHOTS, "broker_mtls_8883.log"), encoding="utf-8-sig") as f:
        all_lines = f.read().split("\n")
    start, end = BROKER_SLICES[key]
    return [l.rstrip() for l in all_lines[start - 1:end]]


def render(lines, out_name):
    font = ImageFont.truetype(FONT_PATH, FONT_SIZE)
    probe = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    char_w = probe.textlength("M", font=font)
    line_h = FONT_SIZE + 6

    width = int(max(probe.textlength(l, font=font) for l in lines) + PAD * 2)
    height = line_h * len(lines) + PAD * 2

    img = Image.new("RGB", (width, height), BG)
    draw = ImageDraw.Draw(img)
    for i, line in enumerate(lines):
        # Lines we add as captions start with "$ " or "---"; tint them so the
        # boundary between client output and broker log is obvious.
        colour = TITLE_FG if line.startswith(("$ ", "--- ")) else FG
        draw.text((PAD, PAD + i * line_h), line, font=font, fill=colour)

    out = os.path.join(SHOTS, out_name)
    img.save(out)
    print(f"  wrote {out_name}  ({width}x{height})")
    return char_w


def scenario(key, client_log, out_name, cmd):
    lines = [f"$ python identity_tester.py --mode {cmd}", ""]
    lines += read_log(client_log)
    lines += ["", "--- broker side: mosquitto -c mosquitto_mtls.conf -v ---", ""]
    lines += broker_lines(key)
    render(lines, out_name)


def main():
    print("Rendering evidence images from the captured logs...")

    scenario("a", "scenario_a_correct_cert.log",
             "p5_s4_a_correct_cert.png", "test-correct")
    scenario("b", "scenario_b_no_cert.log",
             "p5_s4_b_no_cert.png", "test-no-cert")
    scenario("c", "scenario_c_wrong_ca.log",
             "p5_s4_c_wrong_ca.png", "test-wrong-ca")
    scenario("d", "scenario_d_expired.log",
             "p5_s4_d_expired.png", "test-expired")

    # The combined run, for the summary worksheet. Only its closing TEST SUMMARY
    # block: the scenario-by-scenario output above it repeats images A-D, and at
    # full length the image is taller than a page, which leaves half-empty pages
    # around it in the deliverable.
    combined = read_log("all_scenarios.log")
    summary_start = next(i for i, l in enumerate(combined) if "TEST SUMMARY" in l)
    render(["$ python identity_tester.py --mode all", "",
            "(scenario output as above)", ""]
           + combined[summary_start - 1:],
           "p5_s4_e_all_scenarios.png")

    # The openssl comparison that separates scenario C from scenario D: the
    # broker reports the same string for both, openssl reports why.
    render(["$ openssl verify -CAfile certs/ca.pem certs/<cert>.pem", ""]
           + read_log("openssl_verify_comparison.log"),
           "p5_s4_f_openssl_verify.png")

    print("Done.")


if __name__ == "__main__":
    main()
