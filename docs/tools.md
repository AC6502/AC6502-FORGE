# The tools, and the records they read

What each folder of AC6502-FORGE does, the records each KiCad repository keeps, and how to record an order.
[core/README.md](../core/README.md) explains the `forge` command itself.

## The tools

| Folder | What it does |
|---|---|
| `bom/` | `gen_bom.py` writes `BOM.md` and the carts; `apply.py` writes the parts catalog (`catalog.json`) into the KiCad files; `check.py` checks they all agree. `digikey.py` and `mouser.py` look parts up, with API keys from `.env`, which git ignores. |
| `production/` | The production files' one set of settings (`options.json`), the pinned Fabrication Toolkit (`plugin.json`), and the rotations its table gets wrong (`rotations.json`). `toolkit.py` runs the plugin headlessly for `forge make` (`revision.py` makes each revision's production files, schematic PDF, STEP model and images); `production.py --sync` writes the settings into every revision's folder, where the plugin's window reads them, and the plugin's `FT Rotation Offset` field onto each part `rotations.json` names on every revision not yet made. `--check` fails on a drifted setting, an unpinned plugin, a missing or stray offset field, or a placement file whose rotations aren't the plugin's. Every setting is explained in its README. |
| `revision-audit/` | `audit.py` checks every revision against the family's standard, including the IC silk rule (on a revision not yet made, a through-hole IC shows its value and a surface-mount IC hides it; designators and values sit centered at the footprint's short ends) and the reference size (1.0 mm, 0.15 mm stroke); `register.py` writes `REVISIONS.md`; `labels.py` gives each revision its label; `newrev.py` starts a new revision; `gproof.py` compares two revisions' Gerbers (`--no-fill` without the pours' fills); `jumper.py` sets a solder jumper's default as made (bridged or open) on a revision not yet made; `cadcheck.py` checks the top panels fit their boards. Its [README](../revision-audit/README.md) gives the rules for mounting holes. |
| `jumpers/` | Writes `Hardware/README.md`'s *Jumpers* section, and checks every jumper on every revision is in it. |
| `offboard/` | Writes `Hardware/README.md`'s *Off-board headers* section from the newest PCBs. |
| `bios/` | Writes `Hardware/README.md`'s *Works with the stock BIOS* section from `Data/bios.json`, and checks every revision has an entry. `gen.py --all --out PATH` writes the family's chart. |
| `schematic/` | Draws and checks the 6502 bus, cart and card connectors (`busfix.py`, `check.py`), and sets each global label's shape from the signal's flow (`flow.py`). |
| `library/` | Checks the KiCad libraries are the same in all five repositories, and renames parts across them. |
| `board-images/` | Renders the board images in `CAD/Images/`, for `forge make`. |
| `cad/` | The CAD parts and their drawings: each plate and each top from its own data file beside it, the jigs, the enclosure bases and the keycap sheets, made by `forge` and checked against the PCBs. `forge derive` proposes a top's shape from its board by the rules in `cad/tops.py`. The family's standards for plates and tops are in its README. `chips.py` puts each socketed chip into its socket in a board's 3D models, by the one rule in `chips.json` (a socket's size gives its chip, KiCad's plain chip seated on the socket's top; a module's socket is left for the module's own model), so the images, the STEP and the measured data show the board as built; `forge apply chips` runs it. |
| `consistency/` | `table.py --all` prints every board's newest revision against the family's rules. |
| `copies/` | The files kept the same in more than one repository, one set a JSON file: the 6502 includes, the Flash Cart's linker configs, the parts the two emulators share, the stylesheet and the pictures the two sites share, and the bench programs' files. `forge check copies` compares them, and the files any other repository lists in its own `Data/copies/`. |
| `bios-include/` | Checks `6502.inc` and `6502-VDP.inc` against a build of the BIOS release each describes, and `6502-VDP.inc` against AC6502-PICOVDP's `SPEC.md`. When a BIOS release changes the Kernal, name its tag in the JSON file here. |
| `firmware/` | `twins.json` lists the firmware kept as copies in more than one repository, such as the Storage Card Pro's SCP Controller (AC6502-COB) and the ACE SD Adapter's ASDA Controller (AC6502-ACE). `twins.py` fails if a copy differs from its twin anywhere but the files it may differ in, or if a tracked `.uf2` wasn't built from the sources beside it. |
| `measure/` | Measures one board, from its PCB and its STEP, into `CAD/Boards/`: the data every CAD part is made from. `forge measure` runs it. |
| `printed/` | The printed parts, each from a data file that lists its shape as plain steps (a block, a boss, a hole, a cut). `printed.py` makes the STL, `drawing.py` the dimensioned drawing. A new part needs a data file and no new script. |
| `cardedge/` | `standard.json` is the one card edge every card and cart shares: the outline, a cart's shell holes, no mask on the tab and no paste on the fingers. `cardedge.py` applies it to a revision not yet made, and checks every newest revision against it; revisions still waiting for their fix are listed in `Data/cardedge.json`. |
| `logos/` | `standard.json` is where a board's logo goes: on a card or cart, reading bottom to top on the left, 2.5 mm from the edge and centered on the body; on a breadboard helper, flat under the pin rows and centered on them; on any other board, along an edge on the line of its corner holes. `placement.py` moves the logo of a revision not yet made to its place, and checks every newest revision not yet made; logos still waiting for their move, and the owner's exceptions, are listed in `Data/logos.json`. `generate.py` draws a logo, "6502" and the board's name in Bebas Neue (`OFL.txt`), from the font's outlines to the design in `design.json`: `generate.py "Board" H --png` writes the footprint `6502 <Board> Logo <H>mm` and its picture in `CAD/Logos/`, and `--check` compares every footprint in the `6502 Logos` libraries with the logo drawn from its name. KiCad copies a footprint into the PCB when it is placed, so a redrawn logo reaches a board only through `embed.py`: `embed.py --apply` puts the library's logo into every revision not yet made, keeping the print's center (run `placement.py --check` after), and `--check` fails on any whose embedded logo differs from the library's. Made revisions keep the logo they were made with. |
| `build-notes/` | Builds the printed build guides, one for each computer and revision line, into `Docs/Build Guide/Rev X/<computer> Build Guide.pdf`. A guide's pages are written in `Data/build-notes/rev10.py` and `rev11.py`, with the blocks in `guide.py` and figures drawn from the boards' PCB files (`figs.py`, `pcb.py`); its jumper table comes from `jumpers.json` and its labels from `BOM.md`. `guides.py` builds each guide for `forge make`, through KiCad and Google Chrome; a guide whose pages come out the same keeps its PDF. |
| `bench/` | The bench's test programs and runners. A runner builds its program with cc65, sends it to a machine over the serial port (or to AC6502-EMULATOR with `--emulator`), and logs the run in the machine's repository: `Bench/LOG.md`, with the raw logs in `Bench/logs/<date>-<session>/` and a pointer in each other repository whose board was used. A run can't be made without being logged. `index.py --board NAME` gathers one board's entries from all five logs. Its README has the whole of a session. |

## Data

Each KiCad repository keeps its own records in its `Data/` folder:

| File | What it holds |
|---|---|
| `orders.json` | Each revision's order, status, test result and label. |
| `assignment.json` | Which catalog part each reference on each revision is. |
| `jumpers.json` | What each jumper is for, how it's shipped and what to do with it. |
| `offboard.json` | Exceptions to the off-board header rules. |
| `bios.json` | Whether each revision works with the stock BIOS: its category, a one-line reason and the reason's source. |
| `tindie.json` | Stock of each revision in the computer's Tindie listings, as last read. |
| `cardedge.json` | Newest revisions that don't meet the card edge standard yet, and the item that fixes each. Only in the repositories with cards or carts. |
| `logos.json` | Newest revisions not yet made whose logo isn't in its place yet, with the item that moves each (`pending`), and the boards the owner ruled keep their logo where it is, with the reason (`exceptions`). |
| `build-notes/` | The repository's build guides: `rev10.py` and `rev11.py`, the pages of each revision line's guide, with any helpers named `_<computer>_*.py`, and `built.json`, the digest each guide was last built from. |

Any repository beside forge, KiCad or not, can also keep `Data/copies/`: its own lists of files kept the same as another
repository's. Each is a JSON file in the same form as those in forge's `copies/`, which
[copies.py](../copies/copies.py) describes, and `forge check copies` reads them all. A file copied between the family's
public repositories goes in forge's lists; a repository's own list is for copies that only matter to it.

A change to one board's records is a commit to that board's repository only. `work/`, in AC6502-FORGE, holds generated
files, such as the audit and the cache, and git ignores it.

## Recording an order and an arrival

`Data/orders.json` records what has happened to each revision, under keys of the form `"ACE|ACE Board|1.1"`.
`revision-audit/register.py` writes `REVISIONS.md` and the README's *Which revision to make* table from it.

When a revision is ordered:

1. **Move its key** in `orders.json` from `drawn` into `ordered`, with a note such as "JLCPCB order Y104, 2026-11-28
   (PCBs only); not yet arrived". `register.py` looks in `drawn` before `ordered`, so the key must leave `drawn`.
2. **Take the board out of `pending`** in `Data/logos.json`, if it is there.
3. **Make and check the board:** `forge make "Board/Rev"`, then `forge check "Board/Rev"`.
   The audit runs, and `REVISIONS.md`, `BOM.md` and the rest are made again.
4. **Read the `BOM.md` diff.** An ordered board gains the *Known issues* rows written for made boards. By hand,
   change the README's "drawn and not yet made" wording and the revision's heading in `REVISIONS.md`'s History.

An ordered revision counts as made from then on: the production check stops comparing its placement files.

When the boards arrive:

1. **Compare the order with the files.** Download JLCPCB's order zip (`AC6502_<Board>_<Rev>_Y105.zip`, with the
   Gerbers and drill files under `<id>/yg/`). Extract it, and the tracked production zip
   (`git show HEAD:"Production/<Board>/Rev X/<file>.zip"`), into two separate empty folders, and `cmp` every file.
2. **Move the key** from `ordered` to `made`, as `["Y105", "<order date>", "<commit of the production zip>"]`, when
   every file is the same. If JLCPCB won't serve the zip, move it to `made_unchecked` with a note instead, and
   `REVISIONS.md` shows "Made, not compared".
3. **Update the label's reason** under `labels` in `orders.json`: "Not yet made" becomes what is now true. Then
   `forge make` and `forge check` the board.
4. **Change the hand-written text:** the revision's History heading in `REVISIONS.md` ("drawn, not yet made" becomes
   `**Rev X**`) and its last bullet; the board's **Status** line in `Hardware/README.md`; the revision's reason
   ("Not yet built") and source in `Data/bios.json`; and the firmware READMEs that name the revision. Then
   `forge make` again, because `bios.json` feeds `Hardware/README.md`'s *Works with the stock BIOS* section.
