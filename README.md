# Amin's 3Ds

Free 3D models and KiCad parts. Use, change or sell them for anything, no credit needed.

| Part | What's inside |
|---|---|
| [1.14" IPS LCD, 135x240, ST7789, 8-pin SPI](LCD_1.14_SPI_8P/README.md) | STEP models (flat, and folded around 0.8 or 1.6 mm PCBs, with or without 3 or 5 mm foam), KiCad symbols and footprints, FPC connector |

![1.14 inch LCD](LCD_1.14_SPI_8P/images/footprints_3d.png)

## Use a part

- **Any CAD program:** open the STEP files in the part's `3dmodels` folder.
- **KiCad:** add the part's `.kicad_sym` and `.pretty` as libraries. The part's README has the steps.

Each README says what was measured and what was estimated. Check a part against your own
before ordering a PCB.

## Adding a part

One folder per part:

```text
Part_Name/
  README.md        dimensions, pinout, what is estimated
  3dmodels/        STEP files
  Part_Name.pretty Part_Name.kicad_sym   (if it has KiCad files)
  images/
  source/          editable files
```

Then add a line to the table above. Link to datasheets instead of including them.

## License

[CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/): public domain, no conditions, no warranty.
