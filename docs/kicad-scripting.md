# Scripting a board with pcbnew

`pcbnew` is only in KiCad's own Python:
`/Applications/KiCad/KiCad.app/Contents/Frameworks/Python.framework/Versions/Current/bin/python3`. In KiCad 10.0.3 it
crashes easily, and a crash puts a macOS crash window on the screen. A script that edits a board follows these rules:

- **Read before you remove.** After `board.Remove(item)`, any object read earlier in the same process can dangle
  (pcbnew prints `detected a memory leak of type 'PCB_TRACK *'`), and the process segfaults, often during Python's
  shutdown. Read every list and every footprint first, collect what goes, remove it all last, then save.
- **Skip Python's shutdown.** End with `sys.stdout.flush()` and `os._exit(0)` after `pcbnew.SaveBoard(...)`, on the
  error path too, so the interpreter's final clean-up never touches a dangling object.
- **Hold the board.** Keep `LoadBoard()`'s result in a variable for as long as its footprints are used.
- **Never call `pcbnew.WriteDRCReport`.** It always segfaults outside KiCad. Run `kicad-cli pcb drc` instead.

After any run, `ls ~/Library/Logs/DiagnosticReports/Python-*.ips` shows whether it crashed, even if its output looked
fine.

## Other traps in KiCad's files and tools

- **Never write a file KiCad has open.** A `~*.lck` lock file beside it means KiCad has it open.
- **More calls segfault:** the zone filler (`ZONE_FILLER`), editing a zone's outline, and `Flip()` on a footprint
  that isn't on the loaded board. A pipe into `grep` hides the crash's exit status, 139: check `pipestatus` in zsh.
- **After a `Remove`, do the next step in a new process.** Delete dangling tracks with `schematic/drcprune.py`,
  which asks KiCad's DRC for them round by round. A hand-written test misses tracks that end inside a via, and cuts
  real routes.
- **A pcbnew save rewrites more than the board.** It rewrites `.kicad_pro` and `.kicad_prl` with defaults (restore
  them from git), and it rewrites a KiCad 9 file in KiCad 10's format, reordering its items. Compare Gerbers as
  geometry or as sorted lines, with `revision-audit/gproof.py`, which ignores pad and drill sizes; for a swap that
  changes those, count the drill hits per tool, or trust only gproof's byte-wise `DIFF` lines. Every save also
  reorders a logo's polygons, so run `forge apply logo-embed REPO "Board" REV` after the last save, and
  edit logos only as text. Check the saved file (its footprints, tracks and pads, DRC and parity), not the exit code.
- **Moving parts or tracks by editing the `.kicad_pcb` text** leaves the project files alone, but makes the saved pour
  fill stale. Refill it with `kicad-cli pcb drc --refill-zones --save-board`.
- **There is no headless "Update PCB from Schematic".** Build a board by `FootprintLoad(lib_dir, name)` for each
  component in the netlist, with `SetPath(KIID_PATH('/'+tstamp))`, `SetSheetname('/')`, `SetSheetfile(...)`, its
  fields and its pads' nets; then `kicad-cli pcb drc --schematic-parity` proves the link. The family's PCBs put the
  board's corner at (100, 75).
- **In KiCad's own "Update PCB from Schematic", tick "Update footprint fields from symbols",** or parity reports
  `footprint_symbol_field_mismatch` (the dialog's own count leaves these out).
- **Swapping or updating a footprint by script:** `FOOTPRINT` has no `GetFieldByName` (use `HasField` and
  `GetField`). After `FootprintLoad`, copy the position, orientation, path, sheet name and file, attributes, fields,
  each pad's net and each pad's `SetPinFunction` and `SetPinType`, or the copper Gerbers' pad attributes differ.
  There is no headless "Update Footprints from Library" either: set the library copy's orientation and position to the
  board's, `Duplicate()` its graphics in, and set each pad's shape, size, corner ratio, drill and layers from the
  library's pad (stop if any pad would move); add the new items, and remove the old ones last. For a part on the
  bottom side, flip it to the top, update it, and flip it back.
- **Footprint snap points** (`(point (at X Y) …)` on F.Fab, in DIP sockets, D-subs and others) are in board
  coordinates: moving or rotating a footprint as text must move its points too.
- **A script that writes a `.kicad_sch`** must keep three UUIDs the same: the file's top-level `(uuid …)`, every
  symbol's `(instances (project … (path "/<uuid>")))`, and the `sheets` and `top_level_sheets` UUID in the
  `.kicad_pro`. Otherwise every unlabeled net vanishes from the netlist and ERC calls those wires dangling. Grep the
  three UUIDs, and count the nets in a fresh `kicad-cli sch export netlist`.
- **When parsing a kicadsexpr netlist,** end the components section at `(libparts`.
- **`.kicad_pro` `drc_exclusions` entries** are `[ "type|x_nm|y_nm|mainUuid|auxUuid", "" ]`, matched exactly and
  kept sorted. kicad-cli's JSON gives the UUIDs but not the marker's position: for `pth_inside_courtyard` it is
  `pad.GetPosition()`; for `courtyards_overlap` it is `A.Collide(B, 0, None, loc)` with
  `A = fpA.GetCourtyard(pcbnew.F_CrtYd)`. Prove an exclusion with `kicad-cli pcb drc --exit-code-violations` at the
  default severities.
- **`kicad-cli` reads only `KICAD10_3DMODEL_DIR` reliably,** and KiCad 10's library has `.step` models, not `.wrl`.
