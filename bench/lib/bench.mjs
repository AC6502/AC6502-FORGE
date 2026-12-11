// What the bench tools share: where things are, how a program is built, and the images the
// summaries check against. Everything is found from this file's place in AC6502-FORGE's bench/lib/,
// with the other repositories beside AC6502-FORGE.

import { execFileSync } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, realpathSync } from 'node:fs'
import { dirname, join, sep } from 'node:path'
import { fileURLToPath } from 'node:url'

export const LIB = dirname(fileURLToPath(import.meta.url))
export const HERE = dirname(LIB)                 // bench/
export const FORGE = dirname(HERE)               // AC6502-FORGE
export const PROGRAMS = join(HERE, 'programs')
export const BUILD = join(FORGE, 'work', 'bench')   // builds: git ignores work/
export const KICAD = dirname(FORGE)              // the folder the repositories sit in

/** The folder of one of the five repositories, beside this one: repoDir('ACE'). */
export const repoDir = (r) => join(KICAD, `AC6502-${r}`)

/** The KiCad repository this run is for: FORGE_REPO (forge sets it), or the one the current folder is in; or null. */
export const THIS_REPO = process.env.FORGE_REPO || (['ACE', 'COB', 'DEV', 'KIM', 'VCS'].find((r) =>
  existsSync(repoDir(r)) && `${realpathSync(process.cwd())}${sep}`.startsWith(`${realpathSync(repoDir(r))}${sep}`)) ?? null)

export const sleep = (ms) => new Promise((done) => setTimeout(done, ms))

/** The value after a flag in argv, or undefined. */
export const arg = (name, args = process.argv) => {
  const i = args.indexOf(name)
  return i > 0 ? args[i + 1] : undefined
}

/** A timestamp for file names: 2026-11-28T14-05-09. */
export const stamp = (d = new Date()) => d.toISOString().replace(/[:.]/g, '-').slice(0, 19)

/** A run's label as it goes into a file name. */
export const slug = (s) => (s ? s.replace(/\W+/g, '_') : '')

/**
 * Builds programs/NAME.asm into work/bench/OUT.prg (OUT defaults to NAME) with the machine's
 * include and linker files, and returns the program's bytes.
 */
export function buildPrg(name, { defines = [], out = name, sub = '' } = {}) {
  const dir = join(BUILD, sub)
  mkdirSync(dir, { recursive: true })
  const prg = join(dir, `${out}.prg`)
  execFileSync('cl65', ['-t', 'none', '-C', join(LIB, 'prg.cfg'), '--asm-include-dir', LIB,
    '--asm-include-dir', PROGRAMS, ...defines.flatMap((d) => ['--asm-define', d]),
    '-g', '-Ln', join(dir, `${out}.lbl`), '-l', join(dir, `${out}.lst`), '-o', prg, join(PROGRAMS, `${name}.asm`)],
  { stdio: ['ignore', 'inherit', 'inherit'] })
  return readFileSync(prg)
}

/**
 * The machine's BIOS image, which the summaries decode ROM pages from: --bios FILE, BIOS_IMAGE,
 * or work/bench/BIOS.bin. ROM images aren't kept in git: copy the release the machine runs (from
 * AC6502-BIOS) to work/bench/BIOS.bin, or name it.
 */
export function biosImage(args = process.argv) {
  const p = arg('--bios', args) ?? process.env.BIOS_IMAGE ?? join(BUILD, 'BIOS.bin')
  if (!existsSync(p)) {
    throw new Error(`no BIOS image at ${p}: copy the machine's BIOS release to work/bench/BIOS.bin, or give --bios FILE`)
  }
  return p
}

/** The loader cart's fingerprinted image: --image FILE, or work/bench/CartReads-1M.crt (build.mjs makes it). */
export function cartImage(args = process.argv) {
  return arg('--image', args) ?? join(BUILD, 'CartReads-1M.crt')
}
