# CoCo keyboard FFC → 2x8 header adapters

Two thin cards that plug into the CoCo 3's keyboard FFC connector in place of the
keyboard's flat cable. Each one brings the 16 matrix lines out to a 2x8 header that
matches **J7** (2.54 mm) or **J8** (2.0 mm) on the CoCo Pico keyboard board.

| Project | Header | Vias |
|---|---|---|
| `kb_ffc_to_2x8_2.54mm/` | 2x8, 2.54 mm pitch | 0 |
| `kb_ffc_to_2x8_2.00mm/` | 2x8, 2.0 mm pitch | 15 |

- **Mapping:** finger *n* → header pin *n*, the same as J1 → J7/J8 on the main board, so
  a straight 2x8 IDC cable from the adapter to J7/J8 is pin-for-pin with J1. Pin 3 is
  unused by the CoCo and is passed straight through.
- **Fingers:** 16 × 1.5 mm wide, 6 mm long, 2.54 mm pitch, on the **front (F.Cu) only**,
  stopping 0.5 mm from the card edge. The card is 40.64 mm wide (16 × 2.54), the width of
  a 16-way 0.1" FFC. A keep-out rule stops any track or via in the mating area.
- **Card size:** 40.64 × 24 mm.

## Ordering (JLCPCB)

Upload `<project>/production/<project>_gerbers.zip`.

- **Thickness:** choose it to match the FFC connector's opening. FFC is about 0.3 mm
  thick, so a ZIF/LIF connector made for FFC usually wants the thinnest rigid option
  (0.4 mm, or 0.6 mm if that's a snug fit). Measure the connector, or try a cheap rigid
  0.4 mm run first. A flex PCB with a stiffener under the header is also an option.
- **Surface finish:** ENIG (gold) for the fingers. The "gold fingers" option isn't needed.
- No bevel is needed: the fingers stop 0.5 mm short of the edge.

## Check before ordering

The fingers are on **one side only**, so the card has a right way up. The silkscreen
says **CONTACTS UP**: fingers on the top face, finger 1 on the left when the card points
into the connector away from you. Check on a real CoCo 3 which face of its keyboard
connector carries the contacts and where pin 1 is. Turning the card over to reach
contacts on the other face would reverse the order (finger 1 → pin 16). If the CoCo's
contacts are on that side, the footprint needs mirroring (fingers on B.Cu with the order
reversed); don't just flip the card.

## Regenerating

`python3 scripts/gen_adapters.py` rewrites the schematics, the footprint and **unrouted**
boards. Route them again with the KiCadRoutingTools CLI, then run
`scripts/make_fab.sh <pcb> <out_dir> <zip_name> <sch>` to rebuild the gerbers.
