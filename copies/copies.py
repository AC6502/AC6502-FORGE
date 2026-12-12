"""Files kept the same in more than one repository, on purpose: each repository stands on its own, so it holds its own copy
instead of sharing a library. Nothing in a build notices a stale one: a drifted linker config makes a cartridge that
links, boots and reads the wrong bank.

Each JSON file here is one set (forge check copies, or "copies/includes"). Any repository beside this one can keep sets of
its own, in Data/copies/, in the same form; forge check copies reads those too, and "REPO:copies" is one repository's alone.

  why    what they are, and which one to change when one is made from another
  same   groups of files, each "REPO:path"; every file of a group must be the same, byte for byte. A path ending in /
         is a folder, whose files must all match. A group may be {"files": […], "above": TEXT}: the files match down to the line
         that starts with TEXT, which one of them has, and each goes its own way below it

A repository that isn't checked out beside this one is skipped, and the check says so. A set that isn't written this way
fails: a group forge can't read is a group nothing compares."""
import os
import re

FILE = re.compile(r'[A-Z][A-Z0-9]*:.+')


def _group(g):
    """(files, above) of one group."""
    return (g.get('files'), g.get('above')) if isinstance(g, dict) else (g, None)


def files(data):
    """Every "REPO:path" a set names, whatever else is wrong with it."""
    same = data.get('same')
    names = [_group(g)[0] for g in (same if isinstance(same, list) else [])]
    return [f for ns in names if isinstance(ns, list) for f in ns if isinstance(f, str) and FILE.fullmatch(f)]


def malformed(data):
    """What is wrong with how a set is written, one line each."""
    out = [f'"{k}" isn\'t a key of a set: why and same are' for k in data if k not in ('why', 'same')]
    if not isinstance(data.get('why'), str):
        out.append('"why" must say what the files are')
    if not isinstance(data.get('same'), list) or not data['same']:
        return out + ['"same" must list the groups of files to compare']
    for i, g in enumerate(data['same'], 1):
        names, above = _group(g)
        if isinstance(g, dict) and (set(g) != {'files', 'above'} or not isinstance(above, str) or not above):
            out.append(f'group {i} must have "files" and "above", a line\'s text, and nothing else')
        if not isinstance(names, list) or len({str(f) for f in names}) < 2:
            out.append(f'group {i} must name two files or more')
            continue
        out += [f'group {i}: {f!r} isn\'t "REPO:path"' for f in names if not (isinstance(f, str) and FILE.fullmatch(f))]
    return out


def _read(root, f):
    repo, path = f.split(':', 1)
    full = os.path.join(root(repo), path)
    if path.endswith('/'):
        return {os.path.relpath(os.path.join(d, n), full): open(os.path.join(d, n), 'rb').read()
                for d, _, ns in os.walk(full) for n in ns if n != '.DS_Store'} or None
    return {'': open(full, 'rb').read()} if os.path.isfile(full) else None


def check(ctx):
    from cli import root
    bad = malformed(ctx.data)
    if bad:
        return [f'{ctx.data_path}: {b}' for b in bad]
    out, away = [], set()
    for g in ctx.data['same']:
        names, above = _group(g)
        above = above and above.encode()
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
