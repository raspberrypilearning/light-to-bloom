# Wiring style

Conventions for generated wiring diagrams. Everything here was either **stated by
Marc** or **measured from his own sketches** — none of it is invented:

- `references/pico-1-led.fzz`, `references/pico-3-led.fzz`,
  `references/pico-1-led-foil-switch.fzz` — palette, curvature, bendable legs
- `diagrams/pico-pir-v2.fzz` — his correction to my PIR attempt; the source of
  the generous-arcs and pins-need-not-be-grouped rules
- `references/HC-SR04P-pico.fzz` — a 4-wire sensor fanned
  across the centre channel

**This file is the feedback loop.** When Marc moves a wire in Fritzing, run
`python3 tools/learn.py <edited.fzz>` to dump the new geometry, and update the
rules below to match. Read it before writing a diagram; it is the part that gets
things sent back.

His edits are safe to leave sitting there: `Sketch.save()` refuses to overwrite a
`.fzz` that has changed since it was generated, and `./build.sh <slug> --diagrams`
gets the edit onto the printed card without touching the script. See "Editing a
diagram by hand" in the README. Once the geometry is folded back in here and into
the script, `tools/rerender.py --adopt <name>` hands the file back to the script.

## Measured facts

| Property | Value | Notes |
|---|---|---|
| Wire thickness | `22.2222` mils | Every wire, no exceptions. Fritzing's default. |
| Curvature | **always** a bezier | Not one straight wire in any sketch. |
| Grid | 0.1in, `showGrid=0`, `alignToGrid=0` | Grid off, free placement. |
| Hole pitch | 9 px | Fritzing works at 90 DPI internally. |
| Centre channel | 27 px | 0.3in, between columns E and F. |

## Palette

Every colour below was measured from one of Marc's own sketches, not chosen:

| Name | Hex | Used for | Measured from |
|---|---|---|---|
| black | `#404040` | ground and general jumpers (not pure black) | pico-1-led |
| red | `#cc1414` | power / positive | pico-3-led |
| blue | `#418dd9` | signal | pico-1-led |
| orange | `#ef6100` | signal | pico-3-led |
| yellow | `#fff800` | signal | pico-pir-v2 |
| green | `#25cc35` | signal | HC-SR04P-pico |

Signals in a group get different colours (blue / orange / red on the 3-LED
sketch), so a reader can trace each one separately.

**Match a module's own lead colours** where it has them. The PIR's pigtails are
red/yellow/black, so its signal wire is yellow rather than blue.

## Curvature

Control points measured as (fraction along the wire, perpendicular offset as a
fraction of length):

| Wire | Length | cp0 | cp1 | equivalent `bow=` |
|---|---|---|---|---|
| blue signal | 45 px | 0.00 / −0.00 | 0.57 / −0.28 | −0.142 |
| orange signal | 63 px | 0.58 / −0.45 | 1.00 / 0.00 | −0.224 |
| red signal | 81 px | 0.57 / −0.50 | 1.00 / 0.00 | −0.248 |
| black jumper | 99 px | 0.42 / +0.15 | 0.80 / +0.05 | +0.101 |
| black jumper | 99 px | 0.37 / +0.19 | 0.89 / +0.04 | +0.117 |
| black jumper | 27 px | 0.00 / +0.00 | 0.54 / −0.43 | −0.214 |

The last column is what `tools/learn.py` reports: the single `bow` value that
reproduces the same visual arc in `bbwire`.

Reading of that data:

- **A single-sided bow**, never an S-curve: both control points sit on the same
  side of the straight line.
- **Perpendicular bulge is 0.15–0.50 of the wire's length.** Short wires bow
  proportionally harder (the 27 px jumper bows 0.43) and long runs bow more
  gently (0.15 on the 99 px jumpers).
- The exact control points are asymmetric because they were dragged by hand.
  `bbwire` emits a *tidied* version of the same shape: control points at 0.25
  and 0.75 along, both offset by `bow`, which gives a clean symmetric arc.

Default in code: `bow=0.22`. Pass `bow=0` for a straight wire, and flip the
sign to bow the other way.

### Parallel signals nest as concentric arcs

The three-LED sketch runs blue/orange/red from adjacent rows to adjacent rows
and gives each a progressively larger bow (0.28, 0.45, 0.50), so they nest like
contour lines instead of crossing. Reproduce that by increasing `bow` with
distance from the innermost wire.

## Layout habits

- Breadboard **landscape**, Pico at the left. (His three earliest sketches are
  portrait, but the landscape + Pico-left convention in rule 1 below is what he
  has since confirmed.)
- Components (LED, resistor) sit **off the board edge** with their bendable
  legs bent into the holes, rather than seated flat on the board. All six
  passives in the 3-LED sketch carry `legs=2`.
- Resistors span **4 rows** (0.4in, e.g. `21I -> 25I`) and LEDs span **3 rows**
  (e.g. `25J -> 28J`) because they are lifted off the board.
- **Repeated blocks step diagonally.** The three LED+resistor pairs are laid out
  as `R1 21I->25I`, `R2 22H->26H`, `R3 23G->27G`: each pair moves one row along
  and one column in, so nothing overlaps and the fan-out reads clearly.
- Rail wires all run from the same column to the adjacent rail hole with a
  gentle, consistent bow (+0.10 to +0.13).
- Wires run hole-to-hole; components bridge rows directly where they can.

## Rules (stated by Marc, 2026-08-03)

These are requirements, not preferences inferred from measurement.

1. **The Pico goes on the LEFT of the board, with GP0 and VBUS in row 1.**
   That is `pin 1 -> 1C` and `pin 40 -> 1H`, which puts the USB overhanging the
   left edge. Pins 1-20 then run down column C and 21-40 down column H, over
   rows 1-20, leaving rows 21-30 for everything else. Convention, and it also
   satisfies the older rule that **the USB must be at the edge of the board** —
   never leave spare board rows beyond the USB end.
   The part must be rotated **270°**, not 90°, or the pin numbering runs off the
   left-hand end of the board.
2. **Nothing crosses anything, unless it cannot be helped.** Wires must not
   cross a component body, a component's legs, or another wire.
3. **Use as many wires as it takes.** For components with two pins, `N`
   components generally wants `N+1` wires. Do *not* economise by making two
   components share a row — give each its own rows and join them with wire.
   This is what makes rule 2 achievable.
4. **Components must actually be connected**, not merely drawn in the right
   place. See the netlist note below.
5. **Mirror a component when it makes the wiring neater.** An LED is mirrored so
   its cathode (the ground leg) is on the **right**, keeping it upright but
   letting ground leave from the outermost row instead of doubling back past the
   anode. Fritzing offers this as flip-horizontal; `bbwire` gets the same result
   with `write_fixed_part(..., mirror=True)`, which flips the artwork so
   connector geometry stays computable and the legs stay provably in their holes.
6. **A breadboard is not always needed.** A module wanting four jumpers goes
   straight onto the header. Use a breadboard when there are **resistors** — and
   then in the orientation below.
7. **Sensors run at whatever voltage their datasheet specifies.** Look it up. Do
   not assume, and do not generalise from another sensor.
   (Stated 2026-08-05, replacing an invented "sensors run at 3.3V" rule that had
   been wrongly recorded in this list as Marc's. It was wrong in both directions:
   an HC-SR501 PIR needs **4.5V** minimum and will not trigger at 3.3V, while an
   HC-SR04**P** ultrasonic is happy anywhere from **3V** to 5.5V. The plain
   HC-SR04 and the HY-SRF05 want **5V**. Same job, three different answers.)

## Sensor supply voltages, looked up

Recorded so the next diagram does not have to search again. Check any part not
listed here before wiring it.

| Module | Supply | Note |
|---|---|---|
| HC-SR04P ultrasonic | 3.0–5.5V | The wide-range variant; fine at 3V3, which also keeps Echo at 3.3V logic |
| HC-SR04 (plain) / HY-SRF05 | 4.8–5.5V | 5V part. Echo is then 5V logic and needs a divider before a GP pin |
| HC-SR501 PIR | 4.5–20V | Onboard regulator needs 4.5V; **will not work at 3V3**. OUT is 3.3V logic |
| AM312 / HC-SR505 mini PIR | 2.7–12V | Runs from either rail |

## Raspberry Pi

Same rules apply; the geometry differs.

- **Header layout.** `connectorN` is physical pin N+1. **Odd pins are the inner
  row, even pins the outer row** (nearest the board edge), 9 px pitch. A wire
  coming from above reaches an even pin first; reaching an odd pin means passing
  the outer row. `rpi.describe(cid)` spells this out.
- **Pins at the same x.** Pins 11 (GPIO17) and 12 (GPIO18) share an x on opposite
  rows, so wires to both pass very close — 4.5 px apart, against 7.7 px for
  GPIO27 (pin 13) or 8.9 px for GPIO22 (pin 15). It is clean, just the tightest
  sensible pairing. Marc's material uses GPIO17/GPIO18, so match that by default.
- **Standoff.** In `pi_srf05_direct.py` the sensor's pins sit 40 px above the
  Pi's top edge, and the sensor is centred over the span of header pins it wires
  to so the jumpers fan symmetrically.
- **Bodies are wired onto, not around.** Header pins sit on top of the Pi and a
  module's pins under its board, so pass `ignore_bodies=[pi, module]` and rely on
  the wire-vs-wire check.

### With a breadboard  (confirmed by `pi5_led.py`, 2026-08-03)

When resistors are involved, Marc wants the **breadboard above and the Pi below**,
board landscape, with the Pi in its natural orientation so its GPIO header runs
along the Pi's top edge facing the breadboard. Wires then run *up* from the header
into the board.

Built and verified in `diagrams/pi5_led.py`. Three facts came out of it:

- **The header and the board share a pitch**, both 0.1in = 9 px, so the two can
  be aligned exactly rather than approximately. With the half board at `(0, 0)`
  and the Pi at **x = -9**, pin 1 sits directly beneath row 2 and odd pin *n*
  beneath row `2 + (n-1)/2`: GPIO17 (pin 11) under row 7, GND pin 30 under
  row 16. Shift the Pi by whole multiples of 9 px to keep that alignment.
- **Standoff 40 px** from the board's bottom edge to the header pins — the same
  gap `pi_srf05_direct.py` uses — which puts the Pi's origin at y = 221.
- **Ground is cheap in this arrangement.** The W/X rails run along the bottom
  edge, which is the edge facing the Pi, so the return is a short rail hop
  rather than a run back across the board.

The Pi is also *wider* than a half board (314.9 px against 292.4), so it
overhangs slightly whatever you do. At x = -9 that reads as 9 px left and
13.5 px right, which looks deliberate.

**The composition is portrait** — 315 px wide by about 425 px tall — because the
Pi's own depth is stacked below the board's. Anything laying these out next to a
Pico diagram (which is landscape) has to cope with two different orientations;
the Skill Brick template does it with a `wiring_layout: columns` option.

### Consequences for layout

- An LED's artwork rises from its holes towards the top of the board, about
  67 px all told (36 px body + a 31 px default leg). The F–J half is only 36 px
  deep, so an LED placed there necessarily overhangs the top edge — which
  matches Marc's own habit of standing LEDs off the board edge. Put LED holes
  in column **J** and keep every wire in columns I/H/G, *below* the body.
- Ground via a rail reached by dropping straight down across the empty half of
  the board; that crosses only bare holes.
- The Pico body spans columns C–H, so only columns **A/B and I/J** are usable
  alongside it. Anything routed through D–G at rows 1–20 is hidden underneath.
- A return path cannot come back through the rows the outbound wires occupy.
  Reaching ground via a **rail** avoids this; trying to run the LED's cathode
  back along the board to a Pico GND pin forces a crossing every time.

## Route with generous arcs, not tight corridors  (from Marc's PIR v2)

My first PIR attempt threaded three nearly-flat wires down the narrow gap
between the Pico and a module's overhang, and concluded a full-size board was
required. That was wrong on both counts. The right approach:

- **Arc wires out into empty space.** Marc's 5V wire sweeps up over the top rail
  in a single big curve (bow 0.15 over 216px, so a ~33px bulge); the ground wire
  swings out below the board's centre (bow 0.40). Curves that big read clearly
  and never need to squeeze past anything. Don't hug the board.
- **Pins do not have to be grouped**, and shouldn't be if spreading them helps.
  Marc takes 5V from VBUS (row 1), signal from GP16 (row 20) and ground from
  **pin 18 on the opposite side of the Pico**, running that wire across the
  centre channel to column A. Picking whichever pin is nearest each destination
  beats forcing everything down one side.
- **Match a module's own lead colours.** The PIR's pigtails are red/yellow/black,
  so the signal wire is yellow (`#fff800`), not blue.
- **Wires may pass beneath a module that stands above the board** on pigtails or
  legs. Marc's routing runs under the PIR's case, so `crossings()` takes
  `ignore_bodies=` for exactly that. This is not a licence to cross a component
  sitting flat on the board.
- **The half board is preferred** (not mandated). The PIR fits at rows 25-27
  with its case overhanging the top-right corner.

### Two bowed wires that never converge can still cross

A bowed wire rises before it falls, so a second wire that is simply a horizontal
*translate* of the first must cut through it — even though the two never
converge and their endpoints are rows apart. The SRF05 diagram hit this with
Trig and Echo running side by side.

Fix by staggering **both** the start and the landing column, so the pair are
vertically separated rather than shifted copies of each other. Landing three or
four wires in successive columns (I, H, G, F) also keeps them visually distinct.

### Land near the source pin

Given a choice of GPIO, pick one close to where the wire is going. Short wires
need less bulge to clear obstacles, which leaves more room before they start
interfering with each other. Echo also wants a pin to the *right* of Trig's, so it
is a short hop rather than a second long sweep alongside it.

Sweeping `bow_px` from 10 to 58 in steps of 2 across SRF05 pairings, the closest
pair tolerated the widest range — Trig GP13 / Echo GP15 passed for 14 of the
swept values, against 10 for the more distant Trig GP9 / Echo GP15.

Corollary: **don't send everything down one side.** Sending the SRF05's ground
across the channel as well crowds three wires into the 12 px strip between the
Pico's bottom edge and column A. With the distant pins first tried (Trig landing
row 12, Echo row 15) that left only **2** passing bow values against **7** with
ground kept in the upper half.

The two rules compound: with the final *closer* pins the penalty shrinks to 10
against 14, because shorter wires need less bulge and so crowd less. Keeping
ground out of the crossing group remains the safer default, but the gain comes
mostly from choosing near pins in the first place.

### If you *do* run wires as a parallel bundle

Sometimes wanted, but it is not the default. Three rules, or it crosses itself:

1. **Equal bulge in pixels, not as a fraction of length** — `bow_px=` not `bow=`.
   An equal fractional bow makes the longest wire bulge furthest and lift over
   its neighbours' endpoints; the crossing checker caught exactly this.
2. **Monotonic ordering** — sort start rows and landing rows the same way.
3. **Clustered start rows**, so earlier wires don't thread past later ones' holes.
4. **Space the landings.** Wires landing in adjacent holes interleave at the
   ends, where each one's bow collapses to nothing.

## Breadboard parts

Geometrically identical 30-row half boards exist under two moduleIds: the newer
`0152b316-…` (used here) and the older `13f88e58…` in Fritzing's *obsolete*
folder, which Marc's v2 uses. Both are 292.4 x 189px at 9px pitch; only the
artwork differs, so they are interchangeable.

## Breadboards other than the half board need rescaling

Every breadboard in the bundled library **except** the newer half board was drawn
for 72 DPI, so its holes come out at 7.2 px instead of the true 0.1in = 9 px.
Mixing one with a correctly scaled part means pins never line up with holes.
`write_fixed_part(..., scale=DPI_72_TO_90)` restates the physical size; the
830-point board then measures 6.50 x 2.10in, which is correct.

## Crossings are checked, not eyeballed

`Sketch.crossings()` flattens each wire's bezier and tests it against every
other wire, every component body, and every leg; `assert_no_crossings()` fails
the build. Intersections within a few pixels of a wire end are ignored, since
wires legitimately meet legs at the holes they share.

This matters because a bowed wire can pass within a pixel or two of a leg and
look fine at one zoom level and wrong at another. In several layouts here two
wires look like they touch and provably do not — and in one case the reverse,
where a pair that looked fine were crossing.

When tuning, prefer a value in the **middle of the range that passes** over the
first one that works, and sweep configurations **in-process** (see the README —
writing variants to a temp file gives false results).

## Connectivity is verified, not eyeballed

`Sketch.nets()` computes real nets from the breadboard's 64 bus definitions
(60 row strips + 4 continuous rails), plus wires and seated contacts.
`assert_connected()` fails the build if a link is missing.

This caught a genuine bug: `seat()` originally declared connections only for the
pins named in its mapping, so 38 of the Pico's 40 pins sat in holes while being
electrically floating — which is exactly why the first LED was not grounded even
though the picture looked right. Seating now connects every pin that lands in a
hole, the way Fritzing does by proximity.

## Bendable legs

LEDs and resistors declare `legId` on their connectors. Fritzing supplies a
*default* leg if the sketch does not write one, which is what makes bodies float
away from their holes. Two details matter:

- The leg's anchor is the **first point of the `<line>`**, not its centre.
  Using the centre misplaces the part by half a leg.
- The second point gives the part's intended leg length — 30.77 px for the 5 mm
  LED, which is where Marc's own ~30 px legs come from.

`seat()` writes explicit legs solved from the true anchor, so tips land dead in
their holes; `lift=` adds length on top of the default.
