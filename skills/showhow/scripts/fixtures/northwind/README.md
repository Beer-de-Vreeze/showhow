# northwind

Northwind Analytics, an invented product screen with fictional data in the showhow house theme.
It is the demo screen every recipe in `assets/recipes` renders with, and the shared screen of the recipe fixtures.
The page is 1440x1300 CSS px, drawn at 2x (`zoom: 2` on a 2880x2600 root) so a 2x camera push stays sharp.
Page rects of the KPI cards (x, y, w, h): Orders 260,152,270,150; Revenue 550; Average delivery 840; Returns 1130 (same y, w, h).

After changing `index.html`, rebuild the PNG from `skills/showhow/scripts`:

```bash
uv run --project . python check_fixture.py northwind --at 0.5,0.5
cp out/northwind/stills/scene-01.png ../assets/recipes/northwind.png
```
