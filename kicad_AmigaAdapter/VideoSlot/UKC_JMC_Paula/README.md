# RGBtoHDMI + Paula Audio

**Rev 7**, modified by **Paul**, 8 December 2026.

Adds a right-angle Paula audio output to the Amiga video-slot adapter. The audio header points left and is labelled Audio. Rev 7 squares the JMC logo’s upper-right J corner and gives it equal 2 mm gaps from the top and left board edges. The aligned button headers and other component positions are retained.

- [Gerbers for JLCPCB](RGBtoHDMI_Paula_Rev7_Gerbers_PROTOTYPE.zip)
- [KiCad PCB](output/RGBtoHDMI_V1.1_Paula.kicad_pcb) · [KiCad project](output/RGBtoHDMI_V1.1_Paula.kicad_pro)
- [Front preview](output/RGBtoHDMI_Paula_Rev7_Preview.png) · [Rear preview](output/RGBtoHDMI_Paula_Rev7_Back.png)

## Wiring

Viewed from the component side, with the edge fingers down, the audio pins run **L–G–G–R from top to bottom**. The square pad is pin 1, Right, at the bottom.

| Pin | Signal | AmiGUS V13 input |
|---|---|---|
| 1, square | Right | J2 pin 1 |
| 2 | Ground | J2 pin 2 |
| 3 | Ground | J2 pin 3 |
| 4 | Left | J2 pin 4 |

Use a short cable and check its continuity by pin number. The published AUDIOT breakout has an L/R silkscreen/copper mismatch, so use the electrical pinout above. [Evidence and full wiring notes](docs/technical-notes.md#connection-to-amigus).

## Ordering

Upload the Gerber ZIP as a **2-layer FR-4 board, 1.6 mm thick, 1 oz copper**, with ENIG and gold fingers. Request a 30° bevel on the two insertion edges. Use the original V1.1 component list and add a 1 × 4, 2.54 mm right-angle header.

**Prototype, not hardware tested.** No additional design-rule findings were introduced, but inherited findings remain. Check module/cable clearance before ordering.

[Detailed manufacturing notes, checks and rebuild instructions](docs/technical-notes.md).

## Credits and licence

Based on [hoglet67/RGBtoHDMI](https://github.com/hoglet67/RGBtoHDMI), including Roger Lueder (Bloodmosher)'s V1.1 updates. Original notices and [GPL-3.0](LICENSE) are retained.

UK Computing and JMC logos identify this independent modification. They do not imply approval by the original contributors.
