from __future__ import annotations

import argparse
import math
import os
from pathlib import Path

import numpy as np
import pygame


WIDTH, HEIGHT = 1080, 1920
VIDEO_SCALE = 4 / 3
FPS = 30
VIDEO_FOLDER = "video"
INTRO_SECONDS = 4.0
LOOP_SECONDS = 11.0
BACKGROUND = (4, 2, 3)
SEED = 11
VIEW_WIDTH = 1.0

STEM_TIMES = (0.0, 1.4)
LEAF_TIMES = (0.9, 1.9)
FIBER_TIMES = ((0.0, 1.2), (0.9, 1.6))
BUD_TIMES = (1.3, 2.8)
SMOKE_TIMES = (0.3, 1.2, 1.0)
SPARKLE_TIMES = (3.0, 3.7)
FILL_HEAD = 1.4

LILIES = (
    (0.53, 0.59, 0.00, (0.03, 0.62, 0.78), 0.52, 8.0, (1.6, 3.5), 0, (0.03, 0.74, 0.67)),
    (0.29, 1.13, 0.06, (-0.50, 0.42, 0.75), 0.49, 22.0, (1.0, 3.0), 1, (-0.40, 0.55, 0.73)),
)
PETAL_WIDTH, SEPAL_WIDTH = 0.31, 0.23
PETAL_STEPS = (132, 40)
OPEN_PROFILE = ((24, 44, 64, 84, 106, 132), (28, 50, 70, 92, 116, 142))
CLOSED_PROFILE = (24, 14, 4, -4, -10, -15)
PETAL_CUP, PETAL_RUFFLE = 0.17, 0.05
FILAMENT_REACH, FILAMENT_SPREAD, PISTIL_REACH = 0.70, 0.24, 0.84
ANTHER_LENGTH, ANTHER_RADIUS = 0.13, 0.016
ANTHER_BLEND = 0.9
ANTHER_LIFT = 0.6

BUD_BASE, BUD_AXIS = (0.69, 1.31, 0.03), (0.36, 0.90, 0.25)
BUD_LENGTH, BUD_RADIUS, BUD_TWIST = 0.56, 0.098, 50.0

STEMS = (
    (((0.54, 0.66), (0.56, 0.98), (0.60, 1.38), (0.61, 1.84)), 0.010),
    (((0.33, 1.17), (0.44, 1.36), (0.56, 1.58), (0.59, 1.84)), 0.009),
    (((0.69, 1.31), (0.68, 1.47), (0.65, 1.64), (0.62, 1.84)), 0.008),
)
STEM_DEPTH = -0.04
LEAVES = (
    (((0.55, 0.84), (0.68, 0.76), (0.82, 0.71), (0.95, 0.62)), 0.034, 60.0, -0.02),
    (((0.58, 1.34), (0.72, 1.24), (0.85, 1.16), (0.97, 1.03)), 0.030, -50.0, 0.02),
    (((0.56, 1.50), (0.43, 1.43), (0.30, 1.37), (0.17, 1.24)), 0.030, 40.0, 0.03),
    (((0.60, 1.64), (0.68, 1.50), (0.78, 1.42), (0.90, 1.36)), 0.024, -30.0, 0.04),
)
LEAF_FOLD = 0.25
FIBERS = 120
FIBER_ROOT = (0.60, 1.84)
FIBER_TARGETS = ((0.53, 0.64), (0.33, 1.17), (0.69, 1.31), (0.93, 0.63), (0.96, 1.04), (0.12, 1.30),
                 (0.10, 0.92), (0.88, 0.90), (0.42, 0.82), (0.82, 1.38), (0.58, 0.75), (0.45, 1.05),
                 (0.25, 1.42), (0.75, 1.02))
FIBER_WIDTH = 0.0045

SWAY, ROLL, NOD = 5.0, 1.2, 2.0
BREATH = 0.04
GLOW_BREATH = 0.08
CAUSTIC, CAUSTIC_SHARPNESS = 1.3, 10
SPARKLES = 300
GLITTER = 140
GLITTER_SPREAD = 0.22
SPARK_ARM = 0.7
DETAIL_CELL = 3.5e-5

SMOKE_LIGHT = 430.0
SMOKE_LINES = (4, 12)
SMOKE_SHARPNESS = 10
SMOKE_VEIL, SMOKE_EDGE, SMOKE_WISP, SMOKE_HAZE = 0.45, 0.9, 0.8, 0.03
SMOKE_COVER = (0.18, 0.58)
SMOKE_REACH, SMOKE_AURA, SMOKE_TOP = 0.13, 1.8, 0.40

CHAR_SIZE = 8
MIN_CHAR_SIZE = 7
LINE_HEIGHT = 0.95
BOLD = True
CELL_FILL = 0.45
SMOOTHING = 0.6
BRIGHTNESS = 1.1
CHAR_GAIN = 1.0
EXPOSURE = 1.0
WHITE_POINT = (520.0, 1800.0)
NEON_SHARE = 0.45
GLOW_RADII = (2, 7, 22)
GLOW_GAINS = (0.40, 0.36, 0.24)

PETAL_PINK, PETAL_DEEP = (242, 98, 162), (208, 46, 124)
PETAL_RIM, PETAL_MIDRIB, PETAL_THROAT = (255, 228, 242), (255, 196, 218), (255, 232, 224)
PETAL_LIGHT, RIM_LIGHT, MIDRIB_LIGHT, THROAT_LIGHT = 0.53, 1.0, 0.5, 0.30
VEINS, VEIN_LIGHT = 7, 0.45
BUD_PINK, BUD_DEEP, BUD_LIGHT, SEAM_LIGHT = (238, 120, 164), (214, 74, 136), 0.65, 1.4
STEM_COLOR, STEM_LIGHT = (186, 228, 160), 0.45
LEAF_COLOR, LEAF_RIM, LEAF_LIGHT = (160, 214, 146), (236, 255, 224), 0.60
FIBER_COLORS = ((214, 240, 180), (255, 238, 204), (255, 214, 168), (255, 192, 212))
FIBER_CHANCE = (0.35, 0.30, 0.20, 0.15)
FIBER_LIGHT = 1.1
FILAMENT_COLOR, PISTIL_COLOR, FILAMENT_LIGHT = (255, 230, 222), (252, 238, 220), 2.4
STIGMA_COLOR = (246, 214, 206)
ANTHER_COLORS = (((104, 20, 50), (178, 52, 88)), ((150, 78, 34), (232, 150, 72)))
SMOKE_COPPER, SMOKE_ROSE, SMOKE_CREST = (218, 110, 132), (240, 136, 182), (255, 214, 232)
SPARK_COLOR = (255, 250, 255)
NEON_GLOW = (255, 105, 170)
KIND_GLOW = (0.22, 0.65, 0.50, 0.55, 0.45, 0.20, 2.2, 0.5)

USERNAME = "diamondart.dev"
HUD_SIZE = 25
HUD_MARGIN = 56
HUD_COLOR = (190, 190, 190)
HUD_DIM = (130, 130, 130)
FONT_NAMES = "consolas,jetbrainsmono,couriernew,dejavusansmono,menlo,monospace"


SMOKE_M, PETAL_M, GREEN_M, FILAMENT_M, ANTHER_M, STIGMA_M, SPARK_M, PISTIL_M = range(8)
RAMPS = (" .,:;~", ".,:;+*#", ".,:;+*", ".:+*", ".:;+*", ".:+*", ".+*", "=+*")
LUMA = np.array([0.30, 0.59, 0.11], np.float32)
TAU = math.tau
HALF = HEIGHT / WIDTH / 2
LIGHT_DIR = np.array([-0.30, 0.60, 0.74], np.float32) / np.linalg.norm([-0.30, 0.60, 0.74])


def rgb(color) -> np.ndarray:
    return np.array(color, dtype=np.float32)


def normalize(v: np.ndarray) -> np.ndarray:
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


def smoothstep(lo, hi, x):
    x = np.clip((x - lo) / (hi - lo), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)


def spike(x, power: int):
    result = None
    while power:
        if power & 1:
            result = x if result is None else result * x
        power >>= 1
        if power:
            x = x * x
    return result


def mix(a, b, t):
    return a + (b - a) * np.asarray(t)[..., None]


def world(x: float, y: float, z: float = 0.0) -> np.ndarray:
    return np.array([x - 0.5, HALF - y, z], np.float32)


def rotation(axis, angle: float) -> np.ndarray:
    x, y, z = normalize(np.asarray(axis, np.float64))
    c, s, k = math.cos(angle), math.sin(angle), 1 - math.cos(angle)
    return np.array([[c + x * x * k, x * y * k - z * s, x * z * k + y * s],
                     [y * x * k + z * s, c + y * y * k, y * z * k - x * s],
                     [z * x * k - y * s, z * y * k + x * s, c + z * z * k]], np.float32)


def flower_frame(axis, spin: float) -> np.ndarray:
    axis = normalize(np.asarray(axis, np.float32))
    side = normalize(np.cross(axis, (0.0, 0.0, 1.0)))
    front = np.cross(side, axis)
    c, s = math.cos(spin), math.sin(spin)
    return np.stack([c * side + s * front, axis, c * front - s * side]).astype(np.float32)


def value_noise(x, y, seed: int):
    xi, yi = np.floor(x), np.floor(y)
    fx, fy = smoothstep(0.0, 1.0, x - xi), smoothstep(0.0, 1.0, y - yi)

    def corner(i, j):
        h = np.sin((xi + i) * 127.1 + (yi + j) * 311.7 + seed * 74.7) * 43758.5453
        return h - np.floor(h)

    top = corner(0, 0) + (corner(1, 0) - corner(0, 0)) * fx
    bottom = corner(0, 1) + (corner(1, 1) - corner(0, 1)) * fx
    return top + (bottom - top) * fy


def fbm(x, y, octaves: int, seed: int):
    total, amp, norm = 0.0, 0.5, 0.0
    for k in range(octaves):
        total = total + amp * value_noise(x, y, seed + k)
        norm += amp
        x, y, amp = x * 2.03 + 1.7, y * 2.03 + 9.2, amp * 0.5
    return total / norm


def bezier(points, n: int) -> np.ndarray:
    p = np.asarray(points, np.float32)
    t = np.linspace(0, 1, n, dtype=np.float32)[:, None]
    return (1 - t) ** 3 * p[0] + 3 * (1 - t) ** 2 * t * p[1] + 3 * (1 - t) * t ** 2 * p[2] + t ** 3 * p[3]


def sheet_area(grid: np.ndarray) -> np.ndarray:
    du, dv = np.gradient(grid, axis=0), np.gradient(grid, axis=1)
    return np.linalg.norm(np.cross(du, dv), axis=-1)


def tube(path: np.ndarray, radius, around: int):
    tangent = normalize(np.gradient(path, axis=0))
    ref = np.where(np.abs(tangent[:, 2:3]) > 0.9, [[1.0, 0.0, 0.0]], [[0.0, 0.0, 1.0]]).astype(np.float32)
    side = normalize(np.cross(tangent, ref))
    up = np.cross(tangent, side)
    angle = np.linspace(0, TAU, around, endpoint=False, dtype=np.float32)
    ring = np.cos(angle)[None, :, None] * side[:, None] + np.sin(angle)[None, :, None] * up[:, None]
    radius = np.broadcast_to(np.asarray(radius, np.float32), (len(path),))
    pos = path[:, None] + radius[:, None, None] * ring
    seg = np.linalg.norm(np.gradient(path, axis=0), axis=1)
    area = np.broadcast_to((seg * radius * TAU / around)[:, None], ring.shape[:2])
    return pos.reshape(-1, 3), ring.reshape(-1, 3), area.ravel()


def box_blur(light: np.ndarray, radius: int, axis: int) -> np.ndarray:
    light = np.moveaxis(light, axis, 0)
    edge = np.zeros((radius + 1,) + light.shape[1:], light.dtype)
    total = np.cumsum(np.concatenate([edge, light, edge[:radius]]), axis=0)
    return np.moveaxis((total[2 * radius + 1:] - total[:-2 * radius - 1]) / (2 * radius + 1), 0, axis)


def soft_glow(light: np.ndarray, radius: int) -> np.ndarray:
    for axis in (0, 1, 0, 1):
        light = box_blur(light, radius, axis)
    return light


def tone(light: np.ndarray) -> np.ndarray:
    luma = light @ LUMA
    shown = 255.0 * (1.0 - np.exp(-luma * (EXPOSURE / 255.0)))
    color = light * (shown / np.maximum(luma, 1e-3))[:, None]
    color = mix(color, np.repeat(shown[:, None], 3, 1), 0.85 * smoothstep(*WHITE_POINT, luma))
    return np.clip(color, 0, 255)


def petal_color(s, v):
    a = np.abs(v)
    deep = np.exp(-((a - 0.45) / 0.26) ** 2) * smoothstep(0.12, 0.45, s) * smoothstep(1.0, 0.65, s)
    color = mix(rgb(PETAL_PINK), rgb(PETAL_DEEP), 0.75 * deep)
    midrib = np.exp(-(v / 0.07) ** 2) * smoothstep(0.95, 0.30, s)
    throat = smoothstep(0.30, 0.04, s)
    rim = np.maximum(smoothstep(0.93, 1.0, a), smoothstep(0.96, 1.0, s))
    vein = spike(0.5 + 0.5 * np.cos(math.pi * VEINS * v + 2.5 * s * np.sign(v)), 12) * smoothstep(0.08, 0.30, s) * smoothstep(0.98, 0.70, s)
    color = mix(color, rgb(PETAL_MIDRIB), np.maximum(0.6 * midrib, 0.7 * vein))
    color = mix(color, rgb(PETAL_THROAT), throat)
    color = mix(color, rgb(PETAL_RIM), rim)
    light = PETAL_LIGHT * (0.75 + 0.5 * smoothstep(0.2, 0.9, a)) + RIM_LIGHT * rim + MIDRIB_LIGHT * midrib + THROAT_LIGHT * throat + VEIN_LIGHT * vein
    return color * light[..., None]


class Lily:
    STEPS = 240

    def __init__(self, spec, rng, detail: float):
        x, y, z, axis, size, spin, times, anther, stamen_axis = spec
        self.steps = tuple(max(16, round(n * detail)) for n in PETAL_STEPS)
        self.center, self.size, self.times = world(x, y, z), size, times
        self.frame = flower_frame(axis, math.radians(spin))
        self.anther_colors = tuple(rgb(c) for c in ANTHER_COLORS[anther])
        self.offset = rng.uniform(0, TAU)
        self.nod_axis = (math.cos(self.offset), 0.0, math.sin(self.offset))
        parts = [self._petal(k, rng) for k in range(6)]
        (self.kind, self.step, phi, self.across, self.lift, self.s, self.v,
         self.color, self.shimmer) = (np.concatenate(p) for p in zip(*parts))
        self.cos_phi, self.sin_phi = np.cos(phi), np.sin(phi)
        grid = self.local(1.0).reshape(6, *self.steps, 3)
        self.area = np.concatenate([sheet_area(g).ravel() for g in grid]).astype(np.float32)
        self._stamens(rng, normalize(self.frame @ np.asarray(stamen_axis, np.float32)))

    def _petal(self, k: int, rng):
        kind = k % 2
        width = SEPAL_WIDTH if kind else PETAL_WIDTH
        s, v = (g.ravel().astype(np.float32) for g in
                np.meshgrid(np.linspace(0, 1, self.steps[0]), np.linspace(-1, 1, self.steps[1]), indexing="ij"))
        wave = 17 * s + rng.uniform(0, TAU) + 1.2 * np.sign(v)
        shape = np.maximum(np.sin(math.pi * (0.07 + 0.93 * s) ** 0.95), 0.0) ** 0.80
        lift = (PETAL_CUP * v ** 2 - 0.055 * np.exp(-(v / 0.16) ** 2)) * shape * width / 0.29
        lift = lift + PETAL_RUFFLE * np.sin(wave) * np.abs(v) ** 2.5 * shape
        shimmer = fbm(s * 5.0 + 3.1 * k, v * 2.2 + 7.0 * k, 3, 50 + k)
        n = len(s)
        phi = TAU * k / 6 + rng.uniform(-0.06, 0.06)
        return (np.full(n, kind), np.rint(s * self.STEPS).astype(np.int64), np.full(n, phi, np.float32),
                (v * shape * width).astype(np.float32), lift.astype(np.float32), s, v,
                petal_color(s, v).astype(np.float32), shimmer.astype(np.float32))

    def _stamens(self, rng, up):
        side = normalize(np.cross(up, (0.0, 0.0, 1.0))).astype(np.float32)
        ahead = np.cross(up, side)
        lines, anthers = [], []
        for k in range(7):
            pistil = k == 6
            angle = TAU * (k + 0.5) / 6 + rng.uniform(-0.15, 0.15)
            out = math.cos(angle) * side + math.sin(angle) * ahead
            reach = PISTIL_REACH if pistil else FILAMENT_REACH * rng.uniform(0.92, 1.05)
            spread = 0.10 if pistil else FILAMENT_SPREAD * rng.uniform(0.85, 1.1)
            path = bezier([up * 0.05, up * reach * 0.4 + out * 0.17 * spread,
                           up * reach * 0.8 + out * 0.38 * spread, up * reach + out * spread], 48)
            radius = np.linspace(0.016, 0.022, 48) if pistil else np.linspace(0.012, 0.008, 48)
            pos, _, area = tube(path, radius, 10)
            lines.append((pos, area, np.tile(rgb(PISTIL_COLOR if pistil else FILAMENT_COLOR), (len(pos), 1))))
            anthers.append((path[4:], np.zeros_like(path[4:]), np.full(len(path) - 4, PISTIL_M if pistil else FILAMENT_M)))
            if pistil:
                ball = normalize(rng.normal(0, 1, (700, 3)).astype(np.float32))
                lobes = 1.0 + 0.22 * np.cos(3 * np.arctan2(ball[:, 2], ball[:, 0]))
                anthers.append((path[-1] + ball * np.array([0.040, 0.026, 0.040]) * lobes[:, None], ball,
                                np.full(len(ball), STIGMA_M)))
            else:
                along = np.linspace(-1, 1, 18, dtype=np.float32)[:, None]
                tangent = normalize(path[-1] - path[-6])
                bar = path[-1] + 0.5 * ANTHER_LENGTH * along * tangent + 0.015 * along ** 2 * out
                pos, nrm, _ = tube(bar, ANTHER_RADIUS * np.sqrt(np.clip(1.15 - along[:, 0] ** 2, 0, 1)), 12)
                anthers.append((pos, nrm, np.full(len(pos), ANTHER_M)))
        self.line_pos, line_area, line_color = (np.concatenate(p).astype(np.float32) for p in zip(*lines))
        self.line_color = line_color * (FILAMENT_LIGHT * line_area * self.size ** 2)[:, None]
        self.anther_pos, self.anther_nrm, self.anther_kind = (np.concatenate(p) for p in zip(*anthers))
        self.anther_pos = self.anther_pos.astype(np.float32)

    def curves(self, bloom: float):
        s = np.linspace(0, 1, self.STEPS + 1)
        knots = np.linspace(0, 1, 6)
        closed = np.interp(s, knots, CLOSED_PROFILE)
        opened = np.stack([np.interp(s, knots, p) for p in OPEN_PROFILE])
        theta = np.radians(closed + (opened - closed) * bloom)
        step = 1.0 / self.STEPS
        r = 0.05 + np.cumsum(np.sin(theta), axis=1) * step
        h = np.cumsum(np.cos(theta), axis=1) * step
        return tuple(a.ravel().astype(np.float32) for a in (np.sin(theta), np.cos(theta), r, h))

    def local(self, bloom: float) -> np.ndarray:
        sin, cos, r, h = self.curves(bloom)
        key = self.kind * (self.STEPS + 1) + self.step
        radial = r[key] - self.lift * cos[key]
        height = h[key] + self.lift * sin[key]
        across = self.across * (0.55 + 0.45 * bloom)
        return np.stack([radial * self.cos_phi - across * self.sin_phi, height,
                         radial * self.sin_phi + across * self.cos_phi], 1) * self.size

    def state(self, seconds: float, phase: float):
        t0, t1 = self.times
        span = t1 - t0
        fill = (seconds - t0) / span * 1.25
        bloom = float(smoothstep(t0 + 0.25 * span, t1, seconds)) * (1 - 0.5 * BREATH * (1 - math.cos(phase + self.offset)))
        glow = 1 + GLOW_BREATH * math.sin(phase + self.offset)
        return fill, bloom, glow

    def placement(self, phase: float, turn: np.ndarray, pivot: np.ndarray):
        nod = rotation(self.nod_axis, math.radians(NOD) * math.sin(phase + 2 * self.offset))
        matrix = self.frame @ nod.T @ turn.T
        return matrix, (self.center - pivot) @ turn.T + pivot


class Bud:
    def __init__(self, rng, detail: float):
        self.base = world(*BUD_BASE)
        frame = flower_frame(BUD_AXIS, 0.0)
        self.offset = rng.uniform(0, TAU)
        self.nod_axis = (math.cos(self.offset), 0.0, math.sin(self.offset))
        s, a = np.meshgrid(np.linspace(0, 1, round(130 * detail), dtype=np.float32),
                           np.linspace(0, TAU, round(110 * detail), endpoint=False, dtype=np.float32),
                           indexing="ij")
        twist = a + math.radians(BUD_TWIST) * s
        lobes = 1 + 0.08 * np.cos(3 * twist)
        r = BUD_RADIUS * np.maximum(np.maximum(np.sin(math.pi * s ** 1.6), 0) ** 0.7 * lobes, 0.14 * (1 - s))
        grid = np.stack([r * np.cos(a), s * BUD_LENGTH, r * np.sin(a)], -1) @ frame
        self.pos = grid.reshape(-1, 3).astype(np.float32)
        self.s = s.ravel()
        seam = np.exp(-(1 + np.cos(3 * twist)) / 0.05)
        color = mix(rgb(BUD_DEEP), rgb(BUD_PINK), smoothstep(0.25, 0.85, s))
        color = mix(color, rgb(PETAL_RIM), np.maximum(seam, smoothstep(0.88, 1.0, s)))
        color = mix(color, rgb(STEM_COLOR), smoothstep(0.14, 0.03, s))
        light = BUD_LIGHT * (1 + SEAM_LIGHT * seam + 0.8 * smoothstep(0.86, 1.0, s))
        self.color = (color * light[..., None]).reshape(-1, 3).astype(np.float32)
        self.area = sheet_area(grid).ravel().astype(np.float32)

    def placement(self, phase: float, turn: np.ndarray, pivot: np.ndarray):
        nod = rotation(self.nod_axis, math.radians(NOD) * math.sin(phase + self.offset))
        return nod.T @ turn.T, (self.base - pivot) @ turn.T + pivot


class Greenery:
    def __init__(self, rng, detail: float):
        self.detail = detail
        parts = [self._stem(path, radius) for path, radius in STEMS]
        parts += [self._leaf(*leaf) for leaf in LEAVES]
        parts += [self._fiber(i, rng) for i in range(FIBERS)]
        self.pos, self.color, self.area, self.u, self.start, self.length = (
            np.concatenate(p).astype(np.float32) for p in zip(*parts))

    @staticmethod
    def _timed(n, start, length):
        return np.full(n, start, np.float32), np.full(n, length, np.float32)

    def _stem(self, points, radius):
        around = max(10, round(22 * self.detail))
        path = bezier([world(x, y, STEM_DEPTH) for x, y in points], round(220 * self.detail))
        pos, _, area = tube(path, radius, around)
        u = np.repeat(np.linspace(1, 0, len(path)), around)
        color = np.tile(rgb(STEM_COLOR) * STEM_LIGHT, (len(pos), 1))
        return (pos, color, area, u, *self._timed(len(pos), STEM_TIMES[0], STEM_TIMES[1] - STEM_TIMES[0]))

    def _leaf(self, points, width, twist, depth):
        n, m = round(140 * self.detail), max(8, round(16 * self.detail))
        path = bezier([world(x, y, depth) for x, y in points], n)
        s = np.linspace(0, 1, n, dtype=np.float32)
        v = np.linspace(-1, 1, m, dtype=np.float32)
        tangent = normalize(np.gradient(path, axis=0))
        side0 = normalize(np.cross(tangent, (0.0, 0.0, 1.0)))
        normal0 = np.cross(tangent, side0)
        turn = np.radians(twist) * s[:, None]
        side = np.cos(turn) * side0 + np.sin(turn) * normal0
        normal = np.cos(turn) * normal0 - np.sin(turn) * side0
        half = width * np.maximum(np.sin(math.pi * s ** 0.8), 0) ** 0.7
        across = v[None, :, None] * half[:, None, None]
        grid = path[:, None] + across * side[:, None] + LEAF_FOLD * np.abs(across) * normal[:, None]
        rim = smoothstep(0.70, 1.0, np.abs(v))[None].repeat(n, 0)
        mid = np.exp(-(v / 0.12) ** 2)[None].repeat(n, 0)
        color = mix(rgb(LEAF_COLOR), rgb(LEAF_RIM), rim) * (LEAF_LIGHT * (1 + 1.6 * rim + 0.6 * mid))[..., None]
        u = np.repeat(s, m)
        return (grid.reshape(-1, 3), color.reshape(-1, 3), sheet_area(grid).ravel(), u,
                *self._timed(n * m, LEAF_TIMES[0], LEAF_TIMES[1] - LEAF_TIMES[0]))

    def _fiber(self, i: int, rng):
        n = round(260 * self.detail)
        target = np.array(FIBER_TARGETS[i % len(FIBER_TARGETS)]) + rng.normal(0, 0.035, 2)
        root = np.array(FIBER_ROOT) + (rng.normal(0, 0.018), 0.0)
        lift = (rng.normal(0, 0.05), -rng.uniform(0.25, 0.5))
        bend = (rng.normal(0, 0.10), rng.uniform(0.08, 0.3))
        depth = rng.uniform(-0.06, 0.06)
        path = bezier([world(*root, depth), world(*(root + lift), depth), world(*(target + bend), depth),
                       world(*target, depth)], n)
        u = np.linspace(0, 1, n, dtype=np.float32)
        tangent = normalize(np.gradient(path, axis=0))
        across = np.stack([-tangent[:, 1], tangent[:, 0], np.zeros(n, np.float32)], 1)
        wave = rng.uniform(0.008, 0.035) * np.sin(TAU * rng.uniform(1.0, 2.6) * u + rng.uniform(0, TAU)) * np.sin(math.pi * u)
        path = path + across * wave[:, None]
        seg = np.linalg.norm(np.gradient(path, axis=0), axis=1)
        strength = FIBER_LIGHT * rng.uniform(0.15, 1.0) ** 1.6 * smoothstep(1.0, 0.75, u) * smoothstep(0.0, 0.1, u)
        color = rgb(FIBER_COLORS[rng.choice(len(FIBER_COLORS), p=FIBER_CHANCE)])
        start = rng.uniform(*FIBER_TIMES[0])
        length = rng.uniform(*FIBER_TIMES[1])
        return (path, color[None] * strength[:, None], seg * FIBER_WIDTH, u, *self._timed(n, start, length))


class Smoke:
    def __init__(self, x, y, aura):
        w1, w2 = fbm(x * 1.6, y * 1.6, 4, 21), fbm(x * 1.6 + 5.2, y * 1.6 + 1.3, 4, 23)
        self.n0 = fbm(x * 1.8 + 1.4 * w1, y * 0.7 + 1.2 * w2, 5, 25)
        self.n1 = fbm(x * 2.4 + 1.6 * w2, y * 0.55 - 0.8 * w1, 4, 29)
        self.q1, self.q2 = fbm(x * 2.0, y * 2.0, 3, 31) - 0.5, fbm(x * 2.0 + 3.3, y * 2.0, 3, 37) - 0.5
        self.r0, self.r1 = fbm(x * 3.0 + 2.0 * w2, y * 2.4, 3, 45), fbm(x * 3.6, y * 3.0 + 2.0 * w1, 3, 47)
        density = smoothstep(*SMOKE_COVER, fbm(x * 1.1 + 0.6 * w1, y * 0.8, 4, 41))
        envelope = SMOKE_AURA * aura ** 0.8 * smoothstep(1.95, 1.40, y) + SMOKE_TOP * smoothstep(0.50, 0.0, y)
        self.strength = (SMOKE_LIGHT * density * envelope).astype(np.float32)
        tint = fbm(x * 2.0 + 9.0, y * 2.0, 3, 43)
        self.color = mix(rgb(SMOKE_COPPER), rgb(SMOKE_ROSE), smoothstep(0.35, 0.65, tint)) / 255.0
        self.crest = rgb(SMOKE_CREST) / 255.0 - self.color
        self.delay = SMOKE_TIMES[1] * np.clip((HALF * 2 - y) / (HALF * 2), 0, 1)

    def light(self, seconds: float, phase: float) -> np.ndarray:
        c, s = math.cos(phase), math.sin(phase)
        a = TAU * SMOKE_LINES[0] * self.n0 + 1.2 * (self.q1 * c + self.q2 * s) - phase
        b = TAU * SMOKE_LINES[1] * self.n1 + 0.8 * (self.q2 * c - self.q1 * s) - 2 * phase
        gate_a = smoothstep(0.25, 0.95, 0.5 + 0.5 * np.cos(TAU * 2 * self.r0 + phase))
        gate_b = smoothstep(0.25, 0.95, 0.5 + 0.5 * np.cos(TAU * 2 * self.r1 - phase))
        wave = 0.5 + 0.5 * np.cos(a)
        veil = (0.5 + 0.5 * gate_a) * smoothstep(0.50, 0.95, wave)
        edge = (0.3 + 0.7 * gate_a) * np.exp(-((wave - 0.55) / 0.07) ** 2)
        wisp = (0.2 + 0.8 * veil) * gate_b * spike(0.5 + 0.5 * np.cos(b), SMOKE_SHARPNESS)
        strength = self.strength * (SMOKE_VEIL * veil + SMOKE_EDGE * edge + SMOKE_WISP * wisp + SMOKE_HAZE)
        wisp = edge + wisp
        if seconds < SMOKE_TIMES[0] + SMOKE_TIMES[1] + SMOKE_TIMES[2]:
            strength = strength * smoothstep(0.0, SMOKE_TIMES[2], seconds - SMOKE_TIMES[0] - self.delay)
        return (self.color + self.crest * np.minimum(0.8 * wisp, 0.6)[:, None]) * strength[:, None]


class Scene:
    def __init__(self, width: int, height: int, cell_w: int, cell_h: int):
        self.cols, self.rows = width // cell_w, height // cell_h
        self.count = self.cols * self.rows
        self.unit = (cell_w / width, cell_h / width)
        self.cell_area = self.unit[0] * self.unit[1] * VIEW_WIDTH ** 2
        rng = np.random.default_rng(SEED)
        detail = float(np.clip(math.sqrt(DETAIL_CELL / self.cell_area), 0.45, 1.5))
        self.lilies = [Lily(spec, rng, detail) for spec in LILIES]
        self.bud = Bud(rng, detail)
        self.green = Greenery(rng, detail)
        self.pivot = world(*FIBER_ROOT)
        for lily in self.lilies:
            lily.paint = lily.color * (lily.area / self.cell_area)[:, None]
            lily.line_paint = lily.line_color / self.cell_area
        self.bud_paint = self.bud.color * (self.bud.area / self.cell_area)[:, None]
        self.green_paint = self.green.color * (self.green.area / self.cell_area)[:, None]
        sx = (np.arange(self.cols) + 0.5) * self.unit[0]
        sy = (np.arange(self.rows) + 0.5) * self.unit[1]
        x, y = np.meshgrid(0.5 + (sx - 0.5) * VIEW_WIDTH, HALF + (sy - HALF) * VIEW_WIDTH)
        self.smoke = Smoke(x.ravel(), y.ravel(), self._aura())
        picks = (rng.random((SPARKLES, len(self.lilies))) * [len(l.s) for l in self.lilies]).astype(np.int64)
        self.sparkles = [(np.flatnonzero(rng.random(SPARKLES) < 0.5 + 0.5 * (i == 0)), picks[:, i]) for i in range(len(self.lilies))]
        self.spark_rate = rng.integers(1, 4, SPARKLES)
        self.spark_offset = rng.uniform(0, TAU, SPARKLES)
        self.spark_start = rng.uniform(*SPARKLE_TIMES, SPARKLES)
        dust = np.random.default_rng(SEED + 7)
        home = np.array([lily.center for lily in self.lilies] + [self.bud.base], np.float32)
        self.glitter_pos = home[dust.integers(0, len(home), GLITTER)] + dust.normal(0, GLITTER_SPREAD, (GLITTER, 3)).astype(np.float32) * [1.0, 1.2, 0.3]
        self.glitter_rate = dust.integers(1, 4, GLITTER)
        self.glitter_offset = dust.uniform(0, TAU, GLITTER)
        self.glitter_start = dust.uniform(*SPARKLE_TIMES, GLITTER)

    def _aura(self) -> np.ndarray:
        light = np.zeros(self.count, np.float32)
        for lily in self.lilies:
            cell, ok = self._cells(lily.local(1.0) @ lily.frame + lily.center)
            light += np.bincount(cell[ok], lily.area[ok], self.count)
        cell, ok = self._cells(self.bud.pos + self.bud.base)
        light += np.bincount(cell[ok], self.bud.area[ok], self.count)
        aura = soft_glow(light.reshape(self.rows, self.cols), max(2, round(SMOKE_REACH / self.unit[0])))
        return np.sqrt(np.clip(aura / np.percentile(aura, 99.5), 0, 1)).ravel()

    def _cells(self, pos: np.ndarray):
        col = np.floor((0.5 + pos[:, 0] / VIEW_WIDTH) / self.unit[0]).astype(np.int64)
        row = np.floor((HALF - pos[:, 1] / VIEW_WIDTH) / self.unit[1]).astype(np.int64)
        ok = (col >= 0) & (col < self.cols) & (row >= 0) & (row < self.rows)
        return row * self.cols + col, ok

    def _splat(self, pos: np.ndarray, paint: np.ndarray, group: int) -> None:
        self.batch.append((pos, paint, np.full(len(pos), group * self.count, np.int64)))

    def _flush(self, smoke: np.ndarray):
        pos, paint, group = (np.concatenate(p) for p in zip(*self.batch))
        cell, ok = self._cells(pos)
        cell[~ok] = self.count
        light = smoke.T.copy()
        for c in range(3):
            light[c] += np.bincount(cell, paint[:, c], self.count + 1)[:-1]
        cell[~ok] = -1
        groups = np.bincount(np.where(ok, cell + group, 4 * self.count), paint @ LUMA, 4 * self.count + 1)[:-1].reshape(4, self.count)
        groups[SMOKE_M] += smoke @ LUMA
        grid = light.reshape(3, self.rows, self.cols)
        soft = box_blur(box_blur(grid, 1, 1), 1, 2)
        light = (grid + SMOOTHING * (soft - grid)).reshape(3, -1)
        return tone(light.T), np.argmax(groups, axis=0).astype(np.int64)

    def render(self, seconds: float):
        phase = TAU * (seconds - INTRO_SECONDS) / LOOP_SECONDS
        turn = rotation((0, 0, 1), math.radians(ROLL) * math.sin(phase + 0.9)) @ rotation((0, 1, 0), math.radians(SWAY) * math.sin(phase))
        self.batch = []
        self._greenery(seconds, turn)
        self._bud(seconds, phase, turn)
        opaque, sparks, blooms, glows = [], [], [], []
        for i, lily in enumerate(self.lilies):
            fill, bloom, glow = lily.state(seconds, phase)
            blooms.append(bloom)
            glows.append(glow * min(1.0, max(fill, 0.0)))
            if fill <= 0:
                continue
            matrix, origin = lily.placement(phase, turn, self.pivot)
            pos = lily.local(bloom) @ matrix + origin
            light = glow * (0.30 + 0.70 * bloom ** 2) * (1 + CAUSTIC * spike(0.5 + 0.5 * np.cos(TAU * 4 * lily.shimmer - phase), CAUSTIC_SHARPNESS))
            if fill < 1.6:
                light = light * (smoothstep(lily.s, lily.s + 0.15, fill) + FILL_HEAD * np.exp(-((fill - lily.s - 0.08) / 0.07) ** 2))
            self._splat(pos, lily.paint * light[:, None], PETAL_M)
            grow = 0.35 + 0.65 * bloom
            scale = np.float32(grow * lily.size)
            self._splat((lily.line_pos * scale) @ matrix + origin, lily.line_paint * min(1.0, max(fill - 0.2, 0.0)) * glow, FILAMENT_M)
            if bloom > 0.55:
                opaque.append(self._anthers(lily, scale, matrix, origin, float(smoothstep(0.55, 0.9, bloom))))
            chosen, index = self.sparkles[i]
            sparks.append((pos[index[chosen]], chosen))
        color, kind = self._flush(self.smoke.light(seconds, phase))
        for cell, shade, part, alpha in opaque:
            under = color[cell] @ LUMA
            lift = np.clip(ANTHER_LIFT * under / np.maximum(shade @ LUMA, 1.0), 1.0, 2.2)
            target = np.minimum(shade * np.where(part == ANTHER_M, lift, 1.0)[:, None], 255)
            color[cell] = color[cell] + alpha[:, None] * (target - color[cell])
            kind[cell] = np.where(alpha > 0.35, part, kind[cell])
        self._sparkle(color, kind, sparks, seconds, phase)
        self._glitter(color, kind, seconds, phase)
        neon = mix(color, rgb(NEON_GLOW) * (color @ LUMA / 255.0)[:, None], NEON_SHARE)
        emit = neon * np.array(KIND_GLOW, np.float32)[kind][:, None]
        return (color.reshape(self.rows, self.cols, 3), kind.reshape(self.rows, self.cols), emit.reshape(self.rows, self.cols, 3),
                float(np.mean(blooms)), float(np.mean(glows)))

    def _greenery(self, seconds: float, turn: np.ndarray) -> None:
        g = self.green
        pos = (g.pos - self.pivot) @ turn.T + self.pivot
        paint = self.green_paint
        if seconds < INTRO_SECONDS:
            front = (seconds - g.start) / g.length * 1.15
            paint = paint * (smoothstep(g.u, g.u + 0.08, front) + 2.0 * FILL_HEAD * np.exp(-((front - g.u - 0.05) / 0.04) ** 2))[:, None]
        self._splat(pos, paint, GREEN_M)

    def _bud(self, seconds: float, phase: float, turn: np.ndarray) -> None:
        t0, t1 = BUD_TIMES
        fill = (seconds - t0) / (t1 - t0) * 1.2
        if fill <= 0:
            return
        matrix, origin = self.bud.placement(phase, turn, self.pivot)
        light = 1 + GLOW_BREATH * math.sin(phase + self.bud.offset)
        paint = self.bud_paint * light
        if fill < 1.5:
            paint = paint * (smoothstep(self.bud.s, self.bud.s + 0.12, fill) + FILL_HEAD * np.exp(-((fill - self.bud.s - 0.06) / 0.06) ** 2))[:, None]
        self._splat(self.bud.pos @ matrix + origin, paint, PETAL_M)

    def _anthers(self, lily: Lily, scale, matrix, origin, fade: float):
        pos = (lily.anther_pos * scale) @ matrix + origin
        normal = lily.anther_nrm @ matrix
        cell, ok = self._cells(pos)
        shade = 0.25 + 0.75 * np.clip(normal @ LIGHT_DIR, 0, 1)
        dark, bright = lily.anther_colors
        kind = lily.anther_kind
        color = np.select([(kind == STIGMA_M)[:, None], (kind == FILAMENT_M)[:, None], (kind == PISTIL_M)[:, None]],
                          [rgb(STIGMA_COLOR) * (0.55 + 0.45 * shade)[:, None], rgb(FILAMENT_COLOR), rgb(PISTIL_COLOR)],
                          mix(dark, bright, shade))
        order = np.lexsort((pos[ok, 2], cell[ok]))
        cell, color, part = cell[ok][order], color[ok][order], lily.anther_kind[ok][order]
        last = np.flatnonzero(np.append(cell[1:] != cell[:-1], True))
        count = np.diff(np.append(-1, last))
        cover = np.clip(count / max(1.0, float(np.percentile(count, 70))), 0.3, 1.0)
        soft = (part[last] == ANTHER_M) | (part[last] == STIGMA_M)
        alpha = fade * np.where(soft, ANTHER_BLEND * cover, 1.0)
        return cell[last], color[last], part[last], alpha.astype(np.float32)

    def _sparkle(self, color, kind, sparks, seconds: float, phase: float) -> None:
        for pos, chosen in sparks:
            twinkle = smoothstep(0.6, 1.0, 0.5 + 0.5 * np.sin(self.spark_rate[chosen] * phase + self.spark_offset[chosen]))
            twinkle = twinkle * smoothstep(self.spark_start[chosen], self.spark_start[chosen] + 0.3, seconds)
            self._star(color, kind, pos, twinkle)

    def _glitter(self, color, kind, seconds: float, phase: float) -> None:
        twinkle = smoothstep(0.55, 1.0, 0.5 + 0.5 * np.sin(self.glitter_rate * phase + self.glitter_offset))
        twinkle = twinkle * smoothstep(self.glitter_start, self.glitter_start + 0.3, seconds)
        drift = 0.012 * np.stack([np.sin(phase + self.glitter_offset), np.cos(phase + 2 * self.glitter_offset), 0 * self.glitter_offset], 1)
        self._star(color, kind, self.glitter_pos + drift.astype(np.float32), twinkle)

    def _star(self, color, kind, pos, twinkle) -> None:
        cell, ok = self._cells(pos)
        ok &= twinkle > 0.05
        cell, twinkle = cell[ok], twinkle[ok]
        col = cell % self.cols
        row = cell // self.cols
        arms = [(0, 0, 1.0)] + [(dx * reach, dy * reach, SPARK_ARM ** reach) for reach in (1, 2) for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))]
        for dx, dy, weight in arms:
            inside = (col + dx >= 0) & (col + dx < self.cols) & (row + dy >= 0) & (row + dy < self.rows)
            target = cell[inside] + dy * self.cols + dx
            spark = rgb(SPARK_COLOR) * (weight * twinkle[inside])[:, None]
            brighter = spark @ LUMA > color[target] @ LUMA
            color[target[brighter]] = np.maximum(color[target[brighter]], spark[brighter])
            kind[target[brighter]] = SPARK_M


def load_font(size: int, bold: bool = False) -> pygame.font.Font:
    return pygame.font.Font(pygame.font.match_font(FONT_NAMES, bold=bold), size)


class Painter:
    def __init__(self, width: int, height: int):
        self.k = width / WIDTH
        self.size = (width, height)
        self.canvas = pygame.Surface(self.size, 0, 32)
        size = max(MIN_CHAR_SIZE, round(CHAR_SIZE * self.k))
        font = load_font(size, BOLD)
        self.cell_w = font.size("0")[0]
        self.cell_h = max(1, round(size * LINE_HEIGHT))
        self.hud_font = load_font(max(11, round(HUD_SIZE * self.k)))
        self.scene = Scene(width, height, self.cell_w, self.cell_h)
        self.grid_size = (self.scene.cols * self.cell_w, self.scene.rows * self.cell_h)
        self.mask = pygame.Surface(self.grid_size, 0, 32)
        self._build_atlas(font)

    def _build_atlas(self, font: pygame.font.Font) -> None:
        chars = sorted(set(" " + "".join(RAMPS)))
        self.blank = chars.index(" ")
        self.atlas = np.zeros((len(chars), self.cell_w, self.cell_h), np.uint32)
        for i, ch in enumerate(chars):
            cell = pygame.Surface((self.cell_w, self.cell_h), 0, 32)
            glyph = font.render(ch, True, (255, 255, 255))
            cell.blit(glyph, (0, (self.cell_h - glyph.get_height()) // 2))
            ink = pygame.surfarray.array3d(cell)[:, :, 0] / 255.0
            fill = 0.0 if ch == " " else CELL_FILL
            self.atlas[i] = np.rint(255 * (fill + (1 - fill) * ink)).astype(np.uint32) * 0x010101
        self.ramp_len = np.array([len(r) for r in RAMPS])
        self.ramps = np.zeros((len(RAMPS), self.ramp_len.max()), np.int64)
        for i, ramp in enumerate(RAMPS):
            self.ramps[i, :len(ramp)] = [chars.index(c) for c in ramp]

    def draw(self, seconds: float) -> pygame.Surface:
        color, kind, emit, bloom, glow = self.scene.render(seconds)
        color = np.clip(color * BRIGHTNESS, 0, 255)
        light = color @ LUMA
        level = np.clip(light / 255.0 * CHAR_GAIN, 0, 0.999)
        char = self.ramps[kind, (level * self.ramp_len[kind]).astype(np.int64)]
        char[light < 7] = self.blank
        pixels = self.atlas[char.T].transpose(0, 2, 1, 3).reshape(self.grid_size)
        pygame.surfarray.blit_array(self.mask, pixels)
        tint = pygame.surfarray.make_surface(color.astype(np.uint8).transpose(1, 0, 2))
        tint = pygame.transform.scale(tint, self.grid_size).convert(self.mask)
        self.mask.blit(tint, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
        self.canvas.fill(BACKGROUND)
        self.canvas.blit(self._glow(emit), (0, 0))
        self.canvas.blit(self.mask, (0, 0), special_flags=pygame.BLEND_RGB_MAX)
        self._draw_hud(bloom, min(glow, 1.0), int((char != self.blank).sum()))
        return self.canvas

    def _glow(self, emit: np.ndarray) -> pygame.Surface:
        emit = emit.astype(np.float32)
        rows, cols = emit.shape[0] // 2 * 2, emit.shape[1] // 2 * 2
        half = emit[:rows, :cols].reshape(rows // 2, 2, cols // 2, 2, 3).mean(axis=(1, 3))
        wide = sum(gain * soft_glow(half, max(1, radius // 2)) for radius, gain in zip(GLOW_RADII[1:], GLOW_GAINS[1:]))
        light = GLOW_GAINS[0] * soft_glow(emit, GLOW_RADII[0])
        light[:rows, :cols] += np.repeat(np.repeat(wide, 2, axis=0), 2, axis=1)
        image = np.clip(rgb(BACKGROUND) + light, 0, 255).astype(np.uint8).transpose(1, 0, 2)
        return pygame.transform.smoothscale(pygame.surfarray.make_surface(image), self.grid_size)

    def _draw_hud(self, bloom: float, glow: float, letters: int) -> None:
        font, margin = self.hud_font, round(HUD_MARGIN * self.k)
        line = round(font.get_linesize() * 1.25)
        lines = ((USERNAME, HUD_COLOR),
                 (f"bloom {bloom:4.0%}   glow {glow:4.0%}", HUD_DIM),
                 (f"letters {letters:,}", HUD_DIM))
        top = self.size[1] - margin - line * len(lines)
        shadow = max(1, round(2 * self.k))
        for i, (s, color) in enumerate(lines):
            self.canvas.blit(font.render(s, True, BACKGROUND), (margin + shadow, top + i * line + shadow))
            self.canvas.blit(font.render(s, True, color), (margin, top + i * line))


class Exporter:
    MODES = {
        "lossless": ("libx264rgb", "rgb24", ["-qp", "0", "-preset", "veryfast"]),
        "social": ("libx264", "yuv420p",
                   ["-crf", "20", "-preset", "medium", "-movflags", "+faststart"]),
    }

    def __init__(self, mode: str):
        import imageio.v2 as imageio
        codec, pixfmt, params = self.MODES[mode]
        self.total = round((INTRO_SECONDS + LOOP_SECONDS) * FPS)
        self.index = 0
        script = Path(__file__).resolve()
        suffix = "" if mode == "social" else f"_{mode}"
        folder = script.parents[1] / VIDEO_FOLDER
        folder.mkdir(exist_ok=True)
        self.path = folder / f"{script.stem}{suffix}.mp4"
        self.temp = self.path.with_suffix(".part.mp4")
        self.writer = imageio.get_writer(str(self.temp), fps=FPS, codec=codec, quality=None,
                                         pixelformat=pixfmt, macro_block_size=2,
                                         ffmpeg_params=params)

    def step(self, painter: Painter) -> bool:
        canvas = painter.draw(self.index / FPS)
        self.writer.append_data(pygame.surfarray.array3d(canvas).swapaxes(0, 1).copy())
        self.index += 1
        if self.index < self.total:
            return False
        self.writer.close()
        self.temp.replace(self.path)
        return True

    def cancel(self) -> None:
        self.writer.close()
        self.temp.unlink(missing_ok=True)


def start_export(mode: str) -> Exporter | None:
    try:
        return Exporter(mode)
    except ImportError:
        print('Video kaydı için: py -m pip install "imageio[ffmpeg]"')
    except (OSError, RuntimeError) as err:
        print(f"Kayıt başlatılamadı: {err}")
    return None


def open_window(width: int, height: int) -> pygame.Surface:
    desk_w, desk_h = pygame.display.get_desktop_sizes()[0]
    fit = min(1.0, desk_w * 0.95 / width, desk_h * 0.88 / height)
    return pygame.display.set_mode((round(width * fit), round(height * fit)), pygame.RESIZABLE)


def fit_size(window: pygame.Surface, width: int, height: int) -> tuple[int, int]:
    w, h = window.get_size()
    fit = min(w / width, h / height)
    return max(160, round(width * fit)), max(284, round(height * fit))


def present(window: pygame.Surface, canvas: pygame.Surface, size: tuple[int, int]) -> None:
    if canvas.get_size() != size:
        canvas = pygame.transform.smoothscale(canvas, size)
    w, h = window.get_size()
    window.fill(BACKGROUND)
    window.blit(canvas, ((w - size[0]) // 2, (h - size[1]) // 2))
    pygame.display.flip()


def run_interactive(width: int, height: int) -> None:
    window = open_window(width, height)
    title = Path(__file__).name
    pygame.display.set_caption(title)
    painter = Painter(*fit_size(window, width, height))
    export_painter: Painter | None = None
    clock = pygame.time.Clock()
    seconds, paused = 0.0, False
    exporter: Exporter | None = None
    clock.tick()

    while True:
        for event in pygame.event.get():
            escape = event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE
            if event.type == pygame.QUIT or (escape and exporter is None):
                if exporter:
                    exporter.cancel()
                return
            if event.type != pygame.KEYDOWN:
                continue
            if escape:
                exporter.cancel()
                exporter = None
                pygame.display.set_caption(f"{title} - kayıt iptal edildi")
            elif exporter is None:
                if event.key == pygame.K_SPACE:
                    paused = not paused
                elif event.key == pygame.K_r:
                    seconds = 0.0
                elif event.key == pygame.K_s:
                    exporter = start_export("social" if event.mod & pygame.KMOD_SHIFT else "lossless")
                    if exporter is None:
                        pygame.display.set_caption(f"{title} - kayıt başlatılamadı (terminale bakın)")

        size = fit_size(window, width, height)
        if exporter:
            export_painter = export_painter or Painter(width, height)
            done = exporter.step(export_painter)
            pygame.display.set_caption(f"{title} - kayıt {exporter.index}/{exporter.total}")
            if done:
                print(f"Kaydedildi: {exporter.path}")
                pygame.display.set_caption(f"{title} - kaydedildi: {exporter.path.name}")
                exporter = None
            present(window, export_painter.canvas, size)
            clock.tick()
            continue

        dt = min(clock.tick(FPS) / 1000.0, 0.1)
        if not paused:
            seconds += dt
        if painter.size != size:
            painter = Painter(*size)
        present(window, painter.draw(seconds), size)


def run_export(width: int, height: int, mode: str) -> None:
    pygame.display.set_mode((1, 1), pygame.HIDDEN)
    exporter = start_export(mode)
    if exporter is None:
        raise SystemExit(1)
    try:
        painter = Painter(width, height)
        while not exporter.step(painter):
            print(f"\rkare {exporter.index}/{exporter.total}", end="", flush=True)
    except BaseException:
        exporter.cancel()
        raise
    print(f"\nKaydedildi: {exporter.path}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Duman içinde camdan ışıyan pembe lilyumlar")
    parser.add_argument("--scale", type=float, default=VIDEO_SCALE, help="tuval ölçeği (2 = 4K)")
    parser.add_argument("--export", choices=tuple(Exporter.MODES), help="tam döngüyü kaydet ve çık")
    args = parser.parse_args()
    if not 0.2 <= args.scale <= 4.0:
        parser.error("--scale 0.2 ile 4 arasında olmalı")
    width, height = (2 * round(v * args.scale / 2) for v in (WIDTH, HEIGHT))

    os.environ.setdefault("SDL_WINDOWS_DPI_AWARENESS", "permonitorv2")
    pygame.init()
    try:
        if args.export:
            run_export(width, height, args.export)
        else:
            run_interactive(width, height)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
