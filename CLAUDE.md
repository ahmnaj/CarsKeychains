# CarsKeychains

Multi-color 3D-printed car-front keychains, printed on a Bambu printer (AMS).
The owner models cars in Autodesk Inventor; this repo turns new car requests
into print-ready files in the same house style without manual CAD work.

## Setup

```
pip install -r requirements.txt   # CadQuery; takes ~10 min on a fresh cloud machine
```

## Layout

- `reference/Mercedes1.stp` – the owner's original Inventor export (W124 Mercedes); `reference/mercedes_w124_front.jpg` the photo it was modeled from.
- `keychain/geometry.py` – builds non-overlapping per-color bodies from a layer spec and exports STEP + STLs.
- `keychain/parts.py` – helpers and the standard heights for authoring new cars.
- `keychain/planar.py`, `keychain/shapes.py` – the 2D builder (`"planar": True`) and shapely helpers for new cars.
- `tools/build.py <spec.json|car.py>` – build a car into `cars/<car>/out/` (STEP, one STL per color, `preview.png`).
- `tools/extract_spec.py <in.stp> <out.json> --name <car>` – convert another Inventor STEP from the owner into a spec.
- `tools/preview.py <step> <png>` – top-down color render. Always look at it before handing files over.
- `tools/height_view.py <step> <png>` – same view with height as brightness and black drawn in grey; the only way to see steps inside black areas (grilles, valances).
- `tools/photo_grid.py <photo> <png> x0 y0 x1 y1 [scale] [grid] [gamma]` – zoomed crop of a photo with a pixel grid, for measuring; gamma 0.4 brightens shadows.
- `tools/overlay.py <car.py> <photo> <png> [x0 y0 x1 y1]` – draws the car's polygons over its photo to check the trace (5x enlarged; give a box for big photos). Save the full-face overlay as `out/overlay.png` for the hand-over.
- `tools/seam_map.py <photo> <png> x0 y0 x1 y1 [scale] [gain]` – local-contrast view with a pixel grid: seams show as crisp dark lines, folds stay soft. Use it to find every panel line before tracing any.
- `tools/ends_view.py <car.py> <png> [x y [r]]` – close-ups of the built model at every groove end (or round one photo px), body light and black dark. Look at every tile before hand-over.
- `tools/thin_view.py <car.py> <png> [min_mm]` – finds every detail under 0.3 mm in the finished
  top surface (ribs, slats, rims, walls between inlays and holes, gaps, steps) and lists it in photo
  px. Run it before every hand-over (see Printable widths).
- `tools/relief.py <out_dir> <png> [x0 y0 x1 y1 [res]]` – shaded relief of the built STLs (mm box),
  black drawn in greys by height: shows engraved textures and grille steps close to how the
  slicer shows them. Save the full face as `out/relief.png` for the hand-over.
- `cars/<car>/` – one folder per car: `spec.json` or `car.py`, plus `out/`.

## Spec format

`{"name", "colors": {name: [r,g,b] 0-1}, "layers": [{"name", "color", "z": [z0, z1], "outline": [[x,y],...], "holes": [[[x,y],...]]}]}`
Units mm, front view: +X right, +Y up, Z up from the print bed. A layer may add `"tol"`: how
far (mm) the builder may move a curve when it drops points (default 0.01; 0.002 keeps small
curved inlays such as light guides smooth instead of faceted). Layers are applied in
order like paint: each layer carves its volume out of every earlier layer of another
color. So: put the black backing first, then body paint, then inlays and trim.
A layer with color `"void"` is empty space: it carves every earlier layer of any color
and adds no part (use it for grooves and openings that must cut through stacked layers).
Carving is by volume only: a black layer 0 to 2.0 under a 3.0 body removes the body up to
2.0 and leaves blue above it. So everything lower than the surface around it needs either
a hole in each body-color layer over it, or a `"void"` layer above it. Prefer the void;
holes that touch the outline or each other, or cross a layer's edge, break the booleans.
A `car.py` must define `spec()` returning this dict; build it with helpers from `keychain/parts.py`.
`cars/mazda3_2012/car.py` is the authored example: it traces in photo pixels (`S`, `CX`,
`BOT` convert to mm) and has reusable helpers for smoothing (`finish`), panel-line grooves
(`groove`, `stroke`) and honeycomb mesh (`honeycomb`). Copy them for the next car.
`cars/skoda_epiq_2026/car.py` is the second one (black car, 1611x2000 photo): it adds `sunk()`
(a black area plus the void over it), vertical grille fins with see-through slots, and folds
made by a void over the body color. On a black car the painted body stays its own part
(`body_black`) so the owner can give it its own filament.
`cars/toyota_rav4_2022/car.py` is the third (red car, 1611x2000 photo): it adds clipping of
patterns to a grille (`clipped`, `offset`, `hull`), see-through hexagon cells with notched
half-cells, `slat_gaps()` for vents whose real slats are too fine, and a dark-grey unpainted
lower bumper told apart from the paint by its colour cast (paint has a slight blue tint).
`cars/vw_id4/car.py` is the fourth (grey car, 1856x2304 photo, plus two more photos of the car,
`reference/vw_id4_front2.jpg` and `vw_id4_front3.webp`, for what the studio photo hides): a diamond mesh grille
(`mesh_cells`: the lattice measured cell by cell, see-through in the middle, closed pockets at the
ends), `untangle()` for inward offsets that loop at a narrow tip, and a groove whose two ends both
leave through the straight top edge (clip it to the edge instead of using `groove()`, whose caps
would join the ends).
`cars/mg3/car.py` is the fifth (grey MG3, small 928x1152 photo, 0.085 mm per px): a grille of curved
rails, posts and swept blades built as one lattice with see-through triangular gaps between them
(`grille_parts`), `opened()`/`grow()` to drop see-through pieces with no room for a 0.55 mm slot and
bevel pointed tips to a printable width, and patterns clipped to the smoothed outlines (the same
curves `finish` makes) so nothing pokes into the body. Two lessons from it: a part lower than the
body (the splitter band) needs the void above it (`sunk`), or a 0.2 mm skin of body colour covers
it; and the body layer must not share the bottom silhouette with a later black part (each polygon
is simplified on its own and the two copies leave crumbs): stop it inside the part below.
Owner's review of the MG: fill the grille gaps and side intake cells with a low floor (1.8)
and keep only the lower middle intake see-through; a mesh in a slot too narrow for staggered
rows gets one column of whole diamonds on the slot's centre line (`side_cells`), not alternate
rows of thin halves. The left hood-fender groove had come out filled: OpenCascade skipped one
tool of a cut without an error, which the volume check cannot see. `geometry._recut` now checks
after every cut that nothing is left inside each tool and cuts again by that tool alone. Compare
the built model's left and right halves (volumes per colour) before every hand-over.
Owner's choice on the MG3 (ask before repeating it elsewhere): no blank badge recess; the nose is
left flat and the owner sticks the logo on top of the body.
`cars/audi_a4_b8/car.py` is the sixth (silver Audi A4 B8, 928x1152 photo, 0.092 mm per px): a
honeycomb grille measured cell by cell (`lattice`; columns 19 px apart, cells 11 px tall), and
`sort_cells`, which clips cells 0.3 mm inside the frame so no hairline strip of mesh is left
against it. Lesson: a groove floor that ends exactly on the silhouette left the body joined by a
zero-thickness skin across the groove (the hood pieces came out as one solid although every
section looked split); the end caps now reach 0.6 px inside the edge (`CAP_IN`). Count the
body-colour solids against the pieces the grooves should make before every hand-over.
Owner's reviews of the Audi, with a photo of their own car (`reference/audi_a4_front2.jpg`).
The hood crease is not a seam on the car, only a change in height, so it is a 0.2 mm step. The
hood-fender line is a real seam and stays a groove: the owner first called both lines steps, then
marked this one on their photo as a groove. When the owner asks for a change to several lines,
confirm each line on their photo before you change it. The grille mesh and side intakes are
filled at 2.0, not see-through. There is no badge recess: the mesh runs on behind where the logo
goes, and the owner glues the logo on top (the same choice as on the MG3). For the headlights,
study how their edges carry on into the body. On the A4 the fender edge runs into the lamp's
outer top corner. A crease (`HL_CREASE`, a 0.2 mm ledge step) runs under the lamp from the fender
seam corner to the grille frame and follows the washer cover's top seam where it passes over it.
Trace the LED light guides as outlines from the bright pixels, row by row (`DRL_MAIN`,
`DRL_BRACKET`), not as strokes along a centre line: strokes rounded the corners the owner asked
for (the bracket's straight slanted side and sharp lower corner, the square top end of the band).
A raw pixel trace is jagged; the owner sent it back. Fair it with `fair()`: smoothing splines
between the named corners, which stay sharp or get a set rounding. Build it with `"tol": 0.002`,
and look at the built STL's top faces up close, not only at the polygon.
A groove that runs off the side where the keyring tab is cuts a notch into the tab with its end
cap; fill the tab back in after the gaps (`tab_patch`).
`cars/kaiyi_x3_ev/car.py` is the seventh (white Kaiyi/Cowin X3 EV, 1856x2304 photo, 0.040 mm per
px): white body with a blue trim loop over a dark-grey lower bumper and arch cladding (both
`sunk`), a hood line that turns up at both headlight tips and leaves through the top edge (each
end's cap clipped from a stroke of that end alone: one clip of the whole line joined the ends by a
zero-width bridge), and grille gaps split into narrow x-bands (`pieces`) because a concave clip
self-intersected and the cut lost material. Lessons: a polygon must not share an edge with a groove
(the chrome strip over the grille seam left a row of crumbs; overlap 1.5 px into the groove and
paint its floor black again after it), and the body polygon must stay on the silhouette points
where other parts meet it (a corner 0.5 px outside left a crumb no later part covered).
`cars/cupra_formentor/car.py` is the eighth (white Cupra Formentor, 1790x2240 photo, 0.039 mm per
px): slanted-bar meshes cut into parallelogram cells (`para_cells`), a copper logo, and lower-intake
corner cells in rows that follow the frame (`row_cells`). Owner's review of it:
- The keyring tab stands as high as the body (3.4 on this car, see House style).
- Small lamp inlays are drawn as straight sides with rounded corners (`rounded_at`). Run a side
  parallel to its neighbour at 0.3 mm or more. A raw traced polygon printed faceted, and the owner
  sent it back as "not smooth".
- Mesh cells in an odd-shaped pocket must look organized. Use whole cells of one slant and pitch, in
  rows that follow the pocket's edges, plus cells cut cleanly by the frame (at least half a cell).
  Do not use trimmed and bevelled leftovers of a straight grid (`fit`): the owner called them random.
- A clip of a concave region can leave a tiny loop at a corner. Each face still passes `isValid`,
  but the solid fails it, and `BRepAlgoAPI_Check` reports a self-intersection. Clean clipped
  pieces with `tidy`.
- Owner's choices for this car only (ask before repeating them): the projector and fog lamp lenses
  are white inlays, not see-through; the logo is modeled (copper, 3.2, on the mesh at 2.8, no badge
  recess), against the house rule of no logos.
- A part in a fifth colour is printed on its own and glued in, so give it clearance. The Cupra logo
  sits in a pocket down to the backing (1.5): its outer outline, with the notches and slit filled so
  it drops in, grown 0.16 mm all round (`grown`, an exact round offset, built with `"tol": 0.002`).
  The owner asked for 0.15 to 0.2 mm. Measure the built gap: at the default tolerance it came
  out at 0.14. `thin_view` lists the gap ring; that one is expected.
`cars/bmw_i4/car.py` is the ninth (blue BMW i4 M50, 895x1120 photo, 0.081 mm per px): a kidney
grille built from one traced rim line (the bright edge of the frame): the silver rim, the frame's
outer edge, the closed panel and its channel are all offsets of it (`offset`), so they stay
parallel. Inside: a staggered grid of small recessed flaps (`FLAP_ROWS`, measured as blob
centres) and slats with silver dashes. The tow hook cover is on the left side only, so the halves
differ by that groove ring. Lessons: a black part lower than the body (the 3.2 bridge between the
kidneys) needs `sunk()`, or a 0.2 mm blue skin covers it; and an inward offset of a small rounded
shape (the tow cover's seam ring) can make a spike at a tight corner that leaves the face invalid:
clean ring offsets with `tidy`.
Owner's review of the i4 (follow these from the first version on the next car):
- Grille flaps are plain rectangles (`rect`): the real ones have a diagonal moulded inside, which
  is left out; do not draw them as slanted parallelograms.
- A groove must not notch the part it runs into (see What the owner expects): the panel-line
  layers now come straight after the body, before the headlights and grilles.
- Slats run on to the edge of their opening where the body begins, not to a traced end point a
  few px short: clip an extended stroke to the opening grown 1.5 px (`extend`, `offset`), so the
  slat tucks under the body wall and shares no edge with it.
- Look for the fender-bumper seam at each lamp's outer corner: on the i4 a seam runs from the
  headlight's outer top corner down and out to the side (`FENDER_SEAM`), and it was missed in the
  first version. It splits off the fender corner (5 body solids). Its end cap runs into the
  keyring tab's top fillet, so the fillet is put back outside the side line (`tab_patch`).
`cars/bmw_5_f10/car.py` is the tenth (BMW 5 Series F10 LCI M Sport, black car in the photo, printed
with a charcoal body at the owner's request; 895x1120 photo, 0.080 mm per px). Twin angel-eye rings
(white ellipses round recessed eyes) and an L-shaped light guide along each lamp's bottom; gloss
black kidney frames 3.6 with 12 slats each; a honeycomb mesh in the central intake drawn at twice the
real cell size (the real cells are 0.5 mm tall); fog lamps in side intakes with openings and a bar.
Lessons: on a black car the bumper's side runs inside the tyre that shows beside it, so trace the
bumper edge, not the row scan. A small cover close to a lamp edge or a crease (the washer covers)
leaves a hairline step strip: let its seam meet the lamp and run the crease along its groove. The
fender seam's end cap here crosses the keyring tab's top edge, not only its fillet: patch both,
clipped to a band round the cap so the patch does not run down the side into the body.
Owner's review of the F10: the badge recess is a true circle as wide as the roundel (not the photo's
foreshortened ellipse); the hood line may be lifted over it (`hood_y`) so 0.3 mm of body
stays between them; spread the lift over the whole line (none at the lamps, a parabola flat at the
centre), as a lift over the middle alone bent the line and the owner wanted it smooth again. The headlight washer covers were removed (too crowded for what they add; ask
before modelling them on the next car). Small inlays inside a ring (the LED bars) sit centred in
it. Honeycomb meshes keep the real cells' proportions when scaled up: measure the lattice by
autocorrelation (column pitch, cell height, stagger) and the cell's tip-to-tip width and flat
length; the first version's cells were too pointed and printed as arcs.
`cars/audi_a4_b8_v2/car.py` is the A4 B8 again, the standard car (the owner asked for a V2 next to
the first, built from it, changing only what differs). Its photo (`reference/audi_a4_v2_front.jpg`)
is the same studio shot as the first Audi's, whose grille had been edited: a fitted scale and shift
(`N()`, checked on headlights, washers and intakes to a pixel) maps it onto the first trace, so the
body, lamps and seams were kept and only the new parts measured. `reference/audi_a4_v2_front_aligned.png`
is the photo resampled into that frame for overlays. New: a chrome surround (its own `chrome`
filament, 3.6) round bars (2.8), posts set back (2.5) and cells (2.0), a plate panel with its
holder's seam as a black groove, slatted intakes (cells as quads between slat and rib lines), and
chrome slot dividers and strip. Lessons: the first Audi's "front lip" was the studio floor between
the tyres (a better-lit photo showed the bumper ending at the seam above it), and its silhouette
ran down the tyres at the lower corners: the bumper's side runs in from the tyre there. `opened()`
mangles a clipped piece with many nearly collinear points (its corner bevels go random): use it
only on simple convex cells. A chrome divider ending exactly on the strip's edge left a
self-intersecting vertex (`BRepAlgoAPI_Check`): end such pieces inside the part they meet.
`cars/toyota_camry_2006/car.py` is the eleventh (silver Camry XV30 facelift, 895x1120 photo
`reference/toyota_camry_2006_front.png`, 0.091 mm per px). The owner sent their own Inventor model of
the 2010 Camry (XV40, `reference/Toyota_Camry2010.stp`, no colours in the file; part names chrom,
chrom 2, logo, spodok, vrch) as the base: its construction was kept (chrome grille surround 3.6,
see-through headlight eyes, chrome fog lamps and intake bars) and every shape traced from the 2006
photo. New: chrome rings round the see-through eyes with orange amber inlays, a blank Toyota badge
(3.3 mm oval drawn at its true height) with the grille bars cut round it. Owner's request: the headlight rings and fog lamp lenses are their own parts
(`headlight_chrome`, `fog_chrome`, same chrome RGB) so each can be given another filament. Lessons: step voids that
run past the side carve the keyring tab (a void cuts every earlier layer): `tab_restore` puts the
tab and fillets back outside the finished silhouette as the last layer. A bar partly under a badge
leaves a sliver of chrome: run it tangent to the badge or right through it. An inward offset of a
lamp with a sharp corner (the fog lens) was an invalid solid: clean it with `tidy`.
`cars/white_ev_wave_grille/car.py` is the twelfth (white EV with a sculpted wave grille panel, model
not identified, 1598x2000 photo `reference/white_ev_wave_grille_front.jpg`, 0.046 mm per px): black
hood strip, headlights with a silver chrome inset and LED cubes, purple light guides in the fog lamp
intakes, a charge port cover ring on the left only. The hard edge from the lamp down the bumper is a
0.2 step (a hard edge inside one part), not a groove.
Owner's review of it (from slicer screenshots): the first version drew the wave panel as short
symmetric dashes along the shadow troughs, thinned out to keep 0.3 mm apart, and the lower grille
as a floor with straight bars and a few posts; the owner called both inaccurate. Study a texture
at 8x to 10x, brightened, before choosing how to draw it:
- The panel is overlapping ribbons, each with a rolled lip and a shadow under it, running across the
  panel and merging into the one below. Each lip's lower edge is tracked per column as the
  steepest fall into its shadow (`WAVES`, with the shadow's depth as a third value), and a groove
  0.2 deep hangs under it (`wave_grooves`): as wide as the shadow is deep (0.3 to 0.4 mm, none
  where faint), narrowed so 0.3 mm of panel stays above the next line (measured along the normal
  to the lines carried on past their ends, with a margin), tapered at free ends, square where it
  meets the badge's surround. A trough tracker finds only the deepest stretches; an edge tracker
  that follows any dark line jumps between the lip's fine line and its shadow.
- The lower grille has three rows between two bowed bars (measured per column, not straight):
  closed side panels with louvre trays, dark openings (middle row see-through, the others pockets),
  two posts where the first version had merged them, and the cooler core with one fin per row (its
  real fins are 0.28 mm apart) and dividers. The black band round it carries a channel between two
  fine dark lines that runs on into the bottom row. Rectangles for these may run on under the frame
  (clipped to the opening grown 1.5 px): the frame is put back afterwards as the band with the
  opening as a hole. `offset(poly, d)` moves inwards for positive d.
- Look at `tools/relief.py` before the hand-over: `thin_view` lists only areas longer than 0.6 mm
  and the height view does not show 0.2 mm engraving on the body colour.
Owner's second review of it: the fog lamp light guides had been drawn as 0.30 mm strokes along traced
centre lines, the outer two cut short, in a flat intake; the owner called them inaccurate. They are
chevrons up to 0.5 mm wide that run together at the intake's foot, in a recess inside a rim. Now
(`FOG_GUIDES`, `FOG_RECESS`): each guide's edges measured per row from the purple colour cast,
widened to 0.32 mm across the guide (not along the row: slanted parts need more), moved apart where
the gaps would be under 0.36 mm, and the gaps closed with round ends where the three no longer fit
(as the real ones merge). The recess floor between a guide and the rim ends with a round end where
it would be thinner than 0.3 mm; the guides then stand against the rim. Light guides that converge
are one outline with gaps, not separate strokes. The lower grille's middle-row openings were
see-through; the owner had them closed (pockets to the backing, like the other rows).
`cars/toyota_prius_2006/car.py` is the thirteenth (red Prius XW20 facelift, 1598x2000 photo
`reference/toyota_prius_2006_front.jpg`, 0.049 mm per px), built like the Camry 2006: headlights with an
orange amber chamber, an orange side marker strip and a chrome reflector with a see-through eye, all
cut from one inward offset of the lamp outline (`clip_half` by the divider lines); a grille of two
black slots under the hood's front-edge groove (the red lip under the groove is 0.2 mm on the car and
was widened to 0.3 by moving the slot's top down) with the red bar between them as its own red solid;
a lower intake with louvre slats at their real 0.9 mm pitch (0.35 mm slats on a 2.0 floor, the top
and bottom slats as rims along the edges), posts and chrome fog lenses. A strip with round ends made
by rounding a stroke's corners (`rounded(stroke(...))`) self-intersects and the whole colour group's
cut came out empty: build the caps as arcs (`strip_along`).
Owner's choice on the Prius 2006 (ask before repeating it elsewhere): no blank badge recess; the
hood is left flat and the owner sticks the logo on top of the red body.
`cars/hyundai_sonata_hybrid_2016/car.py` is the fourteenth (Hyundai Sonata Hybrid LF, silver in the
photo, printed with a charcoal body at the owner's request; 1598x2000 photo
`reference/hyundai_sonata_hybrid_front.jpg`, 0.047 mm per px). Chrome hexagonal grille surround (3.6)
round a mesh of short grey bars (3.0) in staggered rows with hexagon pockets (2.0) between them
(`mesh_parts`: rows and pitch fitted from the bar blobs, the pitch shrinking row by row as the grille
narrows), a body-colour plate panel under the mesh, a black slot with two dividers in the surround's
bottom, headlights with a chrome brow, projector ring round a see-through eye and an amber strip,
fog intakes with a white LED row, slats and a chrome hook, and a lower slot with posts. Lessons: bars
and cells cut by a slanted tangent beside the badge left tapering wedges of floor; cut them square
(vertically or horizontally, `clear_of`) so they end 0.3 mm from the badge. Slats that fan out close
their gaps at one end: check the gap at both ends (0.3 mm). A small round cover near a frame (tow
hook cover) needs 0.3 mm of body to it: move it a fraction of a mm rather than leave a wedge.
`cars/mini_cooper_r50/car.py` is the fifteenth (green MINI Cooper R50 with white bonnet stripes and two
driving lamps on the grille, 1598x2000 photo `reference/mini_cooper_r50_front.jpg`, 0.048 mm per px).
Round lamps are ellipses fitted to edge pixels along their normals (`rell`; the headlights are tilted
6.5 to 10 degrees); the stripes are white inlays through the green, so the bonnet prints as three green
pieces; black arch flares and valance (3.2, underside 3.0) taken from the green's colour cast (G - R);
a diamond mesh drawn 1.8x with two staggered rows of whole cells per strip. Lessons: chrome between
a projector ring and the reflector's black wall came out thinner than 0.3 mm, so under the projectors'
centres the rings run on to the wall (`seats`); a lamp's black ring is grown to 0.3 mm even where the
car's is finer; a strip edge measured on one half must be read at `min(x, 2*CX - x)` or the mirrored
half's mesh comes out lopsided.
Owner's choice on the MINI (ask before repeating it elsewhere): no blank badge recess. After the
reviews the owner asked for the logo on this car only (not on later cars): the winged badge without
the lettering (too small to print), as its own part `logo_chrome` (chrome RGB): wings 3.8 with one
feather line as a 0.2 step, a roundel ring 3.8 (a true circle) round a black disc 3.6 where the
lettering is, moved up 0.16 mm so 0.3 mm of green stays between it and the grille surround.
Owner's review of the MINI: the black flares and valance stand level with the keyring tab, so
every height above the backing was raised 0.2 (`LIFT`: body 3.6, black side parts 3.4 like the tab;
ask before doing this on another car). The valance is one flat part: a 0.2 step for its underside
looked odd. The intake mesh fills its opening from end to end (`mesh_cells`: whole cells see-through,
cells cut by the frame or the bar as pockets, at least 0.3 of a cell), not only whole cells with
bare floor at the round ends. A lamp's bracket goes in before the bars it stands behind, so its
void does not notch them.
Owner's second review of the MINI: the bottom lip stands up, 0.2 proud of the valance (it is a chin
that sticks out; its darker band is its front face, not an underside), traced per column with the
S-bend of its middle section. The lower intake was studied again column by column (texture in a
brightened crop): a thin rim on top, the upper mesh, a flat ledge 10 px tall over the bar, a thin
band under the bar, the lower mesh, and a 10 px frame band along the bottom and round the ends; the
mesh is backed by a plate at both ends (closed cells there). The mesh is one lattice at 1.4x the
real cell (the smallest whose see-through openings stay 0.55 mm), cut cleanly by the frame: cells
crossing the strip's edge run on under the frame, which is put back over them (`Intake frame`,
the intake with both strips as holes); a cell whose side runs close along a curved edge has that
side pushed out under it, and a tip that grazes the edge is drawn out under it (`mesh_cells`), so
no hairline wedge or neck of mesh is left. `cut_by()` cuts a closed outline along a curve.
`cars/bmw_5_e60/car.py` is the sixteenth (BMW 5 Series E60, champagne beige, 895x1120 photo
`reference/bmw_5_e60_front.png`, 0.092 mm per px), built on the F10's helpers: the hood line climbs the
side of each lamp and leaves through the fender's shoulder, one crease runs from the hood's corner down
past the kidneys (hood side and headlight strip 3.2), a 3.6 body-colour lip goes round the kidneys, and
the lower intake is divided by body-colour struts. The kidney has six double slats; three on the right
wear M-colour covers (`M_STRIPES`), one 0.93 mm strip each with a lower middle, on the 2.2 floor and
0.15 mm short of the frame, as glue-ins. Washer covers left off, as on the F10. Lesson: the fender seam
runs into the middle of the keyring tab here, so the `tab_patch` must stop short of the ring hole.
`cars/range_rover_velar/car.py` is the seventeenth (red Range Rover Velar R-Dynamic, 1790x2240 photo
`reference/range_rover_velar_front.jpg`, 0.046 mm per px), and the first written with shapely
(`keychain/shapes.py`: smoothing, offsets, clips, strokes, mesh cells, `Scale.layers`/`sunk`/`both`) and
built with `keychain/planar.py` (spec key `"planar": True`). **Copy this one for new cars.** The planar
builder paints the layers in 2D, extrudes each colour's slabs and fuses them, without 3D cuts: it joins
crumbs to their neighbour and checks the exact volume. The old builder failed on this car (the face
shares the silhouette with the backing) and needs minutes for a mesh of 60 cells; planar takes about a
minute. Older cars keep the old builder. Seven silver grille bars, each a line of flats from a table of
measured heights (`BARS`), neighbours pushed apart to keep their slots 0.3 mm; four copper blades as glue-ins with 0.16 mm clearance; the lower mesh at
2.1x with whole cells see-through (`mesh`). Left off: the
RANGE ROVER lettering (strokes 0.23 mm), washer covers, sensors, and the bumper's soft reflections.
Owner's review of the Velar: both ovals (the blank badge in the grille and the radar cover in the lower
mesh) were removed, so bars and mesh run on across them. Holes that ended flush at the frame looked as
if they cut through it: clip mesh cells to the opening less a 0.31 mm web (`mesh(grow(net, -MIN_W), ...)`)
so the frame's edge stays one clean line. The hood's two top corners, where it is cut off, are rounded
(R2, `HOOD_R`) for a polished look; the owner adds the lettering and the plate in Bambu Studio.
`cars/ford_f150_2015/car.py` is the eighteenth (white Ford F-150 2015, 1598x2000 photo
`reference/ford_f150_front.jpg`, 0.050 mm per px; shapely + planar builder like the Velar). The owner sent
their own Inventor model (`reference/Ford_F150.stp`) as the base: kept from it the stepped top edge (hood
higher over the grille), the see-through headlight eyes, red tow hooks, the blank blue badge oval and the
order of heights (raised 0.4 to a 3.4 tab); every shape was traced again. New: amber light guides, white
frames round the eyes, bevelled grille bars over a slat mesh at its real pitch, silver badge ring, fog lamps, intake
slats, valance ledge and the lower lip (the base stops above it, so this one is 33.7 mm tall). The
badge (blue and silver) is a glue-in with 0.16 mm clearance. Lessons: a slat that runs half under a bar's edge
leaves a hairline strip, so end it where it meets the bar; close the slots between a badge surround and the slats near
it with a small plate. Left and right can be compared in seconds from the STLs' centre of mass
(x = 0 for every colour but black), without cutting the STEP.
`cars/toyota_highlander_2020/car.py` is the nineteenth (Toyota Highlander XU70, printed dark grey at the owner's
request; 1598x2000 photo `reference/toyota_highlander_2020_front.jpg`, 0.048 mm per px; shapely + planar builder). Every grille
blade is traced (`BLADES`, 3.0 high) and the fine ribs between them are 0.32 mm strokes at 2.5 (`RIBS`), each
run into the corner of the next blade so the cells close as on the car. The gap round the grille chrome is a
0.32 mm black groove (`channel`, an offset of the whole chrome outline). The crisp folds of the bumper are one 3.2 region: the
scoop round the fog lamp that runs on as a ledge across the middle. The lamp chrome and the fog lamps are parts of
their own (same chrome RGB), so the car prints with four filaments; the lower bumper stays black against the dark
grey body. Tow hook covers are groove rings. Lessons: raising thin rib crumbs to the blades' height swallowed the
ribs; drop the crumbs instead (`near`). Preview a spec in 2D (painting the layers into an image) while iterating:
seconds instead of a two-minute build; run `ends_view.py` only after the build, it reads the finished files.
`cars/audi_rs4_b9/car.py` is the twentieth (Audi RS 4 Avant B9 facelift, black, 1598x2000 photo
`reference/audi_rs4_b9_front.jpg`, 0.0445 mm per px; shapely + planar builder). Body and trim are both black, so
every shape is a height step: body 3.4 (`body_black`, its own part), 3.2 bands, 3.0 bevels round the grille and side
intakes, mesh 2.6 on a 1.6 floor. The meshes are at the car's real pitch: the crossings were found with an X template
on the high-passed photo (both sides agree to a pixel) and `net()` draws the webs from the table of crossings
(`NODES`, `SIDE_NODES`): small diamonds in a column, level bars to the next column. Mesh and rim have one height; a rim 0.2
higher left 0.2 mm step strips. No badge recess (as on the other Audis), washer covers, sensors and grille camera left off; the tow hook cover
is on the left half only. Lessons: on a black car trace on a brightened copy (gamma 0.45) and overlay on that too. A thin
rib clipped to the pocket it stands in shares the pocket's edge, and `planar.partition` could not close that cell: the
pocket came out filled with no error. Let ribs run on under the parts beside them, and check in 2D that no cell of
`partition` is cut by a layer's outline. Mesh cells cut off along the plate of the intake's fin left a zero-width hair of black
along the shared edge: the volume was right but the solid invalid, at every fuzzy value. Carve the cells on under the plate
first and paint the plate over them. Look for points a slab's outline passes twice (seconds in 2D) before a build of minutes.

## House style

Measured from six of the owner's STEP files in `reference/` (Mercedes W124, Toyota Prius
2018, Hyundai Ioniq 2019, Hyundai Starex van, Hyundai Ioniq 6 2023, Mercedes SL), each
with its reference photo next to it. The Ioniq 6 and SL use Slovak part names (spodok =
bottom, vrch = top). The SL's STEP export is broken (its black base came out as an empty
sliver) and is an older, thinner version; use `reference/Mercedes_SL380.stl` instead, which
is complete and follows the same rules (base 1.5, parts from 1.5, bumper 3.6, Ø4 hole).

- Size: always about 70 mm wide including the keyring tab (69.5 to 70.5); height follows the
  car, 24 to 31 mm. The car face itself is about 62 to 63 mm wide.
- Thickness: 3.0 to 3.4 mm main face; the most proud features reach 3.6 to 3.9.
- Construction, the same on every car:
  - A black "Parts" body: backing plate 0 to 1.5 under the whole silhouette, plus the
    keyring tab, and black raised wherever the car is black (grilles, bumper strips,
    headlight housings, vents). Black detail tops sit at 2.0 to 3.0.
  - The body-color part sits on the backing from 1.5 and has stepped tops at 0.2 mm
    increments: 2.5, 2.8, 3.0, 3.2, 3.4 (hood lips, bumper creases, fenders).
  - Other colors are separate parts that either stand on the backing (bottom 1.5) or sit in
    pockets, 0.5 to 1.0 deep, mostly finishing flush with the surrounding surface;
    trim and logos may stand 0.2 to 0.5 proud.
  - Small dark openings are often see-through holes through the whole keychain: grille
    cells (W124), round headlight "eyes" about 3 mm (Prius, Ioniq), LED slots 2.5 x 1.2
    (Ioniq 6), lower-grille slits about 0.7 to 1.1 mm wide (Prius).
- Filaments: black is always the base. Body color is whatever the car is: white, silver,
  or grey (Inventor's default grey 0.749 means it is printed in grey filament). Accents:
  white for lamps and LED dots, silver for "chrome" trim (white 0.961 and chrome 0.957 are
  different filaments: white and silver), dark grey for grille surrounds and lower bumpers,
  orange for indicators, gold/yellow for chrome lips or fog lamps. 3 to 6 colors per car.
- The owner has one AMS (4 slots). With more than 4 colors, the extra colors are printed
  separately and glued in afterwards, so design normally: each color stays its own part
  and nothing about the construction changes. Mention in the hand-over which colors would
  be glue-ins (the least-used ones).
  Inventor RGB: black 0.02, white 0.961, chrome 0.957, dark grey 0.271, silver 0.6,
  orange (0.867, 0.486, 0.059) or (0.812, 0.31, 0), gold (0.886, 0.863, 0.165).
- Keyring tab: black, on the left, same on every car (`keyring_tab_ref` in `keychain/parts.py`):
  8 mm tall, outer end with R3.5 rounded corners (1 mm flat between them), Ø4.0 hole 4.0 mm
  in from that end, full face height (3.0; 3.4 on the Ioniq). The hole center is 3.2 to
  3.6 mm outside the body edge, at 50 to 56% of the car's height. Where the tab meets the
  car, the tab has concave R3.5 fillets. The owner rejected a tab pulled into the body;
  keep it as on the references.
- Owner's rule since the Audi review ("premium look"): the tab is one flat height, the fillets
  included (not a 1.5 backing step), and no body-colour surface is lower than the tab.
  Body 3.4 with its steps at 3.2 and 3.0, and black details raised to match. Since the Cupra
  review the tab's top is level with the body's top (3.4), not 3.0: the owner saw the step
  between them.
- Simplification: headlights become black housings with colored inlays and see-through
  eyes; grilles become black recesses with chrome or body-color bars or a mesh; bull bars
  and bumpers are the tallest parts.
- Logos: never model them on new cars. Leave a blank badge where the logo goes, shaped like
  the real badge outline, in black, 0.3 mm below the surrounding surface so the owner can
  glue a logo into it (Prius: 6.0 x 4.3 mm oval, top at 2.7 in a 3.0 face). The older
  models with modeled logos (Ioniq 6, SL) are not the pattern to follow.
- The license plate is not modeled: the owner adds it from a Bambu Studio template.
- Smallest features: about 0.4 mm slots and 0.5 mm wide trim lines (see Printable widths).

## Printable widths (the owner prints with a 0.2 mm nozzle)

Learned on the RAV4. Nothing in the finished top surface may be thinner than 0.3 mm: raised
ribs, bars, slats and rims; the black wall left between an inlay, a see-through hole and the
edge of its housing; the floor strip between two raised parts; and any step strip. Keep the
looser older limits where they are wider: 0.6 mm for free-standing fins between see-through
slots, 0.55 mm for see-through slots, 0.40 mm grooves.

- Where the car's detail is finer than that (vent slats 0.4 mm apart, thin grille bars), do not
  drop it and do not draw it at its real size: use fewer, thicker elements spread evenly over
  the same area, 0.35 mm wide and 0.35 mm apart (`slat_gaps()` in the RAV4 car.py; the RAV4
  vents have 11 slats where the car has about 19). Say in the hand-over where you did this.
- Rims and frames round a grille, vent or lamp: at least 7 photo px at the usual scale (0.3 mm).
  A strip left between a rim and the first row of cells that would be thinner than 0.3 mm
  becomes part of the rim (same height) instead.
- Inlays and holes keep at least 0.3 mm of housing between them and from the housing edge;
  move or shrink the inlay a pixel or two rather than leave a hairline wall.
- Clip patterns to the true inner outline (`offset`), not a convex hull; a hull bulges past
  concave edges and leaves hairline strips.
- Pieces that only fill out a rim or frame (same colour and height) should overlap into it by a
  few px, not share its edge exactly: exactly shared edges made OpenCascade drop material.
  Cut slots out of a raised area (`slat_gaps`) rather than adding many slats on a floor.
- Run `tools/thin_view.py` before hand-over. Only the narrow tips of shapes that taper to a
  point may stay red (up to about 1 mm long: wedges between a groove and a lamp, the ends of
  a tapering facet, the keyring fillets, the horns of notched cells); anything else is fixed.

## What the owner expects (learned on the Mazda 3)

The owner checks every detail against the photo and sends it back until it matches. These
rules come from that review; follow them from the first version.

- Accuracy over speed. Never eyeball a shape. Measure it (see Tracing), and show the
  overlay on the photo with the hand-over. The silhouette matters most.
- Extent: from the hood, cut a little above the headlights, down to the bottom of the
  bumper. No wheels, mirrors, windscreen or roof.
- Panel lines are wanted: hood shut line, hood-fender lines where the car has them, fender-bumper seams. Make
  them 0.40 mm grooves (not thicker) centered on the darkest pixels of the seam: black
  floor at 2.5 plus a void above. Run each one right through to the silhouette edge or
  into the part it meets, so the body-color part splits into separate pieces along it; a
  groove that stops short or sits under a raised layer reads as a stroke drawn on top.
  A soft fold in a surface (gradual light/dark change) is a 0.2 mm height step instead;
  sharp creases are grooves (see below). Do not add lines the car does not have.
- Grooves get their own study (the owner sent the Epiq back for this). First list every
  seam with `tools/seam_map.py` over the whole face; do not rely on the plain photo, where
  seams on bright or dark paint are invisible. Then take each line's points from the darkest
  pixel per row or column, not from an overlay by eye (two "corrections" made by eye on the
  Epiq moved lines 2 to 5 px the wrong way). A line that crosses the car (lower bumper
  crease) is one groove from edge to edge, also where it becomes the border between body
  color and black. Seams between two black parts get a groove too, floor 0.4 below the lower
  part. Trace the left line and mirror the finished polygons. Where a groove runs off the
  silhouette, empty its end cap (`groove` in the Epiq car.py returns it) or a body-color
  crumb is left at the edge. Save a picture of the grooves over the photo as
  `out/grooves.png` for the hand-over.
- Sharp creases count as grooves for the owner, not only panel gaps (second Epiq review:
  the crease between the headlight tips, the one under the light strips, the hood centre
  creases, the bumper corner edges). A crease has no dark line: find it as the row/column
  of steepest brightness change, measure it on both sides of the car and keep it only if the
  two sides agree (reflections do not mirror, real creases do); where one side is washed
  out, use the other. Each crease still has to end in the silhouette or in another part
  (headlight, grille, black trim, another groove). Only soft shading stays a 0.2 mm step
  or is left out.
- Every groove end must be visibly connected (third Epiq review). Touching the next part
  at a corner, or stopping a fraction of a mm short of the edge, reads as cut off. Run the
  line a few px on into the part it meets (grille, air curtain, headlight glass, black trim,
  another groove) or right off the silhouette, and check each end in `tools/ends_view.py`.
  A groove cuts only its own part (owner's BMW review: the hood line had notched the
  headlight housing where it ran into it). Put the groove floors, end caps and gaps in before
  every part a groove runs into (headlights, grilles, black trim, inlays): each part then fills
  its own shape again, keeps its own height, and the groove ends exactly at its edge. Body
  grooves cut only the body, black grooves only black parts.
- A hard edge inside one part is not a groove (fourth Epiq review: the bumper corner edge
  beside the headlight, the edge from the air curtain to the grille frame). Show it as a
  0.2 to 0.4 mm height step. Grooves are for gaps between parts and for the creases the
  owner has confirmed.
- Corners of black trim: check whether they bulge outwards or cut inwards, on the better-lit
  side of the car, and trace them with enough points to keep the curve.
- The lower bumper needs the same detail as the grille: the rail under the fins, the bars
  and slot of the valance with its dividers, the splitter's proud bar and sunk band.
- Fifth Epiq review, the owner's choices for that car (ask before repeating them elsewhere):
  no blank badge for lettering on the hood (left flat), no fender-bumper seam or step in
  the corner above the headlight (left flat), and the headlight lens modules as white
  inlays flush with the glass instead of see-through holes.
- A black opening must not end in a straight cut where the car's carries on: on the Epiq the
  air curtain's dark channel runs on up beside the headlight to its top corner. Follow each
  dark opening in a brightened crop to where it really ends.
- Free-standing fins and bars between see-through slots: at least 0.6 mm wide (0.42 mm on
  the Epiq was too fragile for the owner); slots between them can go down to about 0.55.
- Parking sensors are not modeled (the owner confirmed on the RAV4).
- Only grooves the car has. The Epiq has no hood-fender line (its hood runs out to the
  edge); the owner had it removed. A bright or dark edge at the side of the hood is not
  proof of a seam: look for it in other photos of the car or ask.
- Black areas must not be flat. Give grilles and valances their real structure with
  0.4 to 1 mm steps (slot, panel, mesh, intake) and make meshes see-through: for a
  honeycomb grille, wide flat hexagon cells about 2.5 x 0.9 mm with 0.4 mm webs, rows
  following the grille's curve, trimmed by the frame like the real mesh. Do not invent a
  pattern (slits, wavy slats): if the photo is too dark to show the mesh, ask the owner
  for a close-up.
- Dark is not always black. Brighten the photo before deciding: on the Mazda the lower
  bumper looked black but was body color with small black openings. Body color should
  flow unbroken where it does on the car (lips, corners); do not let black cut it.
- The bottom edge is rarely a straight line. Trace the lower bumper like the rest.
- Curves must be smooth, not faceted: run every traced polygon through the smoothing
  (`finish` in the Mazda car.py), which keeps the traced points and real corners. Check
  that the silhouette moved less than 0.1 mm and the bounding box did not change.
- Keyring tab exactly as on the references (see House style); do not move it into the body.
- Soft studio light hides seams (owner's review of the ID.4): its first hood line followed the bright
  lip edge down to the light bar, where the car's runs straight across well above it, and a sharp
  bumper crease was missed. When the owner sends more photos of the same car, compare every line
  and detail against each of them, not only the gaps. Take shapes and the order of features from the
  extra photos (their perspective differs: proportions do not carry over by the badge scale) and
  positions from the main photo, mapped through features both show; then look for the faint line in
  the main photo on both sides. Measure a mesh's cells (pitch, rows, cell width and height) from
  column and row brightness profiles and check them in a zoomed overlay.

## Tracing a photo

1. Save the photo in `reference/` and work in its pixel coordinates.
2. Silhouette: scan each row for the first and last non-background pixel; this also gives
   the symmetry axis and the scale (car face = 62.5 mm).
3. Details: `tools/photo_grid.py` at 4x to 8x, also with gamma 0.4 for dark areas. For a
   thin dark line, take the darkest pixel across it every few px rather than reading it
   off the grid.
4. Trace the left half and mirror it. Keep each shared edge as one named point list and
   build the neighbouring polygons from that same list, so parts meet exactly.
5. After every build run `tools/overlay.py` and compare; fix anything more than about
   1 px off. Then look at `preview.png` and `tools/height_view.py`.
6. Before hand-over check every body: valid, the expected number of separate solids, and
   no slivers (solids under about 0.1 mm3), and that no part pokes outside the silhouette
   (compare bounding boxes). A void may overrun the outline; a black floor may not.
   Then run `tools/thin_view.py` and fix everything it lists except taper tips (see
   Printable widths).

## Making a new car

1. Get a straight-on front photo (or SVG/DXF outlines) from the owner. Do not invent
   a car's face from memory; ask for a reference.
2. Write `cars/<car>/car.py`: silhouette and keyring tab, then body, pockets, inlays and
   trim, following the house style above. Scale it so the keychain is about 70 mm wide
   including the tab. `cars/mazda3_2012/car.py` is the pattern to copy; the other five
   folders are specs extracted from the owner's own models (see Tracing a photo and
   What the owner expects).
3. Run `python tools/build.py cars/<car>/car.py`, look at `out/preview.png` and the
   overlay on the photo, and iterate until they match.
4. Leave the logo as a blank badge (see House style).
5. Commit the car folder including `out/` so the owner can download the files from GitHub.

## Printing

In Bambu Studio, import the STEP (or select all of a car's STLs together) and accept "load
as a single object with multiple parts"; then assign one filament per part.
