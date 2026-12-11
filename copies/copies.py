"""Files kept the same in more than one repository, on purpose: each repository stands on its own, so it holds its own copy
instead of sharing a library. Nothing in a build notices a stale one: a drifted linker config makes a cartridge that
links, boots and reads the wrong bank.

Each JSON file here is one set (forge check copies, or "copies/includes"):

  why    what they are, and which one to change when one is made from another
  same   groups of files, each "REPO:path"; every file of a group must be the same, byte for byte. A path ending in /
         is a folder, whose files must all match. A group may be {"files": […], "above": TEXT}: the files match down to the line
         that starts with TEXT, which one of them has, and each goes its own way below it

A repository that isn't checked out beside this one is skipped, and the check says so."""
import os


def files(data):
    """Every "REPO:path" a set names."""
    return [f for g in data.get('same', []) for f in (g['files'] if isinstance(g, dict) else g)]


def _read(root, f):
    repo, path = f.split(':', 1)
    full = os.path.join(root(repo), path)
    if path.endswith('/'):
        return {os.path.relpath(os.path.join(d, n), full): open(os.path.join(d, n), 'rb').read()
                for d, _, ns in os.walk(full) for n in ns if n != '.DS_Store'} or None
    return {'': open(full, 'rb').read()} if os.path.isfile(full) else None


def check(ctx):
    from cli import root
    out, away = [], set()
    for g in ctx.data['same']:
        names, above = (g['files'], g['above'].encode()) if isinstance(g, dict) else (g, None)
        here = []
        for f in names:
            repo = f.split(':', 1)[0]
            (here.append(f) if os.path.isdir(root(repo)) else away.add(repo))
        have = {f: _read(root, f) for f in here}
        out += [f'{f} is missing' for f in here if have[f] is None]
        have = {f: h for f, h in have.items() if h is not None}
        if above and have:
            lines = {f: h[''].split(b'\n') for f, h in have.items()}
            ends = [i for ls in lines.values() for i, l in enumerate(ls) if l.strip().startswith(above)]
            if not ends:
                if len(have) == len(names):
                    out.append(f"{' and '.join(have)}: neither has the line that starts \"{g['above']}\"")
                continue
            have = {f: {'': b'\n'.join(ls[:ends[0]])} for f, ls in lines.items()}
        if not have:
            continue
        first = next(iter(have))
        for f, h in have.items():
            for p in sorted(set(h) | set(have[first])):
                if h.get(p) != have[first].get(p):
                    out.append(f'{f}{p} differs from {first}{p}' + (' above the marker' if above else ''))
    if away:
        print(f"{ctx.target}: not compared with {', '.join(sorted(away))}, which aren't beside AC6502-FORGE", flush=True)
    return out
