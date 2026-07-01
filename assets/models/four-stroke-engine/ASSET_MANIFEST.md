# Four Stroke Engine Asset Manifest

## Current Web Model

- File: `engine-reference-static.glb`
- Blender source: `engine-reference-static.blend`
- Generator script: `work/build_reference_static_engine.py`
- Purpose: static reference model for visual display in the webpage.
- Animation status: not animation-ready. It is marked as a static reference model and should not participate in `engineAnimation.js` mechanical animation.

## Legacy / Experimental Models

- `engine-teaching.glb`
- `engine-split.glb`
- `engine.glb`

These files are retained as experiment history or reference assets. They are not the current primary webpage model and should not be used as the main model unless the project direction is explicitly changed.

## Source / Reference Parts

- `parts/*.3MF`
- `four-stroke-assembly.stl`

The `parts` folder contains original split/reference part files. These files are not directly loaded by the running webpage.

## Boundary For Future Work

Use `engine-reference-static.glb` only for visual reference display. If mechanical animation is resumed, create or export a separate animation-ready model with stable part names, origins, and parent-child relationships.
