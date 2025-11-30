# PyAE - Vibe Coder Edition

PyAE is a modular, desktop-based 2D/2.5D compositing and animation tool written in Python, designed to be a simpler, open-source alternative to Adobe After Effects.

## Features (Phase 1)
- **Composition System**: Projects, Compositions, Layers.
- **Layer Support**: Solid Layers, Footage (Video/Image) Layers.
- **Animation**: Keyframe-based animation for Position, Scale, Rotation, Opacity.
- **Rendering**: Real-time OpenGL preview.
- **UI**: Timeline, Property Inspector, Viewport.
- **Playback**: Play/Pause, Seek, Loop.

## Architecture
- **Core**: Pure Python data models (Project, Composition, Layer).
- **Renderer**: PyOpenGL-based engine.
- **UI**: PyQt6 widgets.

## Installation

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python main.py
   ```

## Controls
- **Space**: Play/Pause
- **Timeline Click**: Seek
- **Property Panel**: Edit layer properties (Position, Scale, etc.)

## Project Structure
- `pyae/core`: Data models.
- `pyae/renderer`: OpenGL rendering logic.
- `pyae/engine`: Playback and coordination.
- `pyae/ui`: PyQt6 user interface.
- `pyae/io`: Import/Export handles.
- `pyae/effects`: Effect implementations.
