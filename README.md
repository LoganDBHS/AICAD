# AICAD

Parametric 3D CAD models built with [build123d](https://github.com/gumyr/build123d) in Python. Designed for 3D printing.

## Models

### Cube (`src/cube.py`)
Simple 10x10x10mm test cube. Good for verifying your setup works.

### Raspberry Pi 5 Case (`src/rpi5_case.py`)
Two-piece snap-fit case for the Raspberry Pi 5.
- Bottom tray with M2.5 standoffs and port cutouts (USB-C, HDMI x2, Ethernet, USB x4, microSD, GPIO, CSI/DSI)
- Lid with friction-fit lip and ventilation grid

### Roulette Table (`src/roulette.py`)
European roulette table with separate wheel and base.
- Wheel: 300mm diameter, 37 pockets, ball track, deflectors, center hub
- Table: 700x400mm with tapered legs, felt recess, wheel well, chip rails

### Pi 5 Component Bracket (`src/pi_bracket.py`)
L-shaped mounting bracket for a Raspberry Pi 5 + peripherals:
- **Base plate**: Pi 5 with M2.5 standoffs (5mm clearance for SD card)
- **Camera** (InnoMaker IMX296): Back of panel, 8mm bosses for FFC ribbon cable
- **OLED** (HiLetgo 0.96" SSD1306): Front of panel, 14mm bosses for pin header + wires
- **Speaker** (Gikfun 2" 4ohm): Through-hole mount with front grille and 22mm rear housing
- GPIO relief notch, CSI cable slot, wire routing channels

## Setup

```bash
# Create and activate virtual environment
python -m venv .venv
.venv\Scripts\activate        # Windows
# source .venv/bin/activate   # Linux/Mac

# Install dependencies
pip install build123d ocp-vscode
```

Install the **OCP CAD Viewer** extension in VS Code for live 3D preview.

## Usage

```bash
cd src
python cube.py           # test your setup
python pi_bracket.py     # see the bracket in OCP viewer
```

Each script:
1. Builds the model using build123d
2. Sends it to OCP CAD Viewer (`show()`)
3. Exports STL + STEP to `exports/<project>/`

## Project Structure

```
AICAD/
├── src/                    # Python CAD scripts
├── exports/                # STL + STEP output files
│   ├── cube/
│   ├── rpi5_case/
│   ├── roulette/
│   └── pi_bracket/
├── renders/                # Verification images
│   ├── pi_bracket_v1/
│   ├── pi_bracket_v2/
│   └── pi_bracket_assembly/
├── CLAUDE.md               # AI assistant project instructions
└── README.md
```

## License

MIT
