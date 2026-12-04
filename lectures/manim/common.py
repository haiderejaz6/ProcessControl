"""Shared look for the PSE-823 Manim summary animations.

No LaTeX is needed: every label is plain Text, so the scenes render on any
machine that has Manim installed.
"""
from manim import (BLACK, WHITE, BLUE_D, RED_D, GREEN_D, ORANGE, GREY_B,
                   DOWN, UP, LEFT, RIGHT, ORIGIN, Text, Rectangle, Arrow,
                   VGroup, Axes, config)

config.background_color = "#FFFFFF"
INK = "#111111"
BLUE, RED, GREEN, GREY = "#1F5FA8", "#B3261E", "#1E7B34", "#555555"


def title(text, sub=None):
    t = Text(text, color=INK, font_size=40, weight="BOLD").to_edge(UP, 0.4)
    if sub is None:
        return t
    s = Text(sub, color=GREY, font_size=24).next_to(t, DOWN, 0.15)
    return VGroup(t, s)


def box(label, w=2.3, h=0.9, color=BLUE, size=24):
    r = Rectangle(width=w, height=h, color=color, stroke_width=4)
    return VGroup(r, Text(label, color=INK, font_size=size))


def arrow(a, b, color=INK):
    return Arrow(a, b, buff=0.05, color=color, stroke_width=4,
                 max_tip_length_to_length_ratio=0.25)


def caption(text, color=INK):
    return Text(text, color=color, font_size=28).to_edge(DOWN, 0.4)


def plain_axes(xr, yr, w=8.5, h=4.2):
    return Axes(x_range=xr, y_range=yr, x_length=w, y_length=h, tips=False,
                axis_config={"color": INK, "include_numbers": False,
                             "include_ticks": False})


def label_axes(ax, xlabel, ylabel):
    x = Text(xlabel, color=INK, font_size=22).next_to(ax, DOWN, 0.15)
    y = Text(ylabel, color=INK, font_size=22).rotate(1.5708)
    y.next_to(ax, LEFT, 0.2)
    return VGroup(x, y)
