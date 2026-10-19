# Colouring the strips (Oatmeal-style flat colour)

Approved look: strips 11 and 08 (`color/11-color.png`, `color/08-color.png`, seeds in `color/seeds/`).
Read both seed files before starting: they show every feature in use.

## Tool
`python3 src/colorize.py NN` (run from `color/`) reads `seeds/NN.json`, writes `NN-color.png`, `NN-color.webp`, `fill/NN-fill.png`.
- `--map`: `work/NN-map.png`, every closed region in a random colour + 50 px grid (red every 250 px).
- `--grid`: also writes `work/NN-grid.png` (result + grid) for picking coordinates.
- `python3 src/probe.py NN`: label + pixel size of the region under each fill seed.
- `python3 src/showreg.py NN x y x0 y0 x1 y1 [scale]`: highlights the region containing (x,y), cropped to the box -> `work/NN-reg.png`.
Coordinates are the strip's own pixels (2170 x 725). Crop + resize debug images to view details; remember the crop offset and scale when converting back.

## seeds/NN.json
- `source`: the image the page shows (corrected/NN-enhanced.png when it exists, else enhanced/NN-enhanced.png).
- `fills`: `[colour, x, y]` fills the closed region at (x,y). `[colour, x, y, k]` closes ink gaps up to ~2k px first (for leaky shapes); it only paints pixels not already filled.
  A seed landing in a background-sized region (> 100000 px) is skipped with a WARN: never ignore a WARN, move the seed.
- `polys`: `[colour, [[x,y],...]]` paints a polygon under the ink on unfilled pixels (hair with open strokes, forearms, hatched shadows). Add `"over"` to paint over filled regions too, `"min", N` / `"max", N` to limit to regions of that pixel size.
- `walls`: extra invisible lines `[[x,y],[x,y]]` that close a gap for region labelling.
- `panel_bg`: `[colour, [x0,y0,x1,y1]]` gives every unfilled region lying in that box the panel colour.
- `invert`: `[dark, [box], light]` for a blackout/night panel: dark fill, lettering in the light colour.
- `palette`: names -> hex.

## Style
- Flat colour only, no gradients, no shading (hatched shadows get one flat darker tone).
- One bold, flat background per panel chosen for the mood (pastel-to-mid saturation so black lettering stays readable). Vary them across a strip.
- Speech text and ink stay black and untouched (except `invert` panels).
- Everyone is Indian: skin in warm browns; dark hair (#2b2522) unless the art says otherwise.
- Leave nothing that should be coloured as white/paper or as background colour showing through a figure. Check each panel zoomed in before finishing.

## Cast (keep identical in every strip)
| who | how to recognise | colours |
|---|---|---|
| Specs | square glasses, quiff | skin #d9a074, hair #2b2522, shirt #4fa3d9, trousers #5b6b8c |
| Spike | spiky crew cut, vest | skin #b97a4f, hair #2b2522, vest #e4572e, trousers #c8a165 |
| Curly | curly hair | skin #c68a5c, hair #2b2522, shirt/tee #6dbf67, trousers #4a4a5a |
Other people (seniors, maggu, conductor, etc.) are separate characters: give each their own clothes colour, not a cast colour. Skin tones for others: #c48a60, #a86f47, #d6a27a.
Common props: books/pages #f3ead2, wood #a0663c, metal #9aa3ad, plants #7cb26a, sky #9fd3f0, ground #c9b58a, tea #b8763c.
