# AICAD — Parametric 3D CAD with Python

## Stack
- **build123d** — Python CAD framework (algebra mode preferred)
- **ocp_vscode** — VS Code live 3D viewer (`from ocp_vscode import show`)
- **VTK** — offscreen rendering for verification PNGs

## Project structure
```
src/              Python source files (one per model)
exports/<name>/   STL + STEP outputs per project
renders/<name>/   Verification PNGs
```

## Conventions
- Use `from build123d import *` with algebra mode (`Pos`, `Rot`, `Box`, `Cylinder`, etc.)
- Export both `.stl` (3D printing) and `.step` (CAD interchange)
- Export paths: `../exports/<project>/<filename>` (scripts run from `src/`)
- Use `show()` with `names=`, `colors=`, `alphas=` for multi-part assemblies
- All dimensions in millimeters

## When creating new models
1. Research real component dimensions (datasheets, Amazon listings, official drawings)
2. Account for physical clearances: pin headers, connectors, solder joints, tolerances (0.3–0.5mm)
3. Create ghost/phantom components in assemblies to verify fit
4. Render verification PNGs from multiple angles using VTK offscreen
5. Color-code components in assembly views

## Running
```bash
cd src
python <model>.py    # opens in OCP CAD Viewer + exports STL/STEP
```
Requires VS Code with "OCP CAD Viewer" extension running.
