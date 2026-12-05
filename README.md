# EYESBURN — Eye: Crimson

A real-time procedural ASCII eye inspired by the supplied reference video. The eye is generated mathematically in Python: no pre-rendered image or video is used.

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB)
![Renderer](https://img.shields.io/badge/Renderer-Pygame-7BA13B)
![Style](https://img.shields.io/badge/Style-Crimson%20ASCII-9D2933)

## Features

- Procedural spherical eye with layered sclera, iris, radial fibers, pupil and highlights
- Dense character rendering using a luminance-to-glyph ramp
- Crimson / black / bone-white palette with cyan glitch interference
- Mouse-driven pupil tracking with smooth motion
- Automatic and manual blinking
- Glitch bursts, organic grain and animated iris detail
- Live FPS and renderer telemetry

## Run locally

Python 3.10 or newer is recommended.

```bash
python -m venv .venv
```

Activate the environment:

**Windows**
```powershell
.venv\Scripts\Activate.ps1
```

**macOS / Linux**
```bash
source .venv/bin/activate
```

Install and launch:

```bash
pip install -r requirements.txt
python crimson_eye.py
```

## Controls

| Key / Input | Action |
|---|---|
| Move mouse | Eye tracks the cursor |
| `SPACE` | Trigger a blink |
| `G` | Trigger a glitch burst |
| `F` | Toggle fullscreen |
| `ESC` / `Q` | Exit |

## How it works

The renderer builds a 2D sampling grid and evaluates an eye aperture, spherical iris, radial fiber field, pupil, reflections, lid shading and procedural noise. Each sample's luminance selects a character from an ASCII ramp. The selected glyph is drawn in a quantized crimson palette.

The eye is generated frame-by-frame with NumPy and drawn with Pygame. The reference aesthetic is recreated procedurally rather than by displaying a static asset.

## Project structure

```text
eyesburn/
├── crimson_eye.py
├── requirements.txt
├── LICENSE
└── README.md
```

## License

MIT. See [LICENSE](LICENSE).
