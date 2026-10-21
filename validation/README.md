# Validation scope

`original_random_compositions.json` is the actual recorded check from the
original human-model random-composition implementation, before packaging.
It covers 100 seeds, waist-up camera bounds, retained church transforms and
the foreground figure's larger apparent head size. It is not a claim that
every possible seed, pose or manual edit is collision-free.

The featured hand-on-column arrangement and wall cross were subsequently
edited and viewed in Blender. The church-only preview was actually rendered.
The three bundled character previews show earlier random exploration poses,
not the featured hand-on-column arrangement.

The publication wrapper scripts have been checked for Python syntax, relative
project paths and required files. The complete public rebuild workflow was
not rerun during packaging; no extra render or background Blender process was
started for publication preparation.

`public_metadata.json` records the public-copy metadata cleanup. A single
fixed-size file-browser directory field was cleared in each public `.blend`;
mesh data and script blocks were not modified. Block offsets and compression
round trips were checked. These cleaned copies were not reopened in Blender
during packaging.
