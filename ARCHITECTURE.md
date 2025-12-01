# PyAE Architecture Documentation

## Overview
PyAE is a desktop application for 2D/2.5D compositing and motion graphics, built using Python, PyQt6, and OpenGL. It follows a modular architecture separating data (Core), presentation (UI), and processing (Renderer/Engine).

## High-Level Modules

### 1. Core (`pyae/core`)
Contains the pure data models. These classes are serializable and UI-agnostic.
- **Project**: Root container. Holds a list of Compositions and Assets.
- **Composition**: Represents a timeline. Has resolution, FPS, duration, and a stack of Layers.
- **Layer**: Base class for all visual elements. Contains a Transform component and Effects list.
    - Subclasses: `FootageLayer`, `ShapeLayer`, `TextLayer`, `SolidLayer`, `NullLayer`.
- **Property**: Represents an animatable value (float, vec2, color). Holds keyframes.
- **Keyframe**: A single point in time with a value and interpolation info (linear, ease, etc.).

### 2. Engine (`pyae/engine`)
Manages the application state, playback, and coordination between Core and Renderer.
- **PlaybackController**: Handles `play`, `pause`, `stop`, `seek`. Manages the current time pointer.
- **RenderEngine**: The brain that traverses the composition at the current time, computes the state of all properties, and commands the Renderer to draw.
- **CacheManager**: (Future) Handles RAM caching of rendered frames.

### 3. Renderer (`pyae/renderer`)
Handles the actual OpenGL drawing.
- **GLContext**: wrapper for OpenGL context management.
- **Renderer**: Receives a list of "Renderables" (textures, quads, paths) and draws them to the framebuffer. Handles blending modes.
- **ShaderLoader**: Compiles and links GLSL shaders.
- **EffectPipeline**: Applies post-processing effects using ping-pong Framebuffer Objects (FBOs).

### 4. UI (`pyae/ui`)
The PyQt6 frontend.
- **MainWindow**: The application shell.
- **ViewportWidget**: A `QOpenGLWidget` that displays the output from the Renderer.
- **TimelineWidget**: Displays layers, tracks, and keyframes. Allows manipulation of time and properties.
- **PropertiesPanel**: Detail view for selected layer.
- **AssetsPanel**: Library of imported files.

### 5. IO (`pyae/io`)
- **Importer**: Loads images/video into usable memory/textures.
- **Exporter**: Renders the composition frame-by-frame and pipes it to FFmpeg for encoding.
- **ProjectSerializer**: Saves/Loads the Project object to/from JSON.

## Data Flow Diagram

```mermaid
graph TD
    UserInput --> UI
    UI -- Modify Data --> Core[Core Model]
    UI -- Control --> Engine
    Engine -- Read Data --> Core
    Engine -- Commands --> Renderer
    Renderer -- Draws to --> ViewportWidget
    Core -- Save/Load --> IO
```

## Rendering Pipeline

1. **Update Phase**: The Engine updates the `current_time`. All animated Properties in the active Composition calculate their current values based on Keyframes.
2. **Collection Phase**: The Engine traverses the Layer stack (bottom to top).
    - Checks visibility.
    - Computes global transforms (handling parent/child).
3. **Render Phase**:
    - Bind Composition Framebuffer.
    - Clear.
    - For each Layer:
        - If layer has effects:
            - Render Layer content to a temporary texture.
            - Apply Effects (ping-pong FBOs).
            - Blend resulting texture onto Composition Framebuffer.
        - Else:
            - Render Layer content directly to Composition Framebuffer with Blend Mode.
    - Blit Composition Framebuffer to Screen (Viewport).

## Class Structure (Key Classes)

**Property**
- `value`: current computed value
- `keyframes`: list of Keyframe objects
- `get_value_at_time(t)`: returns interpolated value

**Layer**
- `transform`: Dict of Properties (Position, Scale, Rotation, Opacity, AnchorPoint)
- `effects`: List of Effect objects
- `parent`: Reference to parent Layer

**Renderer**
- `render_composition(comp, time)`: Main entry point.

## Technology Stack
- **Language**: Python 3.10+
- **GUI**: PyQt6
- **Graphics**: PyOpenGL (Legacy/Modern hybrid approach for 2D simplicity)
- **Math**: NumPy
- **Video/Image**: OpenCV (decoding), FFmpeg (encoding), Pillow (static images)
