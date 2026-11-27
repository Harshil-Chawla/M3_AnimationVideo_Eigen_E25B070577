"""Build the two supporting PDFs from the rendered video.

  ../Storyboard.pdf               6-scene storyboard (purpose, visuals, maths, narration, stills)
  ../Script_with_timestamps.pdf   narration to read while recording, with exact start times

Run after build_video.py (it reads build/cues/*.json and grabs stills from the video).
"""
import json
import os
import subprocess
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (Image, PageBreak, Paragraph, SimpleDocTemplate, Spacer, Table,
                                TableStyle)

from config import STUDENT_ID, STUDENT_NAME
from narration import NARRATION, SCENE_ORDER

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
VIDEO = os.path.join(ROOT, "Eigen_Video.mp4")
CUES = os.path.join(HERE, "build", "cues")
STILLS = os.path.join(HERE, "build", "stills")

cues = {s: json.load(open(os.path.join(CUES, s + ".json"))) for s in SCENE_ORDER}
offset, t = {}, 0.0
for s in SCENE_ORDER:
    offset[s] = t
    t += cues[s]["total"]
TOTAL = t


def mmss(x):
    return f"{int(x // 60)}:{x % 60:04.1f}"


def still(scene, k):
    """Frame near the end of cue k of a scene."""
    c = cues[scene]
    ends = c["cues"][1:] + [c["total"]]
    tt = offset[scene] + ends[k] - 0.2
    os.makedirs(STILLS, exist_ok=True)
    out = os.path.join(STILLS, f"{scene}_{k}.jpg")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{tt:.2f}", "-i", VIDEO, "-frames:v", "1",
                    "-vf", "scale=640:-1", "-q:v", "3", out], check=True)
    return out


from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

_D = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DejaVu", _D + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", _D + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-Oblique", _D + "DejaVuSans-Oblique.ttf"))
pdfmetrics.registerFont(TTFont("DejaVu-BoldOblique", _D + "DejaVuSans-BoldOblique.ttf"))
addMapping("DejaVu", 0, 0, "DejaVu")
addMapping("DejaVu", 1, 0, "DejaVu-Bold")
addMapping("DejaVu", 0, 1, "DejaVu-Oblique")
addMapping("DejaVu", 1, 1, "DejaVu-BoldOblique")

ss = getSampleStyleSheet()
for _st in [x for x in ss.byName.values() if hasattr(x, "fontName")]:
    _st.fontName = "DejaVu-Bold" if "Bold" in _st.fontName or _st.name.startswith(("Heading", "Title")) else "DejaVu"
H1 = ParagraphStyle("h1", parent=ss["Title"], fontSize=20, spaceAfter=4)
H2 = ParagraphStyle("h2", parent=ss["Heading2"], fontSize=13, spaceBefore=6, spaceAfter=4)
B = ParagraphStyle("b", parent=ss["BodyText"], fontSize=9.5, leading=12.5)
SM = ParagraphStyle("sm", parent=B, fontSize=8.5, leading=11)

# --------------------------------------------------------------------------------------
# Storyboard
# --------------------------------------------------------------------------------------
BOARD = [
    ("1. Hook / Context", ["S0_Title", "S1_Hook"], [("S0_Title", 0), ("S1_Hook", 2)],
     "Opening frame (title, concept, name, URN) on a chalkboard theme. A fan of 16 vectors, each on its own "
     "faint line through the origin, is transformed by A. Almost all are knocked off their lines (pink); "
     "only the (1, 1) and (1, −2) directions survive. The question: which directions, and by how much?",
     "A = [[4, 1], [2, 3]]. Image of each fan vector is A·v."),
    ("2. Concept Introduction", ["S2_Concept"], [("S2_Concept", 1), ("S2_Concept", 2)],
     "Definition Av = λv with v ≠ 0, labels for eigenvector and eigenvalue. A vector grows along its own line. "
     "Four cards show what λ does: stretch (λ > 1), shrink (0 < λ < 1), flip (λ < 0), squash (λ = 0). "
     "Learning-objective box.",
     "Av = λv, v ≠ 0. λ is a scalar; v keeps its line."),
    ("3. Visual Intuition", ["S3_Intuition"], [("S3_Intuition", 1), ("S3_Intuition", 3)],
     "The whole grid is transformed by A while the yellow (1, 1) line and blue (1, −2) line land on "
     "themselves; (1, 0) is turned to (4, 2). The panel writes each image as a multiple (or not).",
     "A(1,1) = (5,5) = 5(1,1); A(1,−2) = (2,−4) = 2(1,−2); A(1,0) = (4,2). λ₁ = 5, λ₂ = 2."),
    ("4. Worked Example", ["S4_Example"], [("S4_Example", 2), ("S4_Example", 4)],
     "Derivation (A − λI)v = 0 ⇒ det(A − λI) = 0, with an inset grid showing A − 5I squashing the plane "
     "onto a line. Characteristic polynomial factored line by line; then two cards solve for each "
     "eigenvector; a final card checks by substitution.",
     "det[[4−λ, 1],[2, 3−λ]] = (4−λ)(3−λ) − 2 = λ² − 7λ + 10 = (λ−5)(λ−2). "
     "λ=5: −x+y=0 ⇒ v₁=(1,1). λ=2: 2x+y=0 ⇒ v₂=(1,−2)."),
    ("5. Interpretation", ["S5_Meaning"], [("S5_Meaning", 1), ("S5_Meaning", 2)],
     "Trace and determinant checks. Then x = (3, 0) split into eigen-parts on the grid; applying A scales "
     "each part. Repeated application shown on a unit circle: directions of x, Ax, A²x, … swing to 45°. "
     "Finally a 90° rotation turns every vector: no real eigenvectors.",
     "5+2 = 7 = trace, 5·2 = 10 = det. (3,0) = 2v₁ + v₂ ⇒ A(3,0) = 10v₁ + 2v₂ = (12,6). "
     "Aⁿx = 2·5ⁿv₁ + 2ⁿv₂; angles 0°, 26.6°, 37.9°, 42.2°, 43.9° → 45°. det(R − λI) = λ² + 1."),
    ("6. Summary & Credits", ["S6_Summary"], [("S6_Summary", 0), ("S6_Summary", 1)],
     "Closing frame: three numbered takeaways, references, music statement, AI disclosure, student name "
     "and URN.",
     "Av = λv; det(A − λI) = 0 gives λ, (A − λI)v = 0 gives v; along eigenvectors A just scales."),
]


def storyboard():
    doc = SimpleDocTemplate(os.path.join(ROOT, "Storyboard.pdf"), pagesize=landscape(A4),
                            leftMargin=1.4 * cm, rightMargin=1.4 * cm, topMargin=1.2 * cm, bottomMargin=1.2 * cm)
    el = [Paragraph("Storyboard — Eigenvalues & Eigenvectors: the directions a matrix won’t turn", H1),
          Paragraph(f"M3 Animation Video Project · {escape(STUDENT_NAME)} · {escape(STUDENT_ID)} · "
                    f"final length {mmss(TOTAL)} · 1920×1080, 30 fps · made with Manim (Python)", B),
          Spacer(1, 6),
          Paragraph("<b>Learning objective.</b> By the end of this video, the viewer will be able to "
                    "find the eigenvalues and eigenvectors of a 2 × 2 matrix, check them by substitution, and explain "
                    "what they say about the transformation (directions kept, stretch factors, long-term behaviour).", B),
          Spacer(1, 4),
          Paragraph("<b>Colour code (same in every scene, chalkboard theme).</b> Yellow = λ = 5 direction (1, 1) · "
                    "Blue = λ = 2 direction (1, −2) · Pink = vectors that get turned · Orange = determinant / characteristic polynomial.", B),
          Spacer(1, 8)]
    for i, (name, scenes, shots, visual, maths) in enumerate(BOARD):
        start = offset[scenes[0]]
        end = offset[scenes[-1]] + cues[scenes[-1]]["total"]
        narr = " ".join(" ".join(NARRATION[s]) for s in scenes)
        imgs = [Image(still(s, k), width=8.2 * cm, height=8.2 * cm * 9 / 16) for s, k in shots]
        left = [Paragraph(f"<b>{name}</b>  <font color='#666666'>({mmss(start)} – {mmss(end)})</font>", H2),
                Paragraph("<b>Visual plan.</b> " + escape(visual), B), Spacer(1, 3),
                Paragraph("<b>Mathematics.</b> " + escape(maths), B), Spacer(1, 3),
                Paragraph("<b>Narration.</b> <i>" + escape(narr) + "</i>", SM)]
        t = Table([[left, imgs]], colWidths=[15.8 * cm, 9.0 * cm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("BOX", (0, 0), (-1, -1), 0.6, colors.grey),
                               ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                               ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 8)]))
        el.append(t)
        el.append(PageBreak() if i % 2 == 1 and i < len(BOARD) - 1 else Spacer(1, 10))
    el += [Paragraph("References & credits", H2),
           Paragraph("G. Strang, <i>Introduction to Linear Algebra</i>, 5th ed., Wellesley-Cambridge Press, 2016, Ch. 6. "
                     "D. C. Lay, S. R. Lay, J. J. McDonald, <i>Linear Algebra and Its Applications</i>, 6th ed., Pearson, 2021, §5.1–5.2. "
                     "Animation: Manim Community Edition (Python). Music: none. "
                     "AI disclosure: script, storyboard and animation code were drafted with Claude (Anthropic); "
                     "narration recorded by the student; all calculations verified independently (Code/verify_math.py and by hand).", B)]
    doc.build(el)


def script():
    doc = SimpleDocTemplate(os.path.join(ROOT, "Script_with_timestamps.pdf"), pagesize=A4,
                            leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.6 * cm, bottomMargin=1.6 * cm)
    TS = ParagraphStyle("ts", parent=B, fontSize=10.5, leading=15)
    el = [Paragraph("Voice-over script with timestamps", H1),
          Paragraph(f"Video length {mmss(TOTAL)}. Each line starts at the time shown, when its visuals begin. "
                    "Read at a relaxed pace (about 150 words per minute); short pauses after each line are built in. "
                    "Tip: play the video muted while recording so you can follow the animation.", B),
          Spacer(1, 10)]
    names = {"S0_Title": "Opening frame", "S1_Hook": "Scene 1 · Hook", "S2_Concept": "Scene 2 · Concept",
             "S3_Intuition": "Scene 3 · Visual intuition", "S4_Example": "Scene 4 · Worked example",
             "S5_Meaning": "Scene 5 · Interpretation", "S6_Summary": "Scene 6 · Summary & credits"}
    for s in SCENE_ORDER:
        el.append(Paragraph(names[s], H2))
        rows = [[Paragraph(f"<b>{mmss(offset[s] + c)}</b>", TS), Paragraph(escape(txt), TS)]
                for c, txt in zip(cues[s]["cues"], NARRATION[s])]
        t = Table(rows, colWidths=[2.0 * cm, 15.0 * cm])
        t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "TOP"),
                               ("LINEBELOW", (0, 0), (-1, -2), 0.3, colors.lightgrey),
                               ("BOTTOMPADDING", (0, 0), (-1, -1), 5)]))
        el.append(t)
    doc.build(el)


if __name__ == "__main__":
    storyboard()
    script()
    print("total", mmss(TOTAL))
