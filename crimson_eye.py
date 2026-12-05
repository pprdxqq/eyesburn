from __future__ import annotations

import math
import random
import sys
import time
from functools import lru_cache

import numpy as np
import pygame

# EYESBURN — CRIMSON
# A procedural, mouse-aware ASCII eye rendered entirely with Python + Pygame.

WIDTH, HEIGHT = 1200, 720
COLS, ROWS = 120, 60
CELL_W, CELL_H = WIDTH // COLS, HEIGHT // ROWS
FPS = 60

BG = (5, 5, 7)
PALETTE = np.array([
    [5, 5, 8], [20, 13, 16], [47, 19, 25], [86, 27, 35],
    [132, 39, 49], [184, 67, 76], [220, 126, 128],
    [238, 190, 185], [246, 225, 214], [255, 246, 235],
], dtype=np.float32)
RAMP = "  .,:;irsXA253hMHGS#9B&@"

pygame.init()
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Eye : Crimson — ASCII Spherical Renderer")
clock = pygame.time.Clock()
font = pygame.font.SysFont("consolas", 12, bold=True)
small_font = pygame.font.SysFont("consolas", 13)
pygame.mouse.set_visible(True)

@lru_cache(maxsize=4096)
def glyph_surface(char: str, color: tuple[int, int, int]):
    return font.render(char, True, color)

def smoothstep(a, b, x):
    x = np.clip((x - a) / (b - a), 0.0, 1.0)
    return x * x * (3.0 - 2.0 * x)

def make_eye(t: float, mouse_x: float, mouse_y: float, lid_open: float,
             glitch: float):
    """Return luminance and RGB fields for a ray-like procedural eye surface."""
    x = np.linspace(-1.0, 1.0, COLS, dtype=np.float32)[None, :]
    y = np.linspace(-0.82, 0.82, ROWS, dtype=np.float32)[:, None]
    xx = np.broadcast_to(x, (ROWS, COLS))
    yy = np.broadcast_to(y, (ROWS, COLS))

    # Eye aperture: two curved lids whose opening changes during a blink.
    half_height = np.sqrt(np.clip(1.0 - (xx / 0.94) ** 2, 0, 1)) * 0.43
    aperture = np.abs(yy) < half_height * max(0.035, lid_open)
    edge_dist = half_height * max(0.035, lid_open) - np.abs(yy)
    lid_soft = smoothstep(-0.035, 0.055, edge_dist)

    # Mouse position drives a softly constrained iris target.
    target_x = (mouse_x - 0.5) * 0.48
    target_y = (mouse_y - 0.5) * 0.25
    drift_x = 0.018 * math.sin(t * 0.72)
    drift_y = 0.012 * math.sin(t * 0.47)
    ix, iy = target_x + drift_x, target_y + drift_y
    dx, dy = xx - ix, (yy - iy) * 1.28
    radius = np.sqrt(dx * dx + dy * dy)

    # Sclera with subtle organic grain and radial blood vessels.
    rng = np.random.default_rng(int(t * 18) % 100000)
    grain = rng.normal(0, 0.055, (ROWS, COLS)).astype(np.float32)
    sclera = 0.69 + 0.13 * np.sin(xx * 7 + yy * 3) + grain
    veins = np.maximum(0, np.sin(xx * 42 + np.sin(yy * 17) * 3 + t * 0.08))
    sclera -= veins * 0.10 * (1.0 - smoothstep(0.35, 0.85, radius))
    sclera *= 1.0 - smoothstep(0.42, 0.82, radius) * 0.28

    # Iris: concentric rings, fine radial fibers and a dark limbal boundary.
    iris_r = 0.335
    iris_mask = radius < iris_r
    angle = np.arctan2(dy, dx)
    fibers = (np.sin(angle * 79 + radius * 39 + np.sin(angle * 13) * 2.5)
              + 0.48 * np.sin(angle * 137 - radius * 61)
              + 0.25 * np.sin(angle * 211 + radius * 92))
    radial = 0.43 + 0.20 * np.sin(radius * 42) + 0.14 * fibers
    radial += 0.09 * np.sin(angle * 9 + t * 0.2)
    radial *= smoothstep(0.06, 0.15, radius)
    radial *= 1.0 - smoothstep(0.29, 0.34, radius) * 0.85
    iris = np.clip(radial, 0.12, 0.92)

    # Pupil with a tiny organic breathing effect.
    pupil_r = 0.105 + 0.012 * math.sin(t * 1.4)
    pupil = radius < pupil_r
    luminance = np.where(iris_mask, iris, sclera)
    luminance = np.where(pupil, 0.012, luminance)

    # Specular reflections.
    highlight1 = np.exp(-(((xx - ix + 0.075) / 0.035) ** 2
                          + ((yy - iy + 0.10) / 0.045) ** 2))
    highlight2 = np.exp(-(((xx - ix - 0.10) / 0.018) ** 2
                          + ((yy - iy - 0.07) / 0.022) ** 2))
    luminance = np.clip(luminance + highlight1 * 0.95 + highlight2 * 0.55, 0, 1)

    # Lid shadows, surrounding skin/ink and a faint vignette.
    luminance *= lid_soft
    outside = ~aperture
    lid_texture = 0.045 + 0.045 * np.sin(xx * 31 + yy * 17 + t * 0.15)
    lid_texture += grain * 0.35
    luminance = np.where(outside, np.clip(lid_texture, 0.005, 0.16), luminance)
    vignette = np.clip(1.0 - (xx * xx * 0.23 + yy * yy * 0.30), 0.45, 1.0)
    luminance *= vignette

    # Occasional horizontal signal tearing and RGB-channel separation.
    if glitch > 0:
        rows = np.arange(ROWS)[:, None]
        bands = (np.sin(rows * 0.71 + t * 9) > 0.94).astype(np.float32)
        shift = int(2 + glitch * 5)
        luminance = np.where(bands > 0, np.roll(luminance, shift, axis=1), luminance)
        luminance = np.clip(luminance + rng.normal(0, glitch * 0.10,
                                                   (ROWS, COLS)), 0, 1)

    # Crimson monochrome with occasional cold cyan interference.
    level = np.clip(luminance * 1.12, 0, 1)
    idx = np.clip((level * (len(PALETTE) - 1)).astype(int), 0, len(PALETTE) - 1)
    rgb = PALETTE[idx].copy()
    if glitch > 0.12:
        cyan = (np.sin(xx * 35 + yy * 19 + t * 8) > 0.88) & aperture
        rgb[cyan] = np.array([45, 190, 185], dtype=np.float32)
    rgb[~aperture] *= 0.55
    return luminance, rgb, aperture

def draw_ascii(surface, luminance, rgb):
    surface.fill(BG)
    ramp = RAMP
    for row in range(ROWS):
        for col in range(COLS):
            value = float(luminance[row, col])
            # Skip near-black background cells; preserve negative space.
            if value < 0.045:
                continue
            char_index = min(len(ramp) - 1, int(value * (len(ramp) - 1)))
            color = tuple(int(c) for c in rgb[row, col])
            char = ramp[char_index]
            surface.blit(glyph_surface(char, color),
                         (col * CELL_W, row * CELL_H))

def main():
    global screen
    start = time.perf_counter()
    running = True
    blink_start = -10.0
    manual_blink = False
    glitch_until = 0.0
    next_blink = random.uniform(3.5, 6.0)
    smooth_mouse = [0.5, 0.5]
    fullscreen = False

    while running:
        now = time.perf_counter() - start
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key in (pygame.K_ESCAPE, pygame.K_q):
                    running = False
                elif event.key == pygame.K_SPACE:
                    manual_blink = True
                    blink_start = now
                elif event.key == pygame.K_g:
                    glitch_until = now + 0.7
                elif event.key == pygame.K_f:
                    fullscreen = not fullscreen
                    if fullscreen:
                        screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
                    else:
                        screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
            elif event.type == pygame.MOUSEMOTION:
                pass

        mx, my = pygame.mouse.get_pos()
        sw, sh = screen.get_size()
        target = [mx / max(sw, 1), my / max(sh, 1)]
        smooth_mouse[0] += (target[0] - smooth_mouse[0]) * min(1, dt * 5)
        smooth_mouse[1] += (target[1] - smooth_mouse[1]) * min(1, dt * 5)

        # Natural blink every 3.5–6 seconds, with a quick easing curve.
        if now - blink_start > 0.22 and manual_blink:
            manual_blink = False
        if not manual_blink and now - blink_start > next_blink:
            blink_start = now
            next_blink = random.uniform(3.5, 6.0)
        blink_age = now - blink_start
        blink = 1.0
        if blink_age < 0.12:
            blink = 1.0 - 0.965 * math.sin((blink_age / 0.12) * math.pi / 2) ** 2
        elif blink_age < 0.24:
            blink = 0.035 + 0.965 * math.sin(((blink_age - 0.12) / 0.12) * math.pi / 2) ** 2

        glitch = max(0.0, min(0.55, (glitch_until - now) * 0.8))
        luminance, rgb, _ = make_eye(now, smooth_mouse[0], smooth_mouse[1],
                                     blink, glitch)
        draw_ascii(screen, luminance, rgb)

        # Minimal diagnostic overlay, matching the live-engine feel.
        overlay = pygame.Surface((WIDTH, 78), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 175))
        screen.blit(overlay, (0, HEIGHT - 78))
        status = f"[ENGINE] Eye : Crimson  //  3D Spherical Ink ASCII"
        controls = "SPACE blink  |  G glitch  |  F fullscreen  |  ESC quit"
        telemetry = (f"[RENDER] {clock.get_fps():05.1f} FPS  |  "
                     f"[MOUSE] x={smooth_mouse[0]:.2f} y={smooth_mouse[1]:.2f}  |  "
                     f"[GLYPHS] {COLS * ROWS:,}")
        screen.blit(small_font.render(status, True, (222, 105, 112)), (18, HEIGHT - 70))
        screen.blit(small_font.render(telemetry, True, (130, 180, 174)), (18, HEIGHT - 48))
        screen.blit(small_font.render(controls, True, (150, 145, 145)), (18, HEIGHT - 25))
        pygame.display.flip()

    pygame.quit()
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
