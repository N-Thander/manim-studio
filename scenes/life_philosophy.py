from manim import *
import numpy as np
import random

# ─────────────────────────────────────────────────────────────────────────────
#  COLOUR PALETTE
# ─────────────────────────────────────────────────────────────────────────────

BG_COLOR    = "#05051E"
CURVE_COL   = "#00BEFF"
TREND_COL   = "#FFD700"
TEXT_COL    = "#D2D7FF"
GOLD_COL    = "#FFD700"
PTCL_COLS   = ["#A0D2FF", "#FFD700", "#FFFFFF"]


# ─────────────────────────────────────────────────────────────────────────────
#  CURVE MATHS   y = trend·x + A·sin(ω·π·x)
# ─────────────────────────────────────────────────────────────────────────────

TREND_SLOPE = 0.35
AMPLITUDE   = 1.45
FREQ        = 0.90
X_MAX       = 10.0

# Scale world → Manim coordinate space so the full curve fits on screen
X_SCALE =  0.88
Y_SCALE =  0.52
X_SHIFT = -4.40
Y_SHIFT = -0.95


def life_y(x: float) -> float:
    return TREND_SLOPE * x + AMPLITUDE * np.sin(FREQ * np.pi * x)


def trend_y(x: float) -> float:
    return TREND_SLOPE * x


def to_manim(wx: float, wy: float) -> np.ndarray:
    return np.array([wx * X_SCALE + X_SHIFT,
                     wy * Y_SCALE + Y_SHIFT,
                     0.0])


def curve_point(t: float) -> np.ndarray:
    return to_manim(t, life_y(t))


def trend_point(t: float) -> np.ndarray:
    return to_manim(t, trend_y(t))


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────

def make_curve(**kwargs) -> ParametricFunction:
    return ParametricFunction(
        curve_point,
        t_range=[0, X_MAX, 0.02],
        stroke_width=3,
        color=CURVE_COL,
        **kwargs,
    )


def make_trend(**kwargs) -> VMobject:
    base = ParametricFunction(
        trend_point,
        t_range=[0, X_MAX, 0.05],
        stroke_width=2.5,
        color=TREND_COL,
    )
    return DashedVMobject(base, num_dashes=28, **kwargs)


def make_peaks_valleys() -> VGroup:
    """Gold dots on peaks, blue dots on valleys."""
    group = VGroup()
    step  = 0.08
    xs    = np.arange(step * 2, X_MAX - step * 2, step)
    for x in xs:
        yc, yp, yn = life_y(x), life_y(x - step * 2), life_y(x + step * 2)
        if yc > yp and yc > yn:
            group.add(Dot(curve_point(x), radius=0.07, color=GOLD_COL))
        elif yc < yp and yc < yn:
            group.add(Dot(curve_point(x), radius=0.07, color=CURVE_COL))
    return group


def subtitle(txt: str, font_size: int = 36, color=TEXT_COL, **kwargs) -> Text:
    return Text(txt, color=color, font_size=font_size, **kwargs)


def gold_text(txt: str, font_size: int = 36, color=GOLD_COL, **kwargs) -> Text:
    return Text(txt, color=color, font_size=font_size, **kwargs)


# ─────────────────────────────────────────────────────────────────────────────
#  MAIN SCENE
# ─────────────────────────────────────────────────────────────────────────────

class LifePhilosophyAnimation(MovingCameraScene):
    """
    60-second cinematic animation:
    'Life is a series of ups and downs, but every experience
     contributes to long-term growth.'

    Run with:
        manim -pql scenes/life_philosophy.py LifePhilosophyAnimation
        manim -pqh scenes/life_philosophy.py LifePhilosophyAnimation   # HD
    """

    def setup(self):
        super().setup()
        self.camera.background_color = BG_COLOR

    def construct(self):
        self._scene1()
        self._scene2()
        self._scene3()
        self._scene4()
        self._scene5()

    # ─────────────────────────────────────────────────────────────────────────
    #  SCENE 1 — The Beginning  (≈ 10 s)
    # ─────────────────────────────────────────────────────────────────────────

    def _scene1(self):
        dot = Dot(curve_point(0), radius=0.12, color=CURVE_COL)
        dot.set_glow_factor(4.0)

        caption = subtitle("Every life begins with uncertainty")
        caption.to_edge(DOWN, buff=0.9)

        # Dot pulses into existence
        self.play(GrowFromPoint(dot, curve_point(0)), run_time=1.5)
        self.play(FadeIn(caption, shift=UP * 0.2), run_time=1.2)
        self.wait(2.5)

        # Dot creeps along the very start of the curve
        tracker = ValueTracker(0.0)
        dot.add_updater(lambda d: d.move_to(curve_point(tracker.get_value())))
        self.play(tracker.animate.set_value(0.6),
                  run_time=3.0, rate_func=smooth)
        dot.clear_updaters()

        self.play(FadeOut(caption, shift=DOWN * 0.2), run_time=1.0)
        self.wait(0.3)

        # Carry the dot into scene 2
        self._dot = dot

    # ─────────────────────────────────────────────────────────────────────────
    #  SCENE 2 — The Journey Emerges  (≈ 15 s)
    # ─────────────────────────────────────────────────────────────────────────

    def _scene2(self):
        words = [
            "Success and failure",
            "Joy and sorrow",
            "Gain and loss",
        ]

        curve = make_curve()
        curve.set_glow_factor(2.5)

        # Dot transitions to the drawing tip of the curve
        progress_tracker = ValueTracker(0.0)
        self._dot.add_updater(
            lambda d: d.move_to(
                curve_point(progress_tracker.get_value() * X_MAX)
            )
        )

        # Curve draws itself; dot rides the tip
        self.play(
            Create(curve),
            progress_tracker.animate.set_value(1.0),
            run_time=9.0,
            rate_func=linear,
        )
        self._dot.clear_updaters()
        self.play(FadeOut(self._dot), run_time=0.6)

        # Three cycling phrases
        for i, word in enumerate(words):
            txt = subtitle(word, font_size=42)
            txt.to_edge(DOWN, buff=0.85)
            self.play(FadeIn(txt, shift=UP * 0.15), run_time=0.7)
            self.wait(2.8)
            fade_out_time = 0.7 if i < len(words) - 1 else 0.4
            self.play(FadeOut(txt, shift=DOWN * 0.15), run_time=fade_out_time)

        self.wait(0.4)
        self._curve = curve

    # ─────────────────────────────────────────────────────────────────────────
    #  SCENE 3 — The Hidden Truth  (≈ 15 s)
    # ─────────────────────────────────────────────────────────────────────────

    def _scene3(self):
        trend        = make_trend()
        peaks_valleys = make_peaks_valleys()
        trend.set_opacity(0)

        main_text = subtitle("Growth is often invisible while it happens",
                             font_size=38)
        main_text.to_edge(DOWN, buff=1.0)

        sub_text = gold_text("Each peak is higher.  Each valley is higher.",
                             font_size=28)
        sub_text.next_to(main_text, DOWN, buff=0.18)

        # Trend line materialises
        self.add(trend)
        self.play(
            trend.animate.set_opacity(0.75),
            FadeIn(main_text, shift=UP * 0.15),
            run_time=2.2,
        )
        self.wait(1.0)

        # Peaks & valleys appear
        self.play(
            LaggedStart(*[FadeIn(d, scale=0.5) for d in peaks_valleys],
                        lag_ratio=0.06),
            FadeIn(sub_text),
            run_time=2.5,
        )
        self.wait(5.5)

        self.play(
            FadeOut(main_text),
            FadeOut(sub_text),
            run_time=1.2,
        )
        self.wait(0.3)

        self._trend        = trend
        self._peaks_valleys = peaks_valleys

    # ─────────────────────────────────────────────────────────────────────────
    #  SCENE 4 — The Revelation  (≈ 15 s)
    # ─────────────────────────────────────────────────────────────────────────

    def _scene4(self):
        formula = MathTex(
            r"y \;=\; \underbrace{\mathrm{trend}}_{\text{long-term growth}}"
            r"\;+\; A\cdot\sin(x)",
            color=GOLD_COL,
            font_size=44,
        )
        formula.to_edge(UP, buff=0.55)

        line_a = subtitle("Although the curve falls many times —",
                          font_size=36)
        line_b = gold_text("its overall direction is always upward.",
                           font_size=36)
        line_a.to_edge(DOWN, buff=1.15)
        line_b.next_to(line_a, DOWN, buff=0.22)

        # Camera gently zooms out to reveal the full sweep
        self.play(
            self.camera.frame.animate.scale(1.22).shift(DOWN * 0.15),
            run_time=2.5,
            rate_func=smooth,
        )

        self.play(Write(formula), run_time=2.0)
        self.wait(1.5)

        self.play(FadeIn(line_a, shift=UP * 0.2), run_time=1.0)
        self.play(FadeIn(line_b, shift=UP * 0.2), run_time=1.0)
        self.wait(4.5)

        self.play(
            FadeOut(formula),
            FadeOut(line_a),
            FadeOut(line_b),
            run_time=1.2,
        )
        self.wait(0.3)

    # ─────────────────────────────────────────────────────────────────────────
    #  SCENE 5 — The Final Message  (≈ 5 s)
    # ─────────────────────────────────────────────────────────────────────────

    def _scene5(self):
        # Rising particles
        rng = random.Random(42)
        particles = VGroup(*[
            Dot(
                point=np.array([
                    rng.uniform(-6.5, 6.5),
                    rng.uniform(-3.8, 0.5),
                    0.0,
                ]),
                radius=rng.uniform(0.025, 0.065),
                color=rng.choice(PTCL_COLS),
            ).set_opacity(rng.uniform(0.4, 0.9))
            for _ in range(70)
        ])

        line1 = subtitle("Life is not about avoiding the fall.",
                         font_size=44, color=TEXT_COL)
        line2 = gold_text("It's about rising higher after every one.",
                          font_size=44)
        final = subtitle("The beauty of life lies in its upward journey.",
                         font_size=46, color=TEXT_COL)

        line1.shift(UP * 0.45)
        line2.shift(DOWN * 0.45)

        # Particles spawn and rise
        self.play(
            LaggedStart(*[FadeIn(p, scale=0.3) for p in particles],
                        lag_ratio=0.015),
            run_time=1.2,
        )

        rise_anims = [
            p.animate.shift(UP * rng.uniform(2.5, 5.5)).set_opacity(0)
            for p in particles
        ]

        # Lines appear while particles float upward
        self.play(
            LaggedStart(*rise_anims, lag_ratio=0.015),
            FadeIn(line1, shift=UP * 0.2),
            FadeIn(line2, shift=UP * 0.2),
            run_time=2.8,
        )
        self.wait(0.8)

        self.play(
            FadeOut(line1, shift=DOWN * 0.15),
            FadeOut(line2, shift=DOWN * 0.15),
            run_time=0.9,
        )

        self.play(FadeIn(final, scale=1.05), run_time=1.2)
        self.wait(2.0)

        # Fade everything to black
        self.play(
            *[FadeOut(m) for m in self.mobjects],
            run_time=1.8,
        )
