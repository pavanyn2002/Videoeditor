# Developer Guide

## Coding Standards
- Use Python 3.10+ type hinting where possible.
- Follow PEP8 style.
- Separate UI from Logic (MVC pattern).
- Core classes should have no dependencies on PyQt or OpenGL.

## Adding a New Layer Type
1. Inherit from `BaseLayer` in `pyae/core/layer.py`.
2. Add specific properties (e.g., `TextProperty` for text layers).
3. Update `pyae/engine/render_engine.py` to handle drawing of this new type.
4. Add UI controls in `pyae/ui/properties_panel.py`.

## Adding a New Effect
1. Inherit from `BaseEffect` in `pyae/effects/base_effect.py`.
2. Implement `init_gl` (if needing shaders) and `apply`.
3. `apply` receives an input texture ID and returns an output texture ID.

## Rendering Pipeline
1. `RenderEngine` iterates layers from bottom to top.
2. For each layer:
   - Calculates Transform Matrix (T*R*S).
   - Draws layer content to FBO (if effects present) or directly to main framebuffer.
   - Applies effects in chain.
   - Blends result to main framebuffer.

## Unit Testing
- Core logic should be tested with `unittest` or `pytest`.
- Run tests: `python -m unittest discover tests`
