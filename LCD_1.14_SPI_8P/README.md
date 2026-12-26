# 1.14" IPS LCD, 135x240, ST7789, 8-pin SPI

KiCad symbol, footprints and 3D models for the bare LCD with an 8-pin, 0.5 mm pitch FPC tail.
Made for KiCad 10. Public domain (CC0): use, change or sell it, no credit needed.

![3D views](images/footprints_3d.png)

## Before ordering a PCB

- Set the KiCad board thickness to match the footprint (0.8 or 1.6 mm)
- Sellers can ship different variants of this LCD: compare yours with `Print_check_1to1.pdf`, printed at 100 %,
  and with the pinout below
- The tail goes 2.1 mm into the connector, as in Omron's drawing

The drawings used are for the EastRising ER-TFT1.14-2 and HX-Display 0114B001. They match the
product photos, but no drawing was found for the FPC marked `NFP114H-03AF`.

## Pinout

| Pin | Name | Function |
|---|---|---|
| 1 | LEDA | Backlight anode, about 3.0 V, 20 mA max. Needs a series resistor or current driver |
| 2 | GND | Ground and backlight cathode |
| 3 | RESET | Reset, active low |
| 4 | RS / DC | Low = command, high = data |
| 5 | SDA / MOSI | Serial data |
| 6 | SCL / SCK | Serial clock |
| 7 | VCC | 2.5 to 3.3 V, 2.8 V typical |
| 8 | CS | Chip select, active low |
| MP | MP | Connector mounting tabs (not connected to the LCD) |

Pin source: HX-Display datasheet, page 11. Voltages and backlight: EastRising datasheet, page 8.

## Which footprint?

`LCD_1.14_SPI_8P_PCB<thickness>_Bend<distance>mm`: the tail wraps around the board edge to a connector
on the back. `Bend` is the straight length between the LCD edge and the start of the bend.

| Footprint | PCB edge from LCD edge | Bend sticks out past PCB edge | Tail tip, inward from LCD edge |
|---|---|---|---|
| `LCD_1.14_SPI_8P_Flat` | connector on the front | - | 23.00 mm outside |
| `..._PCB0.8_Bend0mm` | 0 mm | 1.70 mm | 17.86 mm |
| `..._PCB0.8_Bend3mm` | 3 mm | 1.70 mm | 11.86 mm |
| `..._PCB0.8_Bend6mm` | 6 mm | 1.70 mm | 5.86 mm |
| `..._PCB0.8_Bend9mm` | 9 mm | 1.70 mm | 0.14 mm outside |
| `..._PCB1.6_Bend0mm` | 0 mm | 2.10 mm | 16.61 mm |
| `..._PCB1.6_Bend3mm` | 3 mm | 2.10 mm | 10.61 mm |
| `..._PCB1.6_Bend6mm` | 6 mm | 2.10 mm | 4.61 mm |
| `..._PCB1.6_Bend9mm` | 9 mm | 2.10 mm | 1.39 mm outside |

With 3 or 5 mm hard foam between the LCD and a 1.6 mm PCB, for example to lift the LCD up to the glass of a switch
box. `Foam` is the foam thickness and `Bend` the straight length before the first bend (0 if not in the name):

| Footprint | Tail shape | PCB edge from LCD edge | Bend sticks out past PCB edge | Tail tip, inward from LCD edge |
|---|---|---|---|---|
| `..._PCB1.6_Foam5_Round` | one round bend, 4.5 mm radius | 0 mm | 4.59 mm | 8.75 mm |
| `..._PCB1.6_Foam5_Tight0.5mm` | two 90 degree bends, 0.5 and 1 mm inside radius | 0 mm | 0.62 mm | 13.51 mm |
| `..._PCB1.6_Foam5_Tight1.5mm` | two 90 degree bends, 1.5 mm inside radius | 0 mm | 1.62 mm | 12.15 mm |
| `..._PCB1.6_Foam5_Bend1.5mm_Tight1.5mm` | same | 1.5 mm | 1.62 mm | 9.15 mm |
| `..._PCB1.6_Foam5_Bend3mm_Tight1.5mm` | same | 3 mm | 1.62 mm | 6.15 mm |
| `..._PCB1.6_Foam3_Bend1.5mm_Tight1.5mm` | same | 1.5 mm | 1.62 mm | 11.15 mm |
| `..._PCB1.6_Foam3_Bend3mm_Tight1.5mm` | same | 3 mm | 1.62 mm | 8.15 mm |
| `..._PCB1.6_Foam3_Curve5mm_2mm` | 5 mm radius bend from the LCD edge, then a 2 mm one | 3 mm | 2.06 mm | 8.96 mm |
| `..._PCB1.6_Foam3_Bend2mm_Curve5mm_2mm` | same, after 2 mm straight | 5 mm | 2.06 mm | 4.96 mm |

The connector position differs between them, so choose before ordering the PCB. For the `Tight` versions, tape the tail
to the side of the foam, smooth the PCB edge (0.5 or 1.5 mm from the tail) and bend it only once. The second bend is
between 7.9 and 13.9 mm along the tail, mostly or fully outside the bend areas EastRising marks.

| Round | Tight0.5mm | Foam3_Curve5mm_2mm |
|---|---|---|
| ![Round](images/foam5_side_view.png) | ![Tight](images/foam5_tight_side_view.png) | ![Curve](images/foam3_curve_side_view.png) |

**The PCB must end at the dashed line on `Dwgs.User`**, at least where the tail wraps around it.

**Bend position:** EastRising marks only two bend areas: the first 3.4 mm or so from the LCD, and about
13 to 19.5 mm. The backlight solder joints are at about 3.5 to 7.5 mm. The bend itself uses 5.1 mm of tail
(0.8 mm PCB) or 6.4 mm (1.6 mm PCB), so `Bend0mm`, `Bend3mm` and `Bend6mm` all curve across some of the joints.
Only `Bend9mm` clears them. With foam, `Foam5_Round` also curves across them, but with a 4.5 mm radius;
the `Tight` versions with no `Bend` in the name keep them on the straight part. The first bend is at 1.5 to 3.95 mm in
`Bend1.5mm_Tight1.5mm` and at 3 to 5.45 mm in `Bend3mm_Tight1.5mm`, so both reach the first joints.
`Foam3_Curve5mm_2mm` curves across all of them, but with a 5 mm radius. Its 2 mm bend starts just after them, at 7.9 mm
(9.9 mm for `Foam3_Bend2mm_Curve5mm_2mm`).

![Silkscreen](images/footprints_silkscreen.png)

## Connector

Omron **XF2M-0815-1A**: 2.0 mm high, 7.5 mm wide, contacts on top *and* bottom, latch at the back.
Identified from photos of the real part, which may be a compatible copy.

- Folded tail: the gold contacts face away from the PCB. A bottom-contact connector (such as the Kinghelm
  KH-FG0.5-H2.0-8PIN) will not work.
- Pin numbers follow the LCD. Omron's own terminal 1 mark is at the pin 8 end.
- Signal pads are 3.0 mm long (Omron: 1.1). They grow outward and show 1.4 mm past the closed latch.
- MP pads are 3.0 x 2.1 mm (Omron: 1.5 x 1.7). They run from 0.2 to 3.2 mm behind the cable entry, to cover both
  Omron's tab position and a tab nearer the middle of the end, as on the part in the photos.
- Paste openings are Omron's size. Omron recommends a 4.5 mm stiffener on the cable; this tail has 3.5 mm.
- The LCD footprints already contain the connector pads. Do not add the connector-only footprint as well.
- The LCD footprints are left out of the placement file, because their origin is the LCD centre. For machine
  assembly, add the connector position by hand.
- The 3D model has the latch closed. `Omron_XF2M-0815-1A_Open.step` has it open.

## Install

1. Download this folder and keep it somewhere permanent.
2. KiCad > Preferences > Manage Symbol Libraries: add `LCD_1.14_SPI_8P.kicad_sym`.
3. KiCad > Preferences > Manage Footprint Libraries: add `LCD_1.14_SPI_8P.pretty`.
4. Keep the nickname `LCD_1.14_SPI_8P` for both, so the symbol finds its footprint.

The 3D models are embedded in the footprints, so there are no paths to set.

| Folder | Contents |
|---|---|
| `LCD_1.14_SPI_8P.pretty` | 18 LCD footprints and the connector alone |
| `3dmodels/` | STEP files for any CAD program |
| `source/` | SolidCraft files and the generator script |
| `Print_check_1to1.pdf` | Real-size print to compare with your LCD |

`LCD_1.14_SPI_8P_Folded.step` is a tight fold with no PCB in between. It has no footprint.
The `Foam5` files ending in `_assembly.step` show the whole stack with a sample PCB, glass and connector.

## Editing later

### Footprints and symbols
Small changes: edit them in KiCad.

Changes to all versions: edit `source/generate_library.py` and run it. Useful values:

| Name | Meaning | Now |
|---|---|---|
| `DEPTH` | How far the tail goes into the connector | 2.1 mm |
| `PAD_LEN` | Signal pad length | 3.0 mm |
| `SLOT` | PCB to folded flex | 1.15 mm |
| `MP_A`, `MP_LEN`, `MP_W` | Mounting pad start, length, width | 0.2, 3.0, 2.1 mm |
| `for t in (0.8, 1.6)` | PCB thicknesses | |
| `for s in (0, 3, 6, 9)` | Bend distances | |
| `for foam, n, s, tight in (...)` | Foam versions: foam thickness, name, straight length before the bend, the two bend radii | |
| `UP`, `LO` | Tail outline: distance from the LCD, half-width | |

```bash
python3 generate_library.py
```

It needs Python 3.14 or newer and overwrites the footprints and symbols in this folder.
A new thickness or bend distance also needs its own STEP file in `3dmodels/` with the matching name.

### 3D models (SolidCraft)

| File | Contents |
|---|---|
| `LCD_1.14_SPI_8P_Wrap_parametric.sc` | All wrapped versions. Change `pcb_t`, `bend_start` or `gap` |
| `LCD_1.14_SPI_8P_Foam5_assembly.sc` | Round bend with foam. Change `foam_t`, `pcb_t` or `glass_t` |
| `LCD_1.14_SPI_8P_Foam5_TightBend_assembly.sc` | Two tight bends with foam. Also `start_r` and `end_r` |
| `LCD_1.14_SPI_8P_Foam3_Curve_assembly.sc` | 5 mm and 2 mm bends with 3 mm foam. Also `pcb_past_lcd` |
| `LCD_1.14_SPI_8P_Flat.sc` | Straight tail |
| `LCD_1.14_SPI_8P_Folded.sc` | Tight fold, no PCB |
| `Omron_XF2M-0815-1A.sc` | Simplified connector: export with `Latch` or `Latch_open`, never with `FPC_check` |

In the parametric file, leave the body `PCB_check` out when exporting. In the foam files, also leave out
`Switch_Glass` and the connector. If you change `gap`, change
`SLOT` in the script to match.

3D axes: origin at the LCD centre, Z = 0 at the back of the LCD (top of the PCB), tail towards -X.

## Dimensions

From the datasheets:

| Item | mm |
|---|---|
| Module | 17.60 x 31.00 x 1.60 |
| Active area | 14.86 x 24.91, 1.60 from the top edge, 1.37 from the side |
| Tail length / width at contacts | 23.0 / 4.5 |
| Contacts | 8, pitch 0.5, width 0.3, length 2.6 |
| Tail thickness at contacts | 0.30, stiffener 3.5 long |
| Holes in tail | 2 x 0.8 diameter, 4.5 and 7.0 from the tip |

Estimated or scaled from drawings, so measure if they matter:

- Tail taper and slot shape
- Bare flex thickness (0.12) and the layers inside the display
- 1.15 mm between PCB and folded flex (matches the connector slot height, scaled from Omron's drawing)
- Backlight solder joints are not modelled. They can be up to 0.45 mm high

## Sources

- EastRising ER-TFT1.14-2: http://www.buydisplay.com/download/manual/ER-TFT1.14-2_Datasheet.pdf
- HX-Display 0114B001: https://files.seeedstudio.com/wiki/Display_Gadgets/resources/datasheet/1.14%20Inch%20Display%20Datasheet.pdf
- Omron XF2M: https://omronfs.omron.com/en_US/ecb/products/pdf/en-xf2m.pdf

## Disclaimer

Unofficial and not affiliated with EastRising, HX-Display, Omron or any seller. Part names are used only for
identification. Provided as is, without warranty: check everything against your own parts.

## License

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/), see `LICENSE`.
