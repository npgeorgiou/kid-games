# book_symbols

Drawings cut out of old archaeology books, one PNG per drawing, for shield symbols. Another agent turns them into SVGs.

## Files
- `<culture>/<type>/*.png` -- the drawings; the culture is the one the book gives, or the one its find place belongs to.
- `list.csv` -- one row per PNG: culture, type, book, page or plate, place, date, caption, size.

## Types
- `pattern`, `animal`, `human`, `creature` (mixed or mythical), `plant`, `object` (vases, weapons, jewellery with the design still on them), `sign`, `scene` (whole seal scenes with several figures).

## Rules
- `drawing` = `line` is pure black and white; `shaded` is grey and must be redrawn by hand, not traced.
- `caption_machine_read` was read by software and can be wrong or belong to the drawing next to it; open the page link to check.
- `several_cultures` holds patterns the book gives to more than one place; `unknown` holds those with no readable place.
- Some folders are later than antiquity (christian_byzantine, norse_scandinavian, islamic, gothic, modern); check the date before using one on an ancient shield.
- Some crops still have a small letter or number from the plate at the edge; remove it when tracing.
