# F265's repair, rechecked on 0.48.40 — and the two states it still passes

`launch.py` (0.48.40) answers F265 with two claims: a first install the host cuts short **finishes by
itself**, and a later start **repairs what an earlier one left**. Both were put to a clean export of
v0.48.40 on 2026-12-16, at load ~50. Both hold. Two states still pass the walk, and this is the
record of them.

## What holds

| claim | how it was put | result |
|---|---|---|
| a cut-short install finishes by itself | fresh copy, no venv, **its own empty `UV_CACHE_DIR`**; `launch.py stdio`, whole process group killed 25 s in, with 2 of 206 packages unpacked | the detached `prepare` survived the kill and finished **466 s later**: 206 packages, `pyvenv.cfg` present, RECORD walk clean |
| a later start repairs a missing file | deleted `yaml/_yaml…so` | walk named `pyyaml`, `--reinstall-package` restored it |
| a later start repairs a short file | copied `anyio/__init__.py`, halved the copy, moved it over the original, so uv's cache copy stayed whole | walk named `anyio`, reinstall restored it to the shared inode, right size, clean bytes |

For scale: a plain `launch.py prepare` on a clean export took **188 s** with the shared cache warm —
six times the 30 s a host gives a start. That is the gap the detached preparation closes.

## What still passes the walk

1. **A `RECORD` that is cut is read as a complete one.** `incomplete_packages` catches a missing
   `RECORD` (`OSError`) but not a partial one: a cut row fails `len(row) == 3` and is dropped, and
   `any([])` over no rows is `False`. Put three ways to `certifi`, each with a file the full `RECORD`
   lists deleted from disk: cut at a row boundary, cut mid-row, emptied — **all three: package
   complete, missing file unseen.** The code comment claims the opposite ("no `RECORD`, half a
   `RECORD`, or a file it lists is not there").
2. **"Still incomplete" is followed by "the environment is complete".** When a reinstall does not
   repair a package, `prepare` says so and then returns 0, and `main` prints the all-clear over it.
   Reached here only by damaging uv's cache entry (below), so how a real start reaches it is open —
   but wherever the first sentence prints, the second contradicts it.

## The rake this probe stepped on, recorded so nobody repeats it

uv hardlinks from its cache: `typing_extensions.py` in the venv had **207 links**, one inode shared
with `/data/uv` and every venv on the machine holding that wheel. Truncating it *in place* therefore
shortened the cache copy too, so `--reinstall-package` relinked the same short bytes — which looked
like a failure of the repair and was not. A host kill cannot do that. **Never write in place inside a
uv venv on this machine**: copy, damage the copy, move it over, as the `anyio` row above does. The
file was restored over the same inode from a clean 4.16.0 install, byte-identical.
