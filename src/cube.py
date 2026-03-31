from build123d import *
from ocp_vscode import show

# Create a 10x10x10 cube
cube = Box(10, 10, 10)

# Show in OCP CAD Viewer (VS Code extension)
show(cube)

# Also export files you can open anywhere
export_step(cube, "../exports/cube/cube.step")
export_stl(cube, "../exports/cube/cube.stl")

print("Exported cube.step and cube.stl")
