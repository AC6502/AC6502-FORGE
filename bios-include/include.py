"""A 6502 include against a build of the BIOS release it describes (forge check bios-include).

Each JSON file here names an include, the BIOS release (a tag of AC6502-BIOS, beside this repository), the ROM names the
BIOS doesn't define (allow) and, for a PICOVDP include, AC6502-PICOVDP's SPEC.md. The release is built in a temporary
folder, which needs cc65. When a BIOS release changes the Kernal, name its tag here.

Checks:

  Equates     Every symbol in INC (:= or =) that BIOS.dbg defines at scope 0
              has the BIOS's value.
  Jump table  Every jumptable.json entry is in INC at its address.
  Stale       Every := symbol in INC valued $A000-$FFFF is defined by the
              BIOS, or named in allow.
  Names       SPEC values are VC_*, and BIOS names are copied from BIOS.inc.
              BIOS.inc's own VDP_* names for SPEC values stay internal to the
              BIOS, so every VDP_* symbol in INC must be a Kernal RAM variable
              ($0300-$03FF) that BIOS.dbg defines.
  SPEC        With a SPEC.md: every register name in §5
              has a VC_REG_<NAME> at its block address ($10 and up for the
              aliases at $02-$06), and every status register in §6 has a
              VC_STAT<n> equal to n. The STAT8-STAT15 collision map is
              VC_STAT_COLLIDE, its first selector.
"""

import json
import os
import re
import subprocess
import tempfile

NAME = r"[A-Za-z_][A-Za-z0-9_]*"
EQUATE = re.compile(r"^\s*(" + NAME + r")\s*(:?=)\s*([^;]*?)\s*(?:;.*)?$")
TOKEN = re.compile(r"\s*(\$[0-9A-Fa-f]+|%[01]+|[0-9]+|" + NAME + r"|<<|>>|[-+*/|&^~()])")


def read_include(path):
    """Return {name: (expression, is_absolute, line number)} in file order."""
    equates = {}
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            m = EQUATE.match(line)
            if m:
                name, op, expr = m.groups()
                if name in equates:
                    raise ValueError(f"{path}:{n}: {name} defined twice")
                equates[name] = (expr, op == ":=", n)
    return equates


def evaluate(expr, values):
    """Evaluate a ca65 constant expression, or return None if a name is unknown."""
    out, pos = [], 0
    while pos < len(expr):
        m = TOKEN.match(expr, pos)
        if not m:
            raise ValueError(f"can't parse {expr!r}")
        tok, pos = m.group(1), m.end()
        if tok[0] == "$":
            out.append(str(int(tok[1:], 16)))
        elif tok[0] == "%":
            out.append(str(int(tok[1:], 2)))
        elif tok[0].isdigit():
            out.append(str(int(tok)))
        elif tok[0].isalpha() or tok[0] == "_":
            if tok not in values:
                return None
            out.append(str(values[tok]))
        else:
            out.append("//" if tok == "/" else tok)
    return eval(" ".join(out), {"__builtins__": {}})


def resolve(equates):
    values, pending = {}, dict(equates)
    while pending:
        progress = False
        for name, (expr, _, _) in list(pending.items()):
            v = evaluate(expr, values)
            if v is not None:
                values[name] = v
                del pending[name]
                progress = True
        if not progress:
            names = ", ".join(sorted(pending))
            raise ValueError(f"unresolved symbols: {names}")
    return values


def read_dbg(path):
    """Return {name: value} for the scope-0 symbols that carry a value."""
    syms = {}
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.startswith("sym\t"):
                continue
            fields = dict(kv.split("=", 1) for kv in line.rstrip("\n")[4:].split(","))
            if fields.get("scope") != "0" or "val" not in fields:
                continue
            syms[fields["name"].strip('"')] = int(fields["val"], 16)
    return syms


def spec_section(text, number):
    """The body of a numbered SPEC section ("5. Register Map" to "6. ...")."""
    start = re.search(r"^%d\. .*\n-+\n" % number, text, re.M)
    end = re.search(r"^%d\. .*\n-+\n" % (number + 1), text, re.M)
    if not start or not end:
        raise ValueError(f"SPEC: section {number} not found")
    return text[start.end():end.start()]


def read_spec(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    registers = {}
    for m in re.finditer(r"^\| `\$([0-9A-Fa-f]{2})` \| `(" + NAME + r")` \|",
                         spec_section(text, 5), re.M):
        # An aliased name appears twice; the block address is the higher one.
        value = int(m.group(1), 16)
        registers[m.group(2)] = max(value, registers.get(m.group(2), 0))
    status = {}
    for m in re.finditer(r"^\| (\d+)(?:–(\d+))? \| `STAT(\d+)`(?:–`STAT(\d+)`)? \|",
                         spec_section(text, 6), re.M):
        first = int(m.group(1))
        if int(m.group(3)) != first:
            raise ValueError(f"SPEC §6: row {first} names STAT{m.group(3)}")
        name = "VC_STAT_COLLIDE" if m.group(2) else f"VC_STAT{first}"
        status[name] = first
    return registers, status


def faults(inc, dbg_file, jumptable, spec, allow):
    equates = read_include(inc)
    values = resolve(equates)
    dbg = read_dbg(dbg_file)
    allow = set(allow)
    problems = []

    for name, value in values.items():
        if name in dbg:
            if dbg[name] != value:
                problems.append(f"{name}: include ${value:04X}, BIOS ${dbg[name]:04X}")

    with open(jumptable, encoding="utf-8") as f:
        table = json.load(f)
    for addr, name in table.items():
        want = int(addr.lstrip("$"), 16)
        if name not in values:
            problems.append(f"jump table: {name} ({addr}) missing")
        elif values[name] != want:
            problems.append(f"jump table: {name} at ${values[name]:04X}, BIOS {addr}")

    for name, (_, absolute, line) in equates.items():
        if absolute and 0xA000 <= values[name] <= 0xFFFF and name not in dbg:
            if name in allow:
                allow.discard(name)
                continue
            problems.append(f"stale: {name} = ${values[name]:04X} (line {line}) not in the BIOS")
    for name in sorted(allow):
        problems.append(f"allow: {name}: not needed")

    for name, (_, _, line) in equates.items():
        if name.startswith("VDP_") and not (name in dbg and 0x0300 <= dbg[name] <= 0x03FF):
            problems.append(f"name: {name} (line {line}) is not a BIOS RAM variable; "
                            f"SPEC values are VC_*")

    if spec:
        registers, status = read_spec(spec)
        for label, rows, prefix in (("registers", registers, "VC_REG_"), ("status", status, "")):
            for spec_name, want in rows.items():
                name = prefix + spec_name
                if name not in values:
                    problems.append(f"SPEC {label}: {name} missing (${want:02X})")
                elif values[name] != want:
                    problems.append(f"SPEC {label}: {name} = ${values[name]:02X}, SPEC ${want:02X}")
        extra = sorted(n for n in values if re.fullmatch(r"VC_STAT\d+", n) and n not in status)
        for name in extra:
            problems.append(f"SPEC status: {name} is not a §6 status register")

    return problems


def check(ctx):
    from cli import root
    d = ctx.data
    at = lambda f: os.path.join(root(f.split(':', 1)[0]), f.split(':', 1)[1])
    need = [f.split(':', 1)[0] for f in (d['include'], 'BIOS:', d.get('spec', 'BIOS:'))]
    away = sorted({r for r in need if not os.path.isdir(root(r))})
    if away:
        return [f"needs {', '.join('AC6502-' + r for r in away)} beside AC6502-FORGE"]
    with tempfile.TemporaryDirectory() as t:
        tar = subprocess.run(['git', '-C', root('BIOS'), 'archive', d['bios']], capture_output=True)
        if tar.returncode:
            return [f"AC6502-BIOS has no {d['bios']}: git fetch --tags there"]
        subprocess.run(['tar', '-x', '-C', t], input=tar.stdout, check=True)
        r = subprocess.run(['make', '-C', t, 'build'], capture_output=True, text=True)
        if r.returncode:
            return [f"{d['bios']} didn't build: {r.stderr.strip()[-300:]}"]
        return faults(at(d['include']), f'{t}/BIOS.dbg', f'{t}/tests/fixtures/jumptable.json',
                      at(d['spec']) if d.get('spec') else None, d['allow'])
