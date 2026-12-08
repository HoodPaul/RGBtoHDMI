# Amiga RGBtoHDMI with Paula audio

This fork adds a filtered Paula stereo output for the AmiGUS AMIGA INPUT to the Amiga video-slot adapter. Rev 3 retains the low-mounted right-angle header pointing opposite to the Denise jumper. The UK Computing logo is at the bottom left and JMC at the top left, with matching regular Denise labels and no separate branding/revision caption.

- [Design, wiring and JLCPCB ordering notes](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/README.md)
- [Rev 3 Gerber ZIP](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/RGBtoHDMI_Paula_Rev3_Gerbers_PROTOTYPE.zip)
- [Editable KiCad PCB](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/RGBtoHDMI_V1.1_Paula.kicad_pcb)
- [Layout verification](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/verification.json)

**Prototype: not hardware tested.** No extra DRC findings were introduced, but the inherited findings in the original board remain. Check the installed module and mating cable clearance before ordering. The original component positions, pads, tracks, mounting holes and outline are preserved.

![Rev 3 board preview](kicad_AmigaAdapter/VideoSlot/UKC_JMC_Paula/output/RGBtoHDMI_Paula_Rev3_Preview.png)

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
