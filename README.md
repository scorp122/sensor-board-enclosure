# 3D-printable enclosure for a 50 x 30 mm sensor PCB

[![CI](https://github.com/scorp122/sensor-board-enclosure/actions/workflows/ci.yml/badge.svg)](https://github.com/scorp122/sensor-board-enclosure/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

![Exploded view: base, PCB and lid](images/exploded.png)

Two parts, base and lid, closed with four M2 screws. The same screws hold the PCB.
Outside size when closed: 55 x 35 x 18.6 mm.

- **Parametric:** change a dimension at the top of [`cad/model.py`](cad/model.py) and rebuild
- **Checks itself:** every build tests for collisions with the PCB, connector, plug and screws, and stops if something does not fit
- **Prints without supports**, both parts already in print orientation

| Closed | Base | Lid |
|---|---|---|
| ![Closed enclosure](images/closed.png) | ![Base](images/base.png) | ![Lid](images/lid.png) |

> **Not test-printed yet.** The pictures are computer renders. Real fit, screw grip and
> strength are untested. Print one set and try it before making more.

## Files

- `out/base.step`, `out/base.stl`
- `out/lid.step`, `out/lid.stl`
- `cad/model.py`: CadQuery source, with all dimensions as parameters at the top
- `tools/build.py`: builds, checks and exports both parts
- `tools/render.py`: makes the pictures

GitHub shows the STL files in 3D: [base](out/base.stl), [lid](out/lid.stl).

Units are millimetres. Both parts are already in print orientation, so the lid
is upside down compared with its assembled position.

## Printing

| Setting | Suggested value |
|---|---|
| Material | PETG |
| Nozzle / layer | 0.4 mm / 0.2 mm |
| Perimeters | 3-4 |
| Infill | 30% |
| Supports | none |
| Base | floor on the bed |
| Lid | outer face on the bed, posts up |

The top edge of the USB opening is a 13 mm bridge and may sag slightly.

## Screws

4 x M2 x 12 mm self-tapping, 90 degree countersunk, head about 3.8 mm in
diameter. The 12 mm is the overall length including the head. Calculated thread
engagement in the lid posts is about 6 mm.

Do not use longer screws: only 1.5 mm is free between the tip and the end of the hole.

## Assembly

1. Put the PCB on the four standoffs in the base, with USB-C facing the opening.
2. Put the lid on. Its posts rest on the PCB around the mounting holes.
3. Hold the parts together, turn them over and insert the screws from below.
4. Tighten gently and evenly. Too much force strips the plastic.

A gap of about 0.2 mm between base and lid is intended, so that the posts clamp
the PCB before the rim touches.

## Given in the specification

PCB 50 x 30 x 1.6; four 2.2 mm holes 3 mm from the edges; 8 mm of components
above; 2 mm of pins below; USB-C 9 x 3.3 mm on top of the PCB, centred on one
30 mm side.

## Assumed: please check

- **Free space at the mounting holes:** a 5.5 mm circle around each hole has no
  components or pins, on both sides of the PCB.
- **USB-C position:** the connector is flush with the PCB edge or sticks out by
  no more than 0.5 mm. With more overhang the PCB cannot drop straight in.
- **Cable plug:** the plug body is no larger than 12.35 x 6.5 mm. The opening is
  13 x 7 mm right through the wall, so a plug of this size can reach a flush
  connector. For a larger plug, increase `USB_RECESS_W` and `USB_RECESS_H` and
  rebuild (see below).
- **No other openings** (buttons, LEDs, cables) and no wall mounting.

| Assumed dimension | mm |
|---|---|
| Walls, floor, lid | 2.0 |
| PCB to wall, per side | 0.5 |
| Corner radius, outside / inside | 3.0 / 1.0 |
| Standoffs | 5.0 dia x 3.0 high, 2.4 hole |
| Countersink | 4.2 dia, 0.4 straight, then 45 degrees |
| Lid posts | 5.0 dia x 10.0 long |
| Pilot holes | 1.7 dia x 7.5 deep |
| Lid lip | 1.5 high x 1.2 thick, 0.2 clearance per side |
| Gap between rim and lid | 0.2 |
| USB opening, through the wall | 13.0 x 7.0, corner radius 1.0 |
| Vents | 6 slots, 2.0 x 16.0, 4.0 pitch |

If the screws are too tight or too loose in your print, adjust `PILOT_D` and
rebuild. The vents give no protection against water or dust.

## Rebuild after changing a dimension

You need Python 3.11 or newer. Edit the parameters at the top of `cad/model.py`, then
run this in the project folder:

```
pip install -r requirements.txt
python tools/build.py
```

This overwrites the STEP and STL files in `out/`. If a value does not work, the
model stops with an "Enclosure check failed" message and exports nothing. The build
also confirms that each part is one valid, watertight solid.

## About this project

A demo project, not client work. Built with [Claude](https://claude.com/claude-code) and automated geometry
checks. More about me: [github.com/scorp122](https://github.com/scorp122)

## License

[MIT](LICENSE)
