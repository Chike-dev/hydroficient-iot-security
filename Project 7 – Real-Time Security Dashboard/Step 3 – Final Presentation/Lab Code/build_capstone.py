# -*- coding: utf-8 -*-
"""Build the IoT Security Capstone deck as capstone.pptx AND capstone.pdf
from one content definition. Real data + real screenshots. 16:9."""
import os
from pptx import Presentation
from pptx.util import Inches, Pt, Emu
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import matplotlib.image as mpimg

HERE = os.path.dirname(os.path.abspath(__file__))
STEP = os.path.dirname(HERE)
OUT_PPTX = os.path.join(STEP, "IoT Security Capstone - Chike Okigbo.pptx")
OUT_PDF = os.path.join(STEP, "IoT Security Capstone - Chike Okigbo.pdf")

EXROOT = "C:\\Users\\chike\\Documents\\EXTERN Files"
P6SHOTS = os.path.join(EXROOT, "Project 6 \u2013 Defeating Replay Attacks", "Step 3 \u2013 Attack and Defense Lab", "Screenshots")
P7SHOTS = os.path.join(EXROOT, "Project 7 \u2013 Real-Time Security Dashboard", "Step 1 \u2013 Dashboard Architecture", "Screenshots")
CHART = os.path.join(P6SHOTS, "defense_comparison.png")
IMG_ALERT = os.path.join(P7SHOTS, "p7_s2_attack_alert.jpg")
IMG_STATS = os.path.join(P7SHOTS, "p7_s2_stats_footer.jpg")
IMG_CUSTOM = os.path.join(P7SHOTS, "p7_s2_ai_theme_dashboard.jpg")
P8SHOTS = os.path.join(EXROOT, "Project 8 – AI Anomaly Detection", "Step 1", "Screenshots")
IMG_AI_DASH = os.path.join(P8SHOTS, "p8_s1_dashboard_fullframe.jpg")

# palette
BG = RGBColor(0x0A, 0x14, 0x24); CARD = RGBColor(0x12, 0x20, 0x38)
CYAN = RGBColor(0x39, 0xD3, 0xFF); WHITE = RGBColor(0xF2, 0xF6, 0xFB)
GREY = RGBColor(0xB8, 0xC6, 0xD8); GREEN = RGBColor(0x4C, 0xE0, 0x9B)
ORANGE = RGBColor(0xFF, 0xA5, 0x3C); RED = RGBColor(0xFF, 0x5C, 0x5C)
BG_H = "#0a1424"; CYAN_H = "#39d3ff"; WHITE_H = "#f2f6fb"; GREY_H = "#b8c6d8"; GREEN_H = "#4ce09b"

SLIDES = [
 {"kind":"title","title":"IoT Security Capstone",
  "sub":"Experiment Results, Insights & Recommendations",
  "by":"Chike Okigbo   |   November 8, 2026   |   Hydroficient / The Grand Marina"},

 {"kind":"bullets","n":"01","title":"The Threat: Unprotected IoT Pipelines",
  "sub":"What happens when MQTT messages travel without protection?",
  "bullets":[
   ("Eavesdrop","An insider with broker access reads every sensor reading - learning the topics, format and patterns (reconnaissance)."),
   ("Inject fake data","Forge a message such as a 250 PSI danger reading - showing a crisis that isn't real, or hiding one that is."),
   ("Replay attack","Re-send a real captured message - the \"same reading twice\" that masks a leak or triggers false billing."),
  ],
  "foot":"Plain MQTT has no identity, no integrity, no freshness: any valid-looking JSON is trusted - and these messages control physical water equipment."},

 {"kind":"bullets","n":"02","title":"Defense Architecture: Four Layers",
  "sub":"Each layer catches what the previous one can't.",
  "bullets":[
   ("1. TLS encryption (Project 4)","Encrypts the wire - stops outsiders eavesdropping or tampering in transit."),
   ("2. mTLS mutual auth (Project 5)","Every device proves identity with a certificate - stops unauthorized connections."),
   ("3. HMAC message signing (Project 6)","SHA-256 signature over each message - stops forgery/tampering; an insider can't fake data without the shared secret."),
   ("4. Timestamp + sequence (Project 6)","Freshness window + per-device counter - stops stale and duplicate replays."),
  ],
  "foot":"Remove one and a whole attack class gets through: mTLS trusts insiders, HMAC passes unmodified replays, timestamps miss fast replays, counters miss new-numbered forgeries."},

 {"kind":"bullets","n":"03","title":"Experiment Setup: Three-Phase Attack Simulator",
  "sub":"A controlled test against the live pipeline to verify every defense works.",
  "bullets":[
   ("Pipeline","publisher_defended.py  ->  mTLS broker (:8883)  ->  subscriber_dashboard.py  ->  live web dashboard (localhost:8000)."),
   ("Attacker","A 4th terminal runs attack_simulator.py using valid mTLS certs - the insider-threat case."),
   ("Run","Start broker, defended subscriber, defended publisher; confirm live green data; then launch the simulator."),
   ("Monitor","Phase 1 eavesdrop (8s), Phase 2 inject fake-HMAC 250 PSI, Phase 3 replay a captured message - watching the dashboard and the subscriber's accept/reject counts."),
  ],
  "foot":""},

 {"kind":"table","n":"04","title":"Attack Results: Every Attack Blocked",
  "sub":"Which defense caught each phase - and why it works.",
  "head":["Attack phase","What the attacker tried","Defense that caught it","Why it works"],
  "rows":[
   ["Phase 1: Eavesdrop","Listen to all messages","None (passive)","Can read, but can't act on it"],
   ["Phase 2: Inject","Fake reading with bogus HMAC","HMAC verification","Attacker doesn't know the shared secret"],
   ["Phase 3: Replay","Re-send a captured message","Sequence counter (+ timestamp)","Subscriber tracks the highest seq per device"],
  ],
  "foot":"Result: 0 attacks succeeded   |   100% blocked"},

 {"kind":"image","n":"05","title":"Dashboard: Attack Detected",
  "sub":"Red alerts, shaking zone cards - every attack caught in real time.","img":IMG_ALERT},

 {"kind":"image","n":"Bonus","title":"Security Analysis Chart",
  "sub":"Rejection rate by defense configuration x attack type - only all three reach 100%.","img":CHART},

 {"kind":"image","n":"06","title":"Stats: Attacks Blocked",
  "sub":"The numbers tell the story - every attack rejected, every valid message accepted.","img":IMG_STATS},

 {"kind":"image","n":"07","title":"Custom Dashboard: Making It Mine",
  "sub":"AQUA SHIELD branding, AI-generated green-on-black theme, renamed zones, a custom high-pressure alert.","img":IMG_CUSTOM},

 {"kind":"bullets","n":"08","title":"AI-Powered Anomaly Detection",
  "sub":"Teaching the dashboard to catch what the rules can't - an Isolation Forest scores every message that passes the rules.",
  "bullets":[
   ("Green - Normal","Valid HMAC, fresh timestamp, new sequence, and sensor values the model scores as normal. Clean traffic flows straight through.","#4ce09b"),
   ("Orange - AI Flagged","Passes every rule, but the model flags subtly abnormal readings - high/low pressure, flow surge or drop that the rules can't see.","#ffa53c"),
   ("Red - Blocked","Fails a hard rule - forged HMAC or a replayed sequence. Blocked at the rule layer before the AI ever scores it.","#ff5c5c"),
  ],
  "foot":"Model: Isolation Forest   |   Precision 1.00   |   Recall 0.64   |   F1 0.78    -    chosen over LOF because it scores each MQTT message on its own, in real time."},

 {"kind":"image","n":"09","title":"AI Dashboard: All Three Layers Working",
  "sub":"Green normal traffic, orange AI-flagged anomalies, and red rule-blocked attacks - all live at once.","img":IMG_AI_DASH},

 {"kind":"bullets","n":"10","title":"Key Insights",
  "sub":"What this experiment revealed about IoT security.",
  "bullets":[
   ("No single defense is enough","mTLS stops outsiders but not compromised insiders; HMAC stops forgeries but not replays. The layers only work together."),
   ("The dangerous attacks look legitimate","A replayed real reading and a stale sensor are identical on the wire - defense is about freshness and identity, not \"bad-looking\" data."),
   ("Measurement discipline matters","My first benchmark wrongly showed mTLS \"faster\"; fixing warm-up and console-logging bias gave the true cost: ~+3 ms per connection, ~0 per message."),
   ("Visibility changes everything","The same rejections in a terminal vs. a red dashboard alert is the difference between \"found it in the logs next day\" and \"caught it live.\""),
  ],
  "foot":""},

 {"kind":"bullets","n":"11","title":"Recommendations for The Grand Marina",
  "sub":"What should happen next to secure the IoT infrastructure at scale.",
  "bullets":[
   ("Deploy all three message defenses now","HMAC + timestamp + sequence on every device - already built and tested, under 1 ms per message overhead."),
   ("Add broker ACLs","Limit each certificate to its own topics so one compromised device can't read or publish everywhere."),
   ("Provision and rotate secrets properly","Issue per-device keys/certs from a secrets manager and monitor expiry - don't wait for a rejection to find a stale cert."),
   ("Keep the live dashboard + alerting","Log and alert on rejected messages; a spike means someone is probing. Next step: AI anomaly detection (Project 8)."),
  ],
  "foot":""},

 {"kind":"title","title":"Questions?","sub":"Thank you.",
  "by":"Chike Okigbo   |   IoT Cyber Defense Externship"},
]

# ----------------------------- PPTX -----------------------------
def build_pptx():
    prs = Presentation(); prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    SW, SH = prs.slide_width, prs.slide_height
    def bg(s):
        s.background.fill.solid(); s.background.fill.fore_color.rgb = BG
    def tb(s, l, t, w, h):
        box = s.shapes.add_textbox(l, t, w, h); box.text_frame.word_wrap = True; return box.text_frame
    def run(p, text, size, color, bold=False):
        r = p.add_run(); r.text = text; r.font.size = Pt(size); r.font.color.rgb = color; r.font.bold = bold; r.font.name = "Calibri"; return r
    for sl in SLIDES:
        s = prs.slides.add_slide(blank); bg(s)
        if sl["kind"] == "title":
            tf = tb(s, Inches(1), Inches(2.4), Inches(11.3), Inches(2))
            p = tf.paragraphs[0]; p.alignment = PP_ALIGN.CENTER; run(p, sl["title"], 46, CYAN, True)
            p2 = tf.add_paragraph(); p2.alignment = PP_ALIGN.CENTER; run(p2, sl.get("sub",""), 22, WHITE)
            p3 = tf.add_paragraph(); p3.alignment = PP_ALIGN.CENTER; run(p3, "\n"+sl.get("by",""), 14, GREY)
            continue
        # header
        tf = tb(s, Inches(0.7), Inches(0.5), Inches(12), Inches(1.2))
        p = tf.paragraphs[0]; run(p, sl["n"]+"   ", 20, GREEN, True); run(p, sl["title"], 30, WHITE, True)
        if sl.get("sub"): p2 = tf.add_paragraph(); run(p2, sl["sub"], 15, GREY)
        if sl["kind"] == "bullets":
            body = tb(s, Inches(0.9), Inches(2.0), Inches(11.5), Inches(4.6))
            first = True
            for b in sl["bullets"]:
                head, desc = b[0], b[1]
                hc = RGBColor.from_string(b[2][1:]) if len(b) > 2 else CYAN
                p = body.paragraphs[0] if first else body.add_paragraph(); first = False
                p.space_after = Pt(10)
                run(p, head+":  ", 17, hc, True); run(p, desc, 15, WHITE)
            if sl.get("foot"):
                fp = tb(s, Inches(0.9), Inches(6.7), Inches(11.5), Inches(0.7)).paragraphs[0]
                run(fp, sl["foot"], 13, GREEN, True)
        elif sl["kind"] == "table":
            rows = len(sl["rows"])+1; cols = len(sl["head"])
            gt = s.shapes.add_table(rows, cols, Inches(0.7), Inches(2.1), Inches(12), Inches(3.8)).table
            widths=[Inches(2.4),Inches(3.4),Inches(3.0),Inches(3.2)]
            for i,w in enumerate(widths): gt.columns[i].width=w
            for j,h in enumerate(sl["head"]):
                c=gt.cell(0,j); c.fill.solid(); c.fill.fore_color.rgb=CARD
                pr=c.text_frame.paragraphs[0]; run(pr,h,13,CYAN,True)
            for i,rowv in enumerate(sl["rows"],1):
                for j,val in enumerate(rowv):
                    c=gt.cell(i,j); c.fill.solid(); c.fill.fore_color.rgb=BG
                    pr=c.text_frame.paragraphs[0]; run(pr,val,12,WHITE)
            if sl.get("foot"):
                fp = tb(s, Inches(0.7), Inches(6.3), Inches(12), Inches(0.8)).paragraphs[0]
                fp.alignment=PP_ALIGN.CENTER; run(fp, sl["foot"], 18, GREEN, True)
        elif sl["kind"] == "image":
            img = sl["img"]
            if os.path.exists(img):
                from PIL import Image as PImage
                iw, ih = PImage.open(img).size; ar = iw/ih
                maxw, maxh = Inches(10.6), Inches(4.7)
                w = maxw; h = Emu(int(w/ar))
                if h > maxh: h = maxh; w = Emu(int(h*ar))
                left = Emu(int((SW-w)/2)); top = Inches(2.15)
                s.shapes.add_picture(img, left, top, width=w, height=h)
    prs.save(OUT_PPTX); print("wrote", OUT_PPTX)

# ----------------------------- PDF ------------------------------
def build_pdf():
    with PdfPages(OUT_PDF) as pdf:
        for sl in SLIDES:
            fig = plt.figure(figsize=(13.333, 7.5)); fig.patch.set_facecolor(BG_H)
            ax = fig.add_axes([0,0,1,1]); ax.set_facecolor(BG_H); ax.axis("off")
            ax.set_xlim(0,1); ax.set_ylim(0,1)
            if sl["kind"]=="title":
                ax.text(0.5,0.60,sl["title"],color=CYAN_H,fontsize=40,fontweight="bold",ha="center")
                ax.text(0.5,0.50,sl.get("sub",""),color=WHITE_H,fontsize=20,ha="center")
                ax.text(0.5,0.40,sl.get("by",""),color=GREY_H,fontsize=12,ha="center")
                pdf.savefig(fig,facecolor=BG_H); plt.close(fig); continue
            ax.text(0.05,0.90,sl["n"],color=GREEN_H,fontsize=18,fontweight="bold",va="top")
            ax.text(0.11,0.905,sl["title"],color=WHITE_H,fontsize=26,fontweight="bold",va="top")
            if sl.get("sub"): ax.text(0.05,0.82,sl["sub"],color=GREY_H,fontsize=13,va="top")
            if sl["kind"]=="bullets":
                import textwrap
                y=0.72
                for b in sl["bullets"]:
                    head,desc=b[0],b[1]; hc=b[2] if len(b)>2 else CYAN_H
                    ax.text(0.06,y,head+":",color=hc,fontsize=15,fontweight="bold",va="top")
                    dl=textwrap.wrap(desc,100)
                    for k,ln in enumerate(dl):
                        ax.text(0.06,y-0.045-k*0.035,ln,color=WHITE_H,fontsize=12.5,va="top")
                    y-=0.145 if len(dl)<=1 else 0.145+(len(dl)-1)*0.035
                if sl.get("foot"):
                    fl=textwrap.wrap(sl["foot"],135)
                    for k,ln in enumerate(fl):
                        ax.text(0.06,0.10-k*0.035,ln,color=GREEN_H,fontsize=11.5,fontweight="bold",va="top")
            elif sl["kind"]=="table":
                head=sl["head"]; rows=sl["rows"]
                colx=[0.05,0.26,0.52,0.74]; y0=0.70
                for j,h in enumerate(head): ax.text(colx[j],y0,h,color=CYAN_H,fontsize=12,fontweight="bold",va="top")
                yy=y0-0.08
                for row in rows:
                    for j,val in enumerate(row): ax.text(colx[j],yy,val,color=WHITE_H,fontsize=11,va="top",wrap=True)
                    yy-=0.13
                if sl.get("foot"): ax.text(0.5,0.12,sl["foot"],color=GREEN_H,fontsize=17,fontweight="bold",ha="center")
            elif sl["kind"]=="image" and os.path.exists(sl["img"]):
                im=mpimg.imread(sl["img"]); ih,iw=im.shape[0],im.shape[1]; ar=iw/ih
                iw_f=0.82; ih_f=iw_f*(13.333/7.5)/ar
                if ih_f>0.62: ih_f=0.62; iw_f=ih_f/((13.333/7.5)/ar)
                axi=fig.add_axes([0.5-iw_f/2,0.07,iw_f,ih_f]); axi.axis("off"); axi.imshow(im)
            pdf.savefig(fig,facecolor=BG_H); plt.close(fig)
    print("wrote", OUT_PDF)

if __name__=="__main__":
    build_pptx(); build_pdf()
