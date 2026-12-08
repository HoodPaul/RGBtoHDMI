# Amiga RGBtoHDMI with Paula audio

This fork adds a filtered Paula stereo output for the AmiGUS AMIGA INPUT to the Amiga video-slot adapter. Rev 5 labels the low-mounted right-angle header Paula Audio, retaining the same verified pinout. The left button header is aligned with the right, RPi/1 and Paula labels are refined, U3's reference is aligned with U2, and the title/credit is at the top centre. The UK Computing and JMC logo positions are retained.

- [Design, wiring and JLCPCB ordering notes](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/README.md)
- [Rev 5 Gerber ZIP](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/RGBtoHDMI_Paula_Rev5_Gerbers_PROTOTYPE.zip)
- [Editable KiCad PCB](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/RGBtoHDMI_V1.1_Paula.kicad_pcb)
- [Layout verification](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/verification.json)
- [AUDIOT silkscreen/copper pinout check](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/audiot-pinout-check.json)

**Prototype: not hardware tested.** No extra DRC findings were introduced, but the inherited findings in the original board remain. Check the installed module and mating cable clearance before ordering. The left button header moves down by 0.86868 mm with a local signal-stub reroute. Other original component positions, the Raspberry Pi connector, mounting holes and outline are preserved.

![Rev 4 board preview](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/RGBtoHDMI_Paula_Rev5_Preview.png)

The rear carries copper routing and ground planes, with no rear components or printed artwork. [Rear preview](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/RGBtoHDMI_Paula_Rev5_Back.png).

Based on work by [hoglet67](https://github.com/hoglet67/RGBtoHDMI), including Roger Lueder (Bloodmosher)'s V1.1 video-slot adapter updates. The upstream history and GPLv3 licence are retained. The unmodified V1 hardware files are still in their original directory.

---

# RGBtoHDMI

The RGBtoHDMI interface converts the "digital" RGB video signal from
the BBC Micro or Electron to HDMI compatible with most modern
TV/Monitors. The interface comprises a Raspberry Pi Zero and a
specially designed Hat containing a small CPLD. Custom firmware on the
Raspberry Pi, in conjunction with the CPLD, is able to correctly
sample each of the Beeb's video modes to give a pixel-perfect
rendition.

For more information, see the project [Wiki](../../wiki).
