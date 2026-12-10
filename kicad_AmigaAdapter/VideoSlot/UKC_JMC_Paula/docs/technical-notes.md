# Technical notes: RGBtoHDMI + Audio, Rev 8

Modified for Paul, 10 December 2026. Rev 8 changes the top silkscreen title to **RGBtoHDMI + Audio**, with **Based on work by hoglet67** retained beneath it. The text position and font are unchanged. Only the title on the front silkscreen changes from Rev 7; all copper, drill positions, component pads, audio pin assignments, logos and the board outline are retained.

The audio connector is now a right-angle 1 × 4 header with a vertical pad row and pins pointing left, in the same direction as the Denise jumper. It stays low on the board to keep the cable clear of the HDMI output. The UK Computing logo is at the bottom left, with the corrected JMC logo at the top left, using equal 2.00 mm edge gaps. The separate UK Computing wording and revision/date caption have been removed. Both Denise labels use the same regular font style, size and stroke width. The credit reads **Based on work by hoglet67** and is now at the top centre. RPi/1 uses 1.0 mm regular lettering, the L/G/G/R labels and Audio caption use matching 270° lettering on the clear right side of the header, the numbered pin legend is removed, and the U3 reference is aligned vertically with U2.

**Status: prototype fabrication files.** The new audio connections pass the comparison against the original layout, with no additional DRC findings and no unrouted connections. The original design's findings in current KiCad remain. This board has not been manufactured, fitted or tested for audio noise. Check the new header against your fitted module before ordering.

## What changed

A single right-angle 4-pin, 2.54 mm through-hole header, JPAULA1, has been added in the unused rear area of the RGBtoHDMI card. Two short 0.50 mm tracks carry the existing filtered stereo audio from the analogue video-slot bank. Both middle pins are ground, joined by 0.75 mm copper and connected to the existing ground pours with two new 0.80/0.40 mm stitching vias. Both branding footprints contain silkscreen only and have no electrical connections.

The original left button header, JButton2, is moved down by 0.86868 mm to align its pad rows with JButton1. Its two drill positions move with it. One short original signal stub is replaced by two 0.25 mm segments returning to the original routing anchor. The other 15 original footprints, including the Raspberry Pi connector and mounting holes, retain their positions and pad dimensions. The other 415 original tracks/vias and all 12 outline segments are retained. Board thickness remains 1.6 mm. The ground zones have been refilled with KiCad 10.0.8.

The physical card-edge geometry is unchanged. Only the two newly used analogue contacts have been renamed logically from 3/4 to A3/A4 in the editable PCB, because the original footprint uses the same 1–36 numbering for both connector banks. This prevents confusion with the separate digital R1/R2 contacts.

## Connection to AmiGUS

This is an analogue **Paula output** from the RGBtoHDMI card, intended to connect to the **AMIGA INPUT / J2** on AmiGUS. It does not inject audio into HDMI.

Viewed from the component side, with the edge fingers down and rear bracket holes at the right, the new header reads **L G G R** from top to bottom. The square pad is pin 1, R, at the bottom of the vertical row. When the board is rotated anticlockwise so the vertical Audio caption is upright, this appears as L–G–G–R from left to right. Viewing from the opposite face also reverses the apparent order. The copper layer used for a trace does not determine its audio channel.

| New header pin | Signal | Source on video slot | Destination on AmiGUS V13 |
|---|---|---|---|
| 1, square pad | Right | Original analogue bank, contact 4; front copper | J2 pin 1, AUD_AMI_IN_R |
| 2 | Ground | Existing common ground planes | J2 pin 2 |
| 3 | Ground | Existing common ground planes | J2 pin 3 |
| 4 | Left | Original analogue bank, contact 3; back copper | J2 pin 4, AUD_AMI_IN_L |

The pin numbers above have been checked against the published AmiGUS V13 input schematic and the actual AUDIOT copper routing. The published AUDIOT files contain an internal silkscreen/copper discrepancy, and the photograph agrees with that published silkscreen:

| AUDIOT header pad | Printed label | Actual copper connection | Electrical channel |
|---|---|---|---|
| 1, square | L | Original video-slot contact 4, front copper, FLTRIGHT | Right |
| 4, round | R | Original video-slot contact 3, back copper, FLTLEFT | Left |

The outer L/R labels on AUDIOT therefore appear reversed relative to its copper. This is not explained by a different photograph, rotation or viewing side. The continuous copper paths were checked from header pad 1 at (35.525, 14.700) mm to contact 4 at (43.065, 25.000) mm, and header pad 4 at (43.145, 14.700) mm to contact 3 on the opposite copper face. See output/audiot-pinout-check.json for the recorded evidence.

Our board uses the electrical signal names: square pin 1 is Right and pin 4 is Left. For the published AmiGUS V13 J2 input, connect header pin 1 to J2 pin 1, 2 to 2, 3 to 3 and 4 to 4. **Check the actual cable continuity by pin number; do not use the old AUDIOT printed L/R labels or wire colours as the sole reference.** A lead that exchanges the outer pins swaps stereo channels.

The extension-bank raw audio contacts 33 and 35 are deliberately unused. The selected filtered outputs match the published AUDIOT signal sources and preserve the Amiga's normal output filtering and software control. No extra capacitors, resistors or filters have been inserted into the audio path.

## Header position and clearance

JPAULA1 is on the front / component side. Pin centres in the KiCad coordinate system are:

| Pin | X (mm) | Y (mm) |
|---|---:|---:|
| 1, R | 215.00 | 102.62 |
| 2, G | 215.00 | 100.08 |
| 3, G | 215.00 | 97.54 |
| 4, L | 215.00 | 95.00 |

The footprint is KiCad’s standard right-angle 1 × 4 header, with 6 mm horizontal pins, 1.00 mm finished drill and 1.70 mm pads. The body and pin tips point left on the component side. The connector outline extends approximately to X = 204.85 mm, clear of the original rear mounting holes. The row centre remains at (215.00, 98.81) mm. Turning the header reverses its physical pin order from Rev 5; check the square pin-1 marker when fitting the cable. It is outside the expected standard Raspberry Pi Zero board envelope. The standard right-angle header body is represented on the silkscreen. No dimensions have been supplied for another plug-in module or the installed mating cable plug, so those final clearances require a physical check. A 1:1 print from KiCad is useful for this check; the PNG preview is not to scale.

## Audio wiring

Use a short cable. Prefer two twisted pairs, Left with its adjacent ground and Right with its adjacent ground. Keep the cable clear of the Pi, clock circuits, switch-mode supplies and power wiring. Both ground pins are common, as on the AmiGUS input. Do not connect either signal pin to a power rail or a Raspberry Pi GPIO pin.

The short traces, existing ground pours and local ground stitching aim to limit pickup. Actual noise, channel separation and frequency response have not been measured. No claim of an audible improvement over AUDIOT is made.

## JLCPCB upload and ordering

Upload **RGBtoHDMI_Paula_Rev8_Gerbers_PROTOTYPE.zip** directly. It contains both copper layers, both solder masks, both silkscreens, paste layers, the outline, a Gerber job file and metric Excellon drill files. The empty NPTH file is intentional: the upstream mounting holes are plated, and that has been preserved.

| Setting | Value / instruction |
|---|---|
| Board type | Single PCB, FR-4 |
| Layers | 2 |
| Thickness | 1.6 mm, matching the original |
| Copper | 1 oz |
| Nominal outline bounding box | 152.01646 × 57.57418 mm, unchanged |
| Finish | ENIG for the board; select gold fingers for the edge contacts |
| Gold fingers | Yes; identify both long lower contact sections |
| Edge bevel | Ask for 30° on the two insertion edges only; retain the original outline and key gap |
| Solder mask colour | Your choice |
| Impedance control | Not required for the added analogue audio traces |
| Assembly | Bare PCB unless separately arranging the original component assembly |

Use the original RGBtoHDMI BOM for the unchanged circuitry and add the new 1 × 4, 2.54 mm header. No pick-and-place or assembly BOM is supplied with this change. Review JLCPCB's rendered copper, mask, drills and bevel positioning before paying. The manufacturer may require review of the inherited fine-pitch solder-mask openings; do not authorise changes to the connector positions or outline.

JLCPCB's published 1 oz track/spacing capability is finer than the upstream board's two reported 0.175 mm gaps, but that does not replace their fabrication review. The added audio tracks are substantially wider and have no new reported clearance violations.

## Verification and inherited findings

The untouched legacy file produced 99 findings when first opened in KiCad 10.0.8. A like-for-like baseline, upgraded and refilled in the same version, has 91. The finished modified board also has exactly those same 91 findings, and no additional ones:

| Current KiCad finding | Baseline | Modified |
|---|---:|---:|
| Copper clearance, 0.175 mm versus original 0.200 mm rule | 2 | 2 |
| Thermal connections with one spoke versus current two-spoke rule | 12 | 12 |
| Joined fine-pitch solder-mask openings | 51 | 51 |
| Tiny dangling original track stubs | 2 | 2 |
| Silkscreen near original board edges | 7 | 7 |
| Original footprint library availability warnings | 16 | 16 |
| Original silkscreen clipped by solder mask | 1 | 1 |
| Unconnected items | 0 | 0 |

These are retained findings, not a clean whole-board DRC pass. The reports and an automated immutable-layout check are supplied. Existing artwork has not been redesigned to remove them.

Before installing, check the unpowered bare board for continuity from header 1 to analogue contact 4, header 4 to analogue contact 3 and both middle pins to ground. Verify no L/R/G shorts. Then check cable pinout and module clearance. Test both stereo channels and listen for noise with the Pi operating before treating this as a proven revision.

## Branding

The UK Computing and JMC artwork is confined to the front silkscreen, with no pads or electrical connections. The JMC CAD conversion applies the requested square upper-right J corner while retaining its lower curve and the M/C contours. The supplied raster asset remains as source material. Printed artwork has a 2.00 mm gap from each of the top and left outline centre lines; the nominal 20 mm logo width is retained. It identifies this independent modification. Original project credits, modification notices and the GPLv3 licence are retained; upstream endorsement is not claimed. Use branding that you own or have permission to use.

## Source and reproduction

The editable PCB is RGBtoHDMI_V1.1_Paula.kicad_pcb, saved with KiCad 10.0.8. The GitHub design directory includes the original RGBtoHDMI board/schematic files, modification script, supplied logo artwork and conversion helper, verification script, DRC reports, preview and the project licence. The original upstream schematic is reference material and does **not** include JPAULA1; use the wiring table above for the new circuitry. Do not forward-annotate the unmodified legacy schematic into the modified PCB.

Paths in this guide are relative to the board directory. The scripts expect its original/, work/ and output/ layout. Run the preparation and exports documented in work/rebuild.sh using the system Python with pcbnew available.

Upstream RGBtoHDMI hardware attribution is preserved on the board. The board retains the credit Based on work by hoglet67. The revision is recorded in the files rather than a revision/date caption on the silkscreen. The change does not copy the AUDIOT PCB artwork or modify the AmiGUS card.

Sources checked on 8 December 2026:

- [RGBtoHDMI V1.1 source directory](https://github.com/hoglet67/RGBtoHDMI/tree/master/kicad_AmigaAdapter/VideoSlot/V1)
- [RGBtoHDMI board source at its latest board-file commit](https://github.com/hoglet67/RGBtoHDMI/blob/bcb667f1c2a1aa745d266eb31664b4c39c3d6638/kicad_AmigaAdapter/VideoSlot/V1/videoslotadapter.kicad_pcb)
- [AmiGUS V13 schematic, sheet 3, J2](https://github.com/necronomfive/AmiGUS-pub/blob/main/PCB/AmiGUS/Schematics/AmiGUS_Schematics_V13.pdf)
- [Published AUDIOT Gerbers, U1 contacts 3/4 and J1](https://github.com/necronomfive/AmiGUS-pub/blob/main/PCB/AmiGUS/Gerbers/Audiot/AmiGUS_Audiot.zip)
- [Commodore A500/A2000 Technical Reference Manual, video slot audio and pinouts](https://amiga.net.au/files/Tech_Amiga/Commodore_A500-A2000_Technical_Reference_Manual.pdf)
- [JLCPCB manufacturing capabilities](https://jlcpcb.com/capabilities/Capabilities)
- [JLCPCB gold-finger and bevel guidance](https://jlcpcb.com/help/article/jlcpcb-gold-fingers)

Licence: GNU GPL version 3, as supplied by the RGBtoHDMI repository. See the repository LICENSE file.

## Back of the board

There are no components, printed text or logos on the rear. The rear copper includes digital routing, the left Paula audio trace and ground pours. The bottom silkscreen Gerber is supplied for completeness but has no printed artwork. See output/RGBtoHDMI_Paula_Rev8_Back.png for the rear preview.

## Revision and contributor credit

Rev 2 introduced the low-mounted right-angle Paula connector. Rev 3 updated the front branding and Denise lettering. Rev 4 moves JButton2 down by 0.86868 mm, preserving its pin assignments and rerouting only its short signal stub. Its two pad rows now share Y = 67.61988 mm and Y = 70.15988 mm with the right button connector. The Button caption also follows the new alignment.

Rev 4 also reduces RPi/1 to the regular 1.0 mm font, rotates each Paula pin label by 90°, removes the separate numbered legend, aligns the U3 reference with U2 and moves the title/credit to the top centre. The logo positions from Rev 3 remain. See output/rev8-layout-check.json and output/verification.json for the checked changes and retained upstream DRC findings.

The base board is the V1.1 video-slot adapter in hoglet67/RGBtoHDMI, including Roger Lueder (Bloodmosher)'s V1.1 updates. All original project history and the repository licence are retained in [HoodPaul/RGBtoHDMI](https://github.com/HoodPaul/RGBtoHDMI). The changes are stored separately from the untouched upstream V1 directory under kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula.

Rev 5 uses the requested title-case caption **Paula Audio**. Capital letters are a silkscreen styling choice. Pin 1 remains Right, pins 2/3 Ground and pin 4 Left, matching the published AmiGUS V13 input and current AUDIOT Gerbers. The photograph matches the published AUDIOT silkscreen; it is that silkscreen which disagrees with the published copper mapping. Verify actual pin-number continuity rather than relying on the AUDIOT printed L/R labels.

Rev 6 turns JPAULA1 by 180° and shortens its caption to **Audio**. The existing four drill centres are retained, with square pin 1 now at the bottom. Only the audio signal routes and associated header/pin silkscreen change from Rev 5; the other footprint positions, pads, tracks and board outline are retained.

Rev 7 corrects the JMC J’s upper-right corner to square and sets equal 2.00 mm top/left printed-ink margins. Only that logo’s front silkscreen changes; the Rev 6 left-pointing Audio header and all electrical and mechanical geometry are retained.

Rev 8 changes only the top title from **RGBtoHDMI V1.1 + Paula** to **RGBtoHDMI + Audio**. The hoglet67 credit, title placement and font are retained. The PCB source outside that title string and every fabrication file other than the front silkscreen are byte-identical to Rev 7.
