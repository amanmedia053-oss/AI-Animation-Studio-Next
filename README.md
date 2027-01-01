# AI Animation Studio Next

A code-first 3D animation system built around Blender and GitHub Actions.

## Current phase: foundation and validation

The first milestone validates the environment and creates a procedural Blender character asset without rendering frames or producing video.

### Principles
- Blender is the 3D scene and animation engine.
- Assets and motion are generated from code, not image-to-video.
- Validation is separate from rendering.
- No render job runs automatically.
- MP4 production remains disabled until the pipeline is implemented and explicitly authorized.

## Run validation

Open Actions → Foundation Validation → Run workflow. It installs Blender, checks Python, compiles source, runs tests and builds a .blend asset in background mode. It does not render or upload video.

## Layout
- blender/: procedural Blender asset builders.
- tools/: planning and validation utilities.
- tests/: fast unit tests.
- .github/workflows/: isolated validation workflow.

## Roadmap
1. Reproducible environment and no-render validation.
2. Detailed character geometry, hands, face, clothing, rigging and deformation checks.
3. Natural body mechanics and facial animation controls.
4. Procedural environments, props, cameras and cinematic lighting.
5. Narration, Pashto/Dari speech timing, visemes and captions.
6. Story-to-shot planning and timeline assembly.
7. Separately gated rendering, only after validation and explicit approval.

A milestone is complete only after its tests have actually passed.
