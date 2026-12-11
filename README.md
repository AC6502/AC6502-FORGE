AC6502-FORGE
============

The command that makes and checks the files in the AC6502 repositories: the production files, parts lists, build guides,
board images and CAD parts, each from the KiCad files and the data beside them. AC6502 is a family of homebrew 65C02
computers.

**[Website](https://ac6502.org)** · **[Docs](https://docs.ac6502.org)** · **[Set it up](#set-it-up)**

**You don't need forge to build an AC6502, or to send a change.** Everything it makes is already in each repository, and
a pull request needs only the file you changed: we run forge on it for you. It's here for anyone who wants to see how
the files are made, or run it on a board of their own.

## Set it up

forge is written for macOS.

1. **Install what it uses:** [KiCad 10](https://www.kicad.org/) in `/Applications`, [Node.js](https://nodejs.org/) 22 or
   later, Python 3.12 and librsvg, which draws the pictures of the drawings (`brew install python@3.12 librsvg`).
   Google Chrome prints the build guides, and `forge bench` needs [cc65](https://cc65.github.io/) (`brew install cc65`).
2. **Clone it beside the repositories it works on,** in one folder. `--all` needs all five computers' repositories; work
   on one computer needs only that one.

   ```text
   AC6502/
     AC6502-FORGE/
     AC6502-ACE/  AC6502-COB/  AC6502-DEV/  AC6502-KIM/  AC6502-VCS/
   ```

3. **Build its Python environment,** once, which installs every Python package it needs inside its own folder: `zsh AC6502-FORGE/core/setup.sh`.
4. **Put `forge` on your path:** `ln -s "$PWD/AC6502-FORGE/forge" /opt/homebrew/bin/forge`, from that folder.

## Use it

Run it from inside the repository you're working on, and name the board or part:

```sh
cd AC6502-ACE
forge status                  # what's out of date, and why
forge make "ACE Board/1.1"    # make what's out of date for that board
forge check "ACE Board/1.1"   # check it: 0 faults when all is well
```

From anywhere else, put the repository in front of the name: `forge check "COB:Backplane/1.1"`. A long run stops first
and says what it would cost.

## Where to go next

- **[core/README.md](core/README.md):** the `forge` command in full: its targets, how it decides what's out of date, its
  checks and its editors.
- **[docs/tools.md](docs/tools.md):** what each folder here does, the records each repository keeps, and how to record a
  board order.
- **[docs/parts.md](docs/parts.md):** the common parts a new board is drawn with.
- **[docs/kicad-scripting.md](docs/kicad-scripting.md):** scripting KiCad without crashing it.
- **[cad/README.md](cad/README.md):** the plates, tops, enclosures and printed parts, and the family's standards for them.
- **[production/README.md](production/README.md):** the production files' settings.
- **[bench/README.md](bench/README.md):** `forge bench`, the test programs for a machine on the bench, and their log.
- **[docs/CONTRIBUTING.md](docs/CONTRIBUTING.md):** changing forge itself.

AC6502 is a family of five 65C02 computers: see [ac6502.org](https://ac6502.org) and
[the family in the docs](https://docs.ac6502.org/family/).

## Author

A.C. Wright

## License

[MIT](LICENSE). Bebas Neue, the font the logos and keycaps are drawn in, is under the SIL Open Font License
([logos/OFL.txt](logos/OFL.txt)).
