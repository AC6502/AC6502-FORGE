# Contributing

For anyone changing forge itself. To change a board, a part or a program, see the `CONTRIBUTING.md` in that repository:
you don't need forge for that.

## What you need

Everything in [Set it up](../README.md#set-it-up). For a change that reaches every computer, all five KiCad repositories
(AC6502-ACE, -COB, -DEV, -KIM and -VCS) beside this one.

## Changing a tool

1. **Find it.** [tools.md](tools.md) says what each folder does. [core/registry.json](../core/registry.json) says what
   each kind of file is made from, by which script; change that file, not `core/cli.py`, to change what forge knows.
2. **Change it,** then run `forge status --all`. It lists every file the changed tool makes, as `code`.
3. **Make those files again:** `forge make --changed --all`. A file is written only where it comes out different, so the
   diffs in the other repositories show exactly what your change does.
4. **Check them:** `forge check --changed --all`.
5. **Push the repositories it changed first, and this one last.** forge takes `origin/main` as the record of what is up
   to date. A tool pushed before the files it makes would leave them looking current when they aren't.

## Checks

- **`forge check --changed --all`** reports 0 faults.
- **`forge check forge-scope --all`** and **`forge check forge-code --all`**, after a change to `core/` or to what a CAD
  script imports. The first makes each edit in [core/scope.json](../core/scope.json) and fails if forge marks more or
  less than it lists. The second fails if a script isn't in the registry's `code` for a kind that loads it.

## Conventions

- **Forge may run a repository's own tools. A repository's `make` or `npm` never needs forge,** so a builder can work in
  any repository without it.
- **The family's standards live here,** such as the parts catalog ([bom/catalog.json](../bom/catalog.json)), the card
  edge and the plates' measurements. One board's facts live in its repository's `Data/`.
- **A rename ends in [core/retired.json](../core/retired.json).** Add the old name there in the same change, and
  `forge check retired-names` finds every mention left in any repository.
- **An exception names its issue.** A check that lets something wait says which GitHub issue ends the wait, and fails
  when the exception is no longer needed.
- **A check says what is wrong and where,** in one line, and writes nothing the repository tracks.
- US English, and the names: AC6502 (the family), A.C. Wright (the author), A.C. Wright Design (the copyright holder).

## Reading a pull request

forge runs the repository's own tests and scripts. Read the diff of a pull request before running forge on it.

## Sending a change

Open a pull request here with the change to forge, and say which files it makes again. We make and push them in the
other repositories.
