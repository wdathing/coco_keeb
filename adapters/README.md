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

## Ordering

Each adapter has two packages. Pick one:

| Build | Zip | Notes |
|---|---|---|
| **Rigid FR4** | `<project>/production/<project>_gerbers.zip` | Board files say **0.2 mm**. Simplest and cheapest. |
| **Flex + stiffeners** | `<project>/production/flex/<project>_flex_gerbers.zip` | Polyimide with an FR4 stiffener under the header and a PI stiffener behind the fingers. `FAB_NOTES.txt` is inside the zip. |

- **Thickness:** match the CoCo keyboard cable tail. Measure it with calipers at the
  contacts. A card that's too thick can spread the connector's contacts for good; one
  that's a little thin can be shimmed with Kapton tape on the back of the finger area
  (about 0.05 mm a layer). That makes 0.2 mm rigid the safe first try. Finished boards
  are about 0.04–0.05 mm thicker over the fingers (copper + gold).
- **Rigid 0.2 mm is floppy:** support the card while plugging in the ribbon cable, or
  glue a scrap of 1.6 mm FR4 under the header area.
- **Flex:** stiffeners are a flex-only process (PCBWay/JLCPCB won't add them to rigid
  FR4). The stiffener outlines are on the `Stiffener_FR4_Top` and `Stiffener_PI_Bottom`
  Gerbers (KiCad User.1 / User.2). Change the PI thickness in the order notes to give
  your measured cable thickness at the fingers (0.30 mm is noted as the default).
- **Surface finish:** ENIG (gold). Hard-gold "gold fingers" aren't needed, and no bevel.

## Check before ordering

The fingers are on **one side only**, so the card has a right way up. The silkscreen
says **CONTACTS UP**: fingers on the top face, finger 1 on the left when the card points
into the connector away from you. Check on a real CoCo 3 which face of its keyboard
connector carries the contacts and where pin 1 is. Turning the card over to reach
contacts on the other face would reverse the order (finger 1 → pin 16). If the CoCo's
contacts are on that side, the footprint needs mirroring (fingers on B.Cu with the order
reversed); don't just flip the card.

## Regenerating

`python3 scripts/gen_adapters.py --update` refreshes only the thickness and stiffener
drawings on the routed boards. Without `--update` it rewrites the schematics, the footprint
and **unrouted** boards. Route them again with the KiCadRoutingTools CLI, then run
`scripts/make_fab.sh <pcb> <out_dir> <zip_name> <sch>` to rebuild the rigid package, and
`EXTRA_LAYERS=User.1,User.2 scripts/make_fab.sh <pcb> <out_dir>/flex <zip_name>_flex` for the
flex one (then add `FAB_NOTES.txt` to the zip).
