"""Manim scenes for "Eigenvalues and Eigenvectors: the directions a matrix won't turn" (chalkboard theme).

Render one scene:   manim -qh scenes.py S3_Intuition
Render everything:  python build_video.py

Running example
    A = [[4, 1],
         [2, 3]]        det(A - λI) = λ² - 7λ + 10 = (λ - 5)(λ - 2)
    λ1 = 5, v1 = (1, 1)       A v1 = (5, 5)
    λ2 = 2, v2 = (1, -2)      A v2 = (2, -4)
    off-eigen vector (1, 0) -> (4, 2)
    x = (3, 0) = 2 v1 + 1 v2 -> A x = 10 v1 + 2 v2 = (12, 6)

Colour code (same in every scene):
    YELLOW  λ = 5 direction (1, 1)     BLUE  λ = 2 direction (1, -2)
    PINK    vectors that get turned    ORANGE  determinant / characteristic polynomial
"""
import json
import os

import numpy as np
from manim import *

from config import STUDENT_ID, STUDENT_NAME
from timing import TIMINGS

HERE = os.path.dirname(os.path.abspath(__file__))
CUE_DIR = os.path.join(HERE, "build", "cues")

BOARD = "#1F3A2F"
CHALK = "#F3F1E7"
DUST = "#A9B8AE"
E1 = "#F7E37A"      # λ = 5
E2 = "#8FD3F5"      # λ = 2
TURN = "#F4A6C1"
DET = "#F6B26B"
GOOD = "#B6E3A8"
LINE_C = "#3E5C4F"

config.background_color = BOARD
for _cls in (Text, MathTex, Tex, Paragraph, Arrow, Line, DashedLine, Dot):
    _cls.set_default(color=CHALK)

A = np.array([[4.0, 1.0], [2.0, 3.0]])


# --------------------------------------------------------------------------
class Synced:
    """Mixin. Call self.cue(i) right before the visuals for narration segment i."""

    def init_sync(self):
        self.T = TIMINGS[type(self).__name__]
        self.drift = 0.0
        self.cue_times = []

    def cue(self, i):
        target = self.T["segments"][i]["start"] + self.drift
        now = self.renderer.time
        if target - now > 1 / 30:
            self.wait(target - now)
        elif now - target > 0.05:
            self.drift += now - target
        self.cue_times.append(round(self.renderer.time, 2))

    def pause(self, t):
        if t > 1 / 30:
            self.wait(t)

    def slot(self, i):
        return self.T["segments"][i]["dur"]

    def finish(self):
        target = self.T["total"] + self.drift
        now = self.renderer.time
        if target - now > 1 / 30:
            self.wait(target - now)
        os.makedirs(CUE_DIR, exist_ok=True)
        with open(os.path.join(CUE_DIR, type(self).__name__ + ".json"), "w") as f:
            json.dump({"cues": self.cue_times, "total": round(self.renderer.time, 2)}, f)


def on_top(m, z=10):
    m.set_z_index(z)
    return m


def title_bar(text):
    t = Text(text, font_size=40, weight=BOLD).to_edge(UP, buff=0.32)
    line = Line(LEFT * 6.6, RIGHT * 6.6, stroke_width=2.5, color=DUST, stroke_opacity=0.6).next_to(t, DOWN, buff=0.16)
    return on_top(VGroup(t, line))


def frame_box(mob, color=CHALK, buff=0.25):
    r = RoundedRectangle(corner_radius=0.12, width=mob.width + 2 * buff, height=mob.height + 2 * buff,
                         stroke_color=color, stroke_width=2.5, fill_color=BOARD, fill_opacity=1).move_to(mob)
    return VGroup(r, mob)


class Kit:
    def __init__(self, origin=(-3.0, -0.5, 0), unit=0.38, xr=24, yr=16):
        self.O = np.array(origin, dtype=float)
        self.u = unit
        self.xr, self.yr = xr, yr

    def P(self, x, y):
        return self.O + self.u * np.array([x, y, 0.0])

    def grid(self, faint=False):
        g = NumberPlane(x_range=[-self.xr, self.xr, 1], y_range=[-self.yr, self.yr, 1],
                        x_length=2 * self.xr * self.u, y_length=2 * self.yr * self.u,
                        background_line_style={"stroke_color": LINE_C if faint else "#5E8673",
                                               "stroke_width": 1.4, "stroke_opacity": 0.7 if faint else 1},
                        axis_config={"stroke_color": DUST, "stroke_width": 2.5, "stroke_opacity": 0.7 if faint else 1},
                        faded_line_ratio=0)
        return g.shift(self.O - g.c2p(0, 0))

    def vec(self, x, y, color, start=(0, 0), sw=7, tip=0.22):
        return Arrow(self.P(*start), self.P(x, y), buff=0, color=color, stroke_width=sw,
                     max_tip_length_to_length_ratio=0.3, max_stroke_width_to_length_ratio=14, tip_length=tip)

    def line_dir(self, d, color, length=40, **kw):
        d = np.array(d, dtype=float) / np.linalg.norm(d)
        return Line(self.P(*(-length * d)), self.P(*(length * d)), color=color, **kw)

    def apply(self, M, *mobs, **kw):
        return ApplyMatrix(np.array(M, dtype=float), VGroup(*mobs), about_point=self.O, **kw)


def right_panel(left=1.05):
    w = 7.2 - left
    r = Rectangle(width=w, height=8.2, fill_color=BOARD, fill_opacity=1, stroke_width=0).move_to([left + w / 2, 0, 0])
    edge = Line([left, -4.1, 0], [left, 3.0, 0], stroke_color=DUST, stroke_width=2, stroke_opacity=0.5)
    return on_top(VGroup(r, edge), 5)


def top_strip():
    return on_top(Rectangle(width=14.4, height=1.15, fill_color=BOARD, fill_opacity=1, stroke_width=0).to_edge(UP, buff=0), 5)


PX = 1.45


def ptex(tex, y, fs=40, color=CHALK):
    return on_top(MathTex(tex, font_size=fs, color=color).move_to([PX, y, 0], aligned_edge=LEFT))


def pword(s, y, fs=28, color=CHALK, **kw):
    return on_top(Text(s, font_size=fs, color=color, **kw).move_to([PX, y, 0], aligned_edge=LEFT))


A_TEX = r"A = \begin{bmatrix}4 & 1\\ 2 & 3\end{bmatrix}"


# ==========================================================================
# Scene 0 - Opening frame
# ==========================================================================
class S0_Title(Synced, Scene):
    def construct(self):
        self.init_sync()
        self.cue(0)
        title = Text("Eigenvalues & Eigenvectors", font_size=60, weight=BOLD)
        sub = Text("The directions a matrix won't turn", font_size=36, color=DUST)
        top = VGroup(title, sub).arrange(DOWN, buff=0.3).to_edge(UP, buff=0.7)
        eq = MathTex(r"A\mathbf{v} = \lambda\mathbf{v}", font_size=90)
        eq[0][1].set_color(E1)
        eq[0][4].set_color(E1)
        eq[0][3].set_color(DET)
        eq.move_to([0, -0.35, 0])
        info = VGroup(Text("M3 · Linear Algebra and Calculus · Animation Video Project", font_size=26, color=DUST),
                      Text(f"{STUDENT_NAME}   |   {STUDENT_ID}", font_size=34, color=E1)).arrange(DOWN, buff=0.22)
        info.to_edge(DOWN, buff=0.5)
        self.play(Write(title), run_time=1.6)
        self.play(FadeIn(sub, shift=UP * 0.2), run_time=0.8)
        self.play(Write(eq), run_time=1.4)
        self.play(FadeIn(info), run_time=0.8)
        self.play(Circumscribe(eq, color=E1), run_time=1.5)
        self.finish()


# ==========================================================================
# Scene 1 - Hook: a fan of vectors; most turn, two directions survive
# ==========================================================================
class S1_Hook(Synced, Scene):
    def construct(self):
        self.init_sync()
        k = Kit(origin=(0, -0.45, 0), unit=0.62)
        g = k.grid(faint=True)
        self.add(g, top_strip(), title_bar("Which vectors keep their direction?"))
        mat = on_top(MathTex(A_TEX, font_size=46)).to_corner(UR, buff=0.4).shift(DOWN * 0.95)
        mb = on_top(SurroundingRectangle(mat, color=DUST, buff=0.2, fill_color=BOARD, fill_opacity=1, corner_radius=0.1))
        e1d, e2d = np.array([1, 1]) / np.sqrt(2), np.array([1, -2]) / np.sqrt(5)
        dirs = [np.array([np.cos(t), np.sin(t)]) for t in np.deg2rad([0, 20, 70, 95, 140, 160, 180, 200, 250, 275, 320, 340])]
        eig = [e1d, -e1d, e2d, -e2d]
        all_dirs = [(d, False) for d in dirs] + [(d, True) for d in eig]
        lines, arrows, targets = VGroup(), VGroup(), []
        for d, is_e in all_dirs:
            lines.add(k.line_dir(d, DUST, length=12, stroke_width=1.2, stroke_opacity=0.45))
            col = (E1 if abs(abs(d @ e1d) - 1) < 1e-9 else E2) if is_e else CHALK
            arrows.add(k.vec(*(1.6 * d), col, sw=5, tip=0.18))
            targets.append((A @ (1.6 * d), is_e, col))
        # --- cue 0
        self.cue(0)
        self.play(FadeIn(mb), Write(mat), run_time=1.0)
        self.play(LaggedStart(*[Create(l) for l in lines], lag_ratio=0.05), run_time=1.5)
        self.play(LaggedStart(*[GrowArrow(a) for a in arrows], lag_ratio=0.05), run_time=1.5)
        # --- cue 1: apply A
        self.cue(1)
        anims = []
        for a, (t, is_e, col) in zip(arrows, targets):
            anims.append(Transform(a, k.vec(*t, col if is_e else TURN, sw=5, tip=0.2)))
        self.play(*anims, run_time=3.0)
        off = on_top(Text("knocked off their lines", font_size=30, color=TURN, weight=BOLD)).to_corner(DL, buff=0.45)
        self.play(FadeIn(off), run_time=0.6)
        # --- cue 2: the survivors
        self.cue(2)
        surv = VGroup(k.line_dir((1, 1), E1, length=12, stroke_width=4), k.line_dir((1, -2), E2, length=12, stroke_width=4))
        self.play(*[a.animate.set_opacity(0.25) for a, (_, is_e, _) in zip(arrows, targets) if not is_e],
                  lines.animate.set_opacity(0.15), Create(surv), run_time=1.5)
        q = on_top(Text("these two directions survive", font_size=30, color=E1, weight=BOLD)).to_corner(DR, buff=0.45)
        self.play(FadeIn(q), FadeOut(off), run_time=0.7)
        self.pause(self.slot(2) * 0.55 - 2.2)
        big = MathTex(r"\text{eigenvectors}\ \ \&\ \ \text{eigenvalues}", font_size=48, color=E1)
        big = on_top(frame_box(big, E1)).to_edge(DOWN, buff=1.1)
        self.play(FadeIn(big, shift=UP * 0.2), run_time=0.8)
        self.finish()


# ==========================================================================
# Scene 2 - Concept: definition and meaning of λ
# ==========================================================================
class S2_Concept(Synced, Scene):
    def construct(self):
        self.init_sync()
        self.add(title_bar("The definition"))
        # --- cue 0
        self.cue(0)
        dfn = MathTex(r"A\mathbf{v} = \lambda\mathbf{v}", r",\qquad \mathbf{v} \neq \mathbf{0}", font_size=64)
        dfn[0][1].set_color(E1)
        dfn[0][4].set_color(E1)
        dfn[0][3].set_color(DET)
        dfn.move_to([0, 1.6, 0])
        lab_v = Text("v: eigenvector", font_size=30, color=E1)
        lab_l = Text("λ: eigenvalue (a number)", font_size=30, color=DET)
        labs = VGroup(lab_v, lab_l).arrange(RIGHT, buff=1.2).next_to(dfn, DOWN, buff=0.45)
        self.play(Write(dfn), run_time=1.8)
        self.play(FadeIn(labs, shift=UP * 0.15), run_time=0.9)
        # --- cue 1: same line, only scaled
        self.cue(1)
        k = Kit(origin=(-3.0, -1.9, 0), unit=0.55, xr=6, yr=2)
        sline = k.line_dir((2, 1), DUST, length=6, stroke_width=2, stroke_opacity=0.6)
        v = k.vec(2, 1, E1)
        lv = MathTex(r"\mathbf{v}", font_size=40, color=E1).next_to(v.get_end(), UP, buff=0.1)
        self.play(Create(sline), GrowArrow(v), Write(lv), run_time=1.2)
        av = k.vec(5, 2.5, E1)
        lav = MathTex(r"A\mathbf{v} = \lambda\mathbf{v}", font_size=40, color=E1).next_to(k.P(5, 2.5), UP, buff=0.1)
        self.play(Transform(v, av), Transform(lv, lav), run_time=1.5)
        same = Text("same line, only scaled", font_size=30, color=GOOD).move_to([3.6, -1.2, 0])
        self.play(FadeIn(same), run_time=0.6)
        # --- cue 2: meaning of λ
        self.cue(2)
        self.play(FadeOut(VGroup(sline, v, lv, same)), run_time=0.5)
        cases = [(r"\lambda > 1", "stretch", 2.0), (r"0 < \lambda < 1", "shrink", 0.5),
                 (r"\lambda < 0", "flip", -1.0), (r"\lambda = 0", "squash to 0", 0.0)]
        cards = VGroup()
        for tex, word, lam in cases:
            kk = Kit(origin=(0, 0, 0), unit=0.5, xr=2, yr=1)
            base = Line(kk.P(-2.2, 0), kk.P(2.2, 0), color=DUST, stroke_width=1.5, stroke_opacity=0.5)
            ghost = kk.vec(1.2, 0, DUST, sw=4, tip=0.16).set_opacity(0.4)
            new = kk.vec(1.2 * lam, 0, E1, sw=6, tip=0.18) if lam != 0 else Dot(kk.P(0, 0), color=E1, radius=0.08)
            body = VGroup(MathTex(tex, font_size=40, color=DET), VGroup(base, ghost, new), Text(word, font_size=26, color=CHALK))
            body.arrange(DOWN, buff=0.3)
            cards.add(frame_box(body, DUST, buff=0.22))
        cards.arrange(RIGHT, buff=0.35).move_to([0, -1.6, 0])
        if cards.width > 13.2:
            cards.scale_to_fit_width(13.2)
        per = (self.slot(2) - 0.6) / 4
        for c in cards:
            self.play(FadeIn(c, shift=UP * 0.2), run_time=0.6)
            self.pause(per - 0.6)
        # --- cue 3: learning objective
        self.cue(3)
        txt = Paragraph("Learning objective: find the eigenvalues and eigenvectors of a 2 × 2 matrix,",
                        "check them by substitution, and explain what they say about the transformation.",
                        font_size=27, alignment="center", line_spacing=0.9)
        if txt.width > 12.4:
            txt.scale_to_fit_width(12.4)
        obj = on_top(frame_box(txt, GOOD, buff=0.25)).move_to([0, -1.6, 0])
        self.play(FadeOut(cards), run_time=0.4)
        self.play(FadeIn(obj, shift=UP * 0.2), run_time=1.0)
        self.finish()


# ==========================================================================
# Scene 3 - Visual intuition: the grid transforms, the eigen-lines stay put
# ==========================================================================
class S3_Intuition(Synced, Scene):
    def construct(self):
        self.init_sync()
        k = Kit(origin=(-3.4, -0.9, 0), unit=0.38)
        faint, g = k.grid(faint=True), k.grid()
        self.add(faint, g, right_panel(), top_strip(), title_bar("Watching A act on the plane"))
        mat = ptex(A_TEX, 1.85, 44)
        self.add(mat)
        l1 = k.line_dir((1, 1), E1, stroke_width=4)
        l2 = k.line_dir((1, -2), E2, stroke_width=4)
        v1, v2, w = k.vec(1, 1, E1), k.vec(1, -2, E2), k.vec(1, 0, TURN)
        # --- cue 0
        self.cue(0)
        self.play(Create(l1), Create(l2), run_time=1.4)
        self.play(GrowArrow(v1), GrowArrow(v2), run_time=1.0)
        t1 = ptex(r"\text{line along } (1,\,1)", 0.75, 36, E1)
        t2 = ptex(r"\text{line along } (1,\,-2)", 0.15, 36, E2)
        self.play(FadeIn(t1), FadeIn(t2), run_time=0.8)
        # --- cue 1: apply A
        self.cue(1)
        self.play(GrowArrow(w), run_time=0.5)
        wl = k.line_dir((1, 0), TURN, stroke_width=2, stroke_opacity=0.6)
        self.add(wl)
        self.play(k.apply(A, g, l1, l2),
                  Transform(v1, k.vec(5, 5, E1)), Transform(v2, k.vec(2, -4, E2)), Transform(w, k.vec(4, 2, TURN)),
                  run_time=4.0)
        stay = pword("both lines land\non themselves", -0.75, 26, GOOD, weight=BOLD)
        self.play(FadeIn(stay), Indicate(l1, color=E1, scale_factor=1.0), Indicate(l2, color=E2, scale_factor=1.0), run_time=1.2)
        # --- cue 2: the numbers
        self.cue(2)
        r1 = ptex(r"A\begin{bmatrix}1\\1\end{bmatrix} = \begin{bmatrix}5\\5\end{bmatrix} = 5\begin{bmatrix}1\\1\end{bmatrix}", -1.4, 34, E1)
        r2 = ptex(r"A\begin{bmatrix}1\\-2\end{bmatrix} = \begin{bmatrix}2\\-4\end{bmatrix} = 2\begin{bmatrix}1\\-2\end{bmatrix}", -2.45, 34, E2)
        r3 = ptex(r"A\begin{bmatrix}1\\0\end{bmatrix} = \begin{bmatrix}4\\2\end{bmatrix}\ \text{turned}", -3.4, 32, TURN)
        self.play(FadeOut(VGroup(t1, t2)), stay.animate.move_to([PX, 0.7, 0], aligned_edge=LEFT), run_time=0.5)
        r1.move_to([PX, -0.2, 0], aligned_edge=LEFT)
        r2.move_to([PX, -1.35, 0], aligned_edge=LEFT)
        r3.move_to([PX, -2.5, 0], aligned_edge=LEFT)
        for r, vv in ((r1, v1), (r2, v2), (r3, w)):
            self.play(Write(r), Indicate(vv, scale_factor=1.1), run_time=1.6)
            self.pause(self.slot(2) / 3 - 1.8)
        # --- cue 3
        self.cue(3)
        lam = on_top(frame_box(MathTex(r"\lambda_1 = 5,\quad \lambda_2 = 2", font_size=42, color=DET), DET, buff=0.2))
        lam.move_to([4.1, -3.45, 0])
        self.play(FadeOut(r3), run_time=0.3)
        self.play(FadeIn(lam, shift=UP * 0.2), run_time=0.8)
        self.finish()


# ==========================================================================
# Scene 4 - Worked example: characteristic equation, eigenvectors, check
# ==========================================================================
class S4_Example(Synced, Scene):
    def construct(self):
        self.init_sync()
        self.add(title_bar("Finding them: det(A − λI) = 0"))
        x0 = -6.5
        # --- cue 0
        self.cue(0)
        l0 = MathTex(r"A\mathbf{v} = \lambda\mathbf{v}", r"\ \Longrightarrow\ ", r"(A - \lambda I)\,\mathbf{v} = \mathbf{0}",
                     font_size=42).move_to([x0, 2.0, 0], aligned_edge=LEFT)
        l0[2].set_color(DET)
        self.play(Write(l0[0]), run_time=1.0)
        self.play(Write(l0[1]), Write(l0[2]), run_time=1.6)
        # --- cue 1: why det = 0 (inset shows A - 5I squashing the plane)
        self.cue(1)
        l1 = MathTex(r"\mathbf{v} \neq \mathbf{0}\ \Longrightarrow\ \det(A - \lambda I) = 0", font_size=42, color=DET)
        l1.move_to([x0, 1.05, 0], aligned_edge=LEFT)
        self.play(Write(l1), run_time=1.4)
        ik = Kit(origin=(5.2, 0.4, 0), unit=0.3, xr=4, yr=4)
        ig = ik.grid()
        clip = Square(2.4, stroke_color=DUST, stroke_width=2).move_to(ik.O)
        cap = MathTex(r"A - 5I\ \text{squashes the plane}", font_size=28, color=DET).next_to(clip, DOWN, buff=0.15)
        mask = VGroup(
            Rectangle(width=1.4, height=8.4, fill_color=BOARD, fill_opacity=1, stroke_width=0).next_to(clip, LEFT, buff=0),
            Rectangle(width=4, height=8.4, fill_color=BOARD, fill_opacity=1, stroke_width=0).next_to(clip, RIGHT, buff=0),
            Rectangle(width=2.7, height=4, fill_color=BOARD, fill_opacity=1, stroke_width=0).next_to(clip, UP, buff=0),
            Rectangle(width=2.7, height=4, fill_color=BOARD, fill_opacity=1, stroke_width=0).next_to(clip, DOWN, buff=0),
        )
        on_top(mask, 6)
        on_top(clip, 7)
        on_top(cap, 7)
        self.add(mask)
        self.play(FadeIn(ig), Create(clip), FadeIn(cap), run_time=0.8)
        self.play(ik.apply([[-1, 1], [2, -2]], ig), run_time=2.2)
        # --- cue 2: characteristic polynomial
        self.cue(2)
        self.play(FadeOut(VGroup(ig, clip, cap)), FadeOut(mask), run_time=0.4)
        d1 = MathTex(r"\det\begin{bmatrix}4-\lambda & 1\\ 2 & 3-\lambda\end{bmatrix}", r"= (4-\lambda)(3-\lambda) - 2",
                     font_size=42).move_to([x0, -0.15, 0], aligned_edge=LEFT)
        d2 = MathTex(r"= \lambda^2 - 7\lambda + 10", font_size=42).move_to([x0 + 3.15, -1.2, 0], aligned_edge=LEFT)
        d3 = MathTex(r"= (\lambda - 5)(\lambda - 2)", font_size=42).move_to([x0 + 3.15, -2.05, 0], aligned_edge=LEFT)
        lam = MathTex(r"\lambda_1 = 5", r",\quad", r"\lambda_2 = 2", font_size=48)
        lam[0].set_color(E1)
        lam[2].set_color(E2)
        lamb = frame_box(lam, DET, buff=0.2).move_to([x0 + 3.15, -3.15, 0], aligned_edge=LEFT)
        self.play(Write(d1), run_time=2.2)
        self.play(Write(d2), run_time=1.2)
        self.play(Write(d3), run_time=1.2)
        self.play(FadeIn(lamb, shift=UP * 0.2), run_time=0.8)
        # --- cue 3: eigenvectors
        self.cue(3)
        self.play(FadeOut(VGroup(l0, l1, d1, d2, d3)), lamb.animate.move_to([0, 1.95, 0]), run_time=0.8)
        c1 = VGroup(MathTex(r"\lambda = 5", font_size=40, color=E1),
                    MathTex(r"A - 5I = \begin{bmatrix}-1 & 1\\ 2 & -2\end{bmatrix}", font_size=34),
                    MathTex(r"-x + y = 0 \Rightarrow y = x", font_size=34),
                    MathTex(r"\mathbf{v}_1 = \begin{bmatrix}1\\1\end{bmatrix}", font_size=40, color=E1)).arrange(DOWN, buff=0.22)
        c2 = VGroup(MathTex(r"\lambda = 2", font_size=40, color=E2),
                    MathTex(r"A - 2I = \begin{bmatrix}2 & 1\\ 2 & 1\end{bmatrix}", font_size=34),
                    MathTex(r"2x + y = 0 \Rightarrow y = -2x", font_size=34),
                    MathTex(r"\mathbf{v}_2 = \begin{bmatrix}1\\-2\end{bmatrix}", font_size=40, color=E2)).arrange(DOWN, buff=0.22)
        b1, b2 = frame_box(c1, E1, buff=0.3), frame_box(c2, E2, buff=0.3)
        VGroup(b1, b2).arrange(RIGHT, buff=0.8, aligned_edge=UP).move_to([0, -0.6, 0])
        half = self.slot(3) / 2
        self.play(Create(b1[0]), run_time=0.4)
        for m in c1:
            self.play(Write(m), run_time=0.7)
        self.pause(half - 3.2)
        self.play(Create(b2[0]), run_time=0.4)
        for m in c2:
            self.play(Write(m), run_time=0.7)
        # --- cue 4: check by substitution
        self.cue(4)
        chk = MathTex(r"A\begin{bmatrix}1\\1\end{bmatrix} = \begin{bmatrix}5\\5\end{bmatrix}\ \checkmark", r"\qquad",
                      r"A\begin{bmatrix}1\\-2\end{bmatrix} = \begin{bmatrix}2\\-4\end{bmatrix}\ \checkmark", font_size=38)
        chk[0].set_color(E1)
        chk[2].set_color(E2)
        chkb = on_top(frame_box(chk, GOOD, buff=0.2)).to_edge(DOWN, buff=0.15)
        self.play(VGroup(b1, b2).animate.shift(UP * 0.85), FadeOut(lamb), run_time=0.5)
        self.play(FadeIn(chkb, shift=UP * 0.2), run_time=1.2)
        self.finish()


# ==========================================================================
# Scene 5 - Interpretation: trace/det, eigen-coordinates, powers, rotation
# ==========================================================================
class S5_Meaning(Synced, Scene):
    def construct(self):
        self.init_sync()
        head = title_bar("What eigenvalues tell us")
        self.add(head)
        # --- cue 0: trace and determinant
        self.cue(0)
        tr = MathTex(r"\lambda_1 + \lambda_2 = 5 + 2 = 7 = 4 + 3 = \operatorname{trace} A", font_size=46)
        dt = MathTex(r"\lambda_1 \lambda_2 = 5 \cdot 2 = 10 = 12 - 2 = \det A", font_size=46, color=DET)
        VGroup(tr, dt).arrange(DOWN, buff=0.6).move_to([0, 0.3, 0])
        self.play(Write(tr), run_time=2.0)
        self.play(Write(dt), run_time=2.0)
        # --- cue 1: eigen-coordinates
        self.cue(1)
        self.play(FadeOut(VGroup(tr, dt)), run_time=0.4)
        k = Kit(origin=(-5.0, -1.4, 0), unit=0.3)
        g = k.grid()
        self.add(g, right_panel(), top_strip(), head)
        self.remove(head)
        self.add(head)
        l1 = k.line_dir((1, 1), E1, stroke_width=2.5, stroke_opacity=0.7)
        l2 = k.line_dir((1, -2), E2, stroke_width=2.5, stroke_opacity=0.7)
        x = k.vec(3, 0, TURN)
        a1 = k.vec(2, 2, E1)
        a2 = k.vec(3, 0, E2, start=(2, 2))
        self.play(FadeIn(l1), FadeIn(l2), GrowArrow(x), run_time=0.8)
        e1 = ptex(r"\begin{bmatrix}3\\0\end{bmatrix} = 2\begin{bmatrix}1\\1\end{bmatrix} + 1\begin{bmatrix}1\\-2\end{bmatrix}", 1.7, 36)
        self.play(Write(e1), GrowArrow(a1), run_time=1.4)
        self.play(GrowArrow(a2), run_time=0.7)
        e2 = ptex(r"A\begin{bmatrix}3\\0\end{bmatrix} = 2\cdot 5\begin{bmatrix}1\\1\end{bmatrix} + 1\cdot 2\begin{bmatrix}1\\-2\end{bmatrix}", 0.35, 34)
        e3 = ptex(r"= \begin{bmatrix}10\\10\end{bmatrix} + \begin{bmatrix}2\\-4\end{bmatrix} = \begin{bmatrix}12\\6\end{bmatrix}", -1.0, 36, GOOD)
        self.play(Write(e2), run_time=1.6)
        self.play(Transform(a1, k.vec(10, 10, E1)), Transform(a2, k.vec(12, 6, E2, start=(10, 10))),
                  Transform(x, k.vec(12, 6, TURN)), run_time=2.0)
        self.play(Write(e3), run_time=1.4)
        # --- cue 2: repeated application -> dominant direction
        self.cue(2)
        self.play(FadeOut(VGroup(g, l1, l2, x, a1, a2, e1, e2, e3)), run_time=0.6)
        ck = Kit(origin=(-3.2, -1.0, 0), unit=2.2, xr=2, yr=2)
        circ = Circle(radius=2.2, color=DUST, stroke_width=1.5, stroke_opacity=0.5).move_to(ck.O)
        dom = ck.line_dir((1, 1), E1, length=1.35, stroke_width=3)
        axes_ = VGroup(Line(ck.P(-1.2, 0), ck.P(1.2, 0), color=DUST, stroke_width=1.5),
                       Line(ck.P(0, -1.2), ck.P(0, 1.2), color=DUST, stroke_width=1.5))
        self.play(Create(circ), FadeIn(axes_), Create(dom), run_time=0.8)
        pts = [(3, 0), (12, 6), (54, 42), (258, 234), (1266, 1218)]
        lbl = [r"\mathbf{x}", r"A\mathbf{x}", r"A^2\mathbf{x}", r"A^3\mathbf{x}", r"A^4\mathbf{x}"]
        angs = [0.0, 26.6, 37.9, 42.2, 43.9]
        rows = VGroup()
        arrs = VGroup()
        for n, ((px, py), lb, ang) in enumerate(zip(pts, lbl, angs)):
            d = np.array([px, py], dtype=float)
            d /= np.linalg.norm(d)
            op = 0.35 + 0.65 * n / 4
            arrs.add(ck.vec(*d, TURN, sw=5, tip=0.2).set_opacity(op))
            rows.add(MathTex(lb + rf"\ \ \text{{at}}\ {ang:.1f}^\circ", font_size=34, color=TURN))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([PX, 0.9, 0], aligned_edge=LEFT)
        on_top(rows)
        per = (self.slot(2) - 4.0) / 5
        for a, r in zip(arrs, rows):
            self.play(GrowArrow(a), FadeIn(r), run_time=0.6)
            self.pause(per - 0.6)
        lim = ptex(r"\to 45^\circ:\ \text{the } \lambda = 5 \text{ direction}", -1.5, 34, E1)
        why = ptex(r"A^n\mathbf{x} = 2\cdot 5^n\,\mathbf{v}_1 + 2^n\,\mathbf{v}_2", -2.45, 36)
        self.play(Write(lim), run_time=1.0)
        self.play(Write(why), run_time=1.4)
        # --- cue 3: rotation has no real eigenvectors
        self.cue(3)
        self.play(FadeOut(VGroup(circ, dom, axes_, arrs, rows, lim, why)), run_time=0.5)
        rk = Kit(origin=(-3.2, -0.9, 0), unit=0.5, xr=8, yr=8)
        rg = rk.grid()
        angs_r = np.deg2rad([0, 35, 115])
        cols_r = [TURN, E2, E1]
        fan = VGroup(*[rk.vec(*(2.4 * np.array([np.cos(t), np.sin(t)])), c, sw=6, tip=0.2) for t, c in zip(angs_r, cols_r)])
        flines = VGroup(*[rk.line_dir((np.cos(t), np.sin(t)), c, length=7, stroke_width=2, stroke_opacity=0.55)
                          for t, c in zip(angs_r, cols_r)])
        self.add(rg)
        self.bring_to_back(rg)
        self.play(FadeIn(rg), Create(flines), LaggedStart(*[GrowArrow(f) for f in fan], lag_ratio=0.2), run_time=1.2)
        rot = ptex(r"R = \begin{bmatrix}0 & -1\\ 1 & 0\end{bmatrix}", 1.5, 40)
        self.play(Write(rot), run_time=0.8)
        self.play(Rotate(fan, angle=PI / 2, about_point=rk.O), run_time=2.2)
        ce = ptex(r"\det(R - \lambda I) = \lambda^2 + 1", 0.1, 36, DET)
        nr = pword("no real eigenvalues:\nevery vector turns", -1.2, 28, TURN, weight=BOLD)
        self.play(Write(ce), FadeIn(nr), run_time=1.2)
        self.finish()


# ==========================================================================
# Scene 6 - Summary & credits (closing frame)
# ==========================================================================
class S6_Summary(Synced, Scene):
    def construct(self):
        self.init_sync()
        head = title_bar("Summary")
        self.add(head)
        items = [
            ("1", "An eigenvector keeps its line: Av = λv; the eigenvalue λ is its stretch factor.", E1),
            ("2", "Eigenvalues solve det(A − λI) = 0; each eigenvector solves (A − λI)v = 0.", DET),
            ("3", "Along eigenvectors A just scales, which explains its long-term behaviour.", E2),
        ]
        rows = VGroup()
        for n, s, c in items:
            badge = VGroup(Circle(0.28, color=c, stroke_width=3), Text(n, font_size=28, color=c, weight=BOLD))
            rows.add(VGroup(badge, Text(s, font_size=26)).arrange(RIGHT, buff=0.35))
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.32).next_to(head, DOWN, buff=0.4)
        if rows.width > 13.0:
            rows.scale_to_fit_width(13.0)
        rows.set_x(0)
        # --- cue 0
        self.cue(0)
        per = (self.slot(0) - 0.8) / 3
        for r in rows:
            self.play(FadeIn(r, shift=RIGHT * 0.2), run_time=0.8)
            self.pause(per - 0.8)
        # --- cue 1: credits
        self.cue(1)
        sep = Line(LEFT * 6.6, RIGHT * 6.6, stroke_width=1.5, color=DUST, stroke_opacity=0.6).next_to(rows, DOWN, buff=0.4)
        cred = VGroup(
            Text("References", font_size=26, weight=BOLD, color=DUST),
            Text("G. Strang, Introduction to Linear Algebra, 5th ed., Wellesley-Cambridge Press, 2016 (Ch. 6).", font_size=20),
            Text("D. C. Lay, S. R. Lay, J. J. McDonald, Linear Algebra and Its Applications, 6th ed., Pearson, 2021 (§5.1–5.2).", font_size=20),
            Text("Tools: Manim Community Edition (Python) for all animation.   Music: none.", font_size=20),
            Text("AI disclosure: script, storyboard and animation code drafted with Claude (Anthropic);", font_size=20, color=DET),
            Text("narration recorded by the student; all calculations checked independently.", font_size=20, color=DET),
            Text(f"{STUDENT_NAME}   |   {STUDENT_ID}", font_size=26, color=E1, weight=BOLD),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.15).next_to(sep, DOWN, buff=0.3).align_to(rows, LEFT)
        cred[-1].shift(DOWN * 0.12)
        if cred.width > 13.0:
            cred.scale_to_fit_width(13.0).align_to(rows, LEFT)
        self.play(Create(sep), FadeIn(cred, shift=UP * 0.2), run_time=1.2)
        self.finish()
