# Eigenvalues & Eigenvectors: the directions a matrix won't turn — M3 Animation Video

**Concept:** Eigenvalues and eigenvectors (Linear Algebra topic bank)
**Student:** Harshil Chawla · URN E25B070577
**Video:** `Eigen_Video.mp4` (1920×1080, 16:9, 30 fps, about 5 minutes, chalkboard theme)

**Learning objective:** By the end of this video, the viewer will be able to find the eigenvalues and
eigenvectors of a 2 × 2 matrix, check them by substitution, and explain what they say about the
transformation (which directions are kept, the stretch factors, and long-term behaviour).

## Repository contents

| Path | What it is |
|---|---|
| `Eigen_Video.mp4` | Final video |
| `Storyboard.pdf` | 6-scene storyboard: purpose, visual plan, maths, narration and stills for each scene |
| `Script_with_timestamps.pdf` | Voice-over script with the exact time each line starts |
| `Code/scenes.py` | All Manim scenes (one class per scene) |
| `Code/narration.py` | Narration script, split into cues |
| `Code/timing.py` | Gives each cue a time slot so the visuals line up with the narration |
| `Code/config.py` | Name and URN shown on the opening and closing frames |
| `Code/build_video.py` | Renders every scene at 1080p and joins them into the MP4 |
| `Code/make_docs.py` | Builds `Storyboard.pdf` and `Script_with_timestamps.pdf` from the render |
| `Code/verify_math.py` | Checks every number shown in the video |
| `Code/requirements.txt` | Python packages |

## The example used

```
A = | 4  1 |        det(A − λI) = (4 − λ)(3 − λ) − 2 = λ² − 7λ + 10 = (λ − 5)(λ − 2)
    | 2  3 |

λ1 = 5:  A − 5I = [[-1, 1], [2, -2]]  →  −x + y = 0  →  v1 = (1, 1),    A v1 = (5, 5)
λ2 = 2:  A − 2I = [[ 2, 1], [2,  1]]  →  2x + y = 0  →  v2 = (1, −2),   A v2 = (2, −4)
not an eigenvector: A(1, 0) = (4, 2)

trace A = 7 = 5 + 2        det A = 10 = 5 · 2
(3, 0) = 2 v1 + v2   →   A(3, 0) = 10 v1 + 2 v2 = (12, 6)
Aⁿ(3, 0) = 2·5ⁿ v1 + 2ⁿ v2 → its direction tends to (1, 1): angles 0°, 26.6°, 37.9°, 42.2°, 43.9° → 45°
Rotation by 90°: det(R − λI) = λ² + 1, so there are no real eigenvalues
```

## Video structure

| # | Scene (class) | Purpose |
|---|---|---|
| — | `S0_Title` | Opening frame: title, concept, name, URN |
| 1 | `S1_Hook` | A fan of vectors transformed by A: most turn, two directions survive |
| 2 | `S2_Concept` | Av = λv, v ≠ 0; what λ > 1, 0 < λ < 1, λ < 0 and λ = 0 do; learning objective |
| 3 | `S3_Intuition` | The grid transforms while the two eigen-lines land on themselves |
| 4 | `S4_Example` | det(A − λI) = 0 (with a "squash" inset), factorisation, eigenvectors, check by substitution |
| 5 | `S5_Meaning` | trace and det checks, eigen-coordinates, repeated application → dominant direction, rotation |
| 6 | `S6_Summary` | Closing frame: 3 takeaways, references, music statement, AI disclosure |

Colour code (chalkboard theme): **yellow** λ = 5 direction (1, 1) · **blue** λ = 2 direction (1, −2) ·
**pink** vectors that get turned · **orange** determinant / characteristic polynomial.

## How to rebuild

```bash
cd Code
pip install -r requirements.txt     # also needs LaTeX (texlive) + dvisvgm and ffmpeg
python verify_math.py               # all checks should pass
python build_video.py               # renders all scenes at 1080p → ../Eigen_Video.mp4
python make_docs.py                 # rebuilds Storyboard.pdf and Script_with_timestamps.pdf
```

One scene only: `python build_video.py --scenes S4_Example`.
Quick low-quality preview: `manim -pql scenes.py S3_Intuition`.

### Adding the voice-over

The video ships with a silent audio track. Record your narration reading `Script_with_timestamps.pdf`
(play the video muted alongside), then add it:

```bash
ffmpeg -i Eigen_Video.mp4 -i my_voice.m4a -map 0:v -map 1:a \
       -c:v copy -c:a aac -b:a 192k -shortest Eigen_Video_final.mp4
```

Any video editor (Clipchamp, DaVinci Resolve, iMovie, CapCut) also works. If you speak faster or
slower overall, change `WORDS_PER_SEC` in `Code/timing.py` and re-render.

## How the code works (for the viva)

- **Chalkboard theme:** the top of `scenes.py` sets the board colour and makes chalk white the default
  colour for text, maths, lines and arrows (`set_default`).
- **`Kit`** is a 2D plane with a chosen origin and unit. `Kit.apply(M, ...)` returns
  `ApplyMatrix(M, ..., about_point=origin)`, which moves every point of the grid (and the eigen-lines)
  by the matrix. Vectors are redrawn at their exact images with `Transform`, so their tips are not
  distorted.
- **Hook fan:** each vector's image is computed with numpy (`A @ v`) and drawn in a new colour. The
  eigen-directions are added on purpose, so the "survivors" are exact.
- **The "squash" inset** in scene 4 applies the singular matrix A − 5I to a small grid. The whole
  plane collapses onto a line, which is why det(A − λI) = 0 is needed for a nonzero solution.
- **Repeated application:** each arrow on the circle is the normalised direction of Aⁿx. The angles
  are computed, not hand-typed (checked in `verify_math.py`).
- **Timing:** `timing.py` gives each narration cue a slot from its word count (about 150 words per
  minute). `Synced.cue(i)` waits until that time, and records the actual time to `build/cues/`, which
  `make_docs.py` uses for the timestamped script.

## References

- G. Strang, *Introduction to Linear Algebra*, 5th ed., Wellesley-Cambridge Press, 2016, Ch. 6.
- D. C. Lay, S. R. Lay, J. J. McDonald, *Linear Algebra and Its Applications*, 6th ed., Pearson, 2021, §5.1–5.2.
- Manim Community Edition — https://www.manim.community

**Music:** none.
**AI disclosure:** the script, storyboard and animation code were drafted with Claude (Anthropic).
Narration is recorded by the student. All calculations were verified independently (`verify_math.py` and by hand).
# M3_AnimationVideo_Eigen_E25B070577
