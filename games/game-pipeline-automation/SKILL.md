---
name: game-pipeline-automation
description: Use when setting up or fixing a game art and build pipeline in any engine: importing art or AI-generated assets, image import settings and texture sizes, batch import and export of hundreds of files, validating meshes, AI asset quality gates, CI and a test runner, build exports, or auditing assets before shipping. Engine-agnostic: principles, numbers, and checks that transfer; adapt the implementation to your engine's API.
license: MIT
---

# Game Pipeline Automation (engine-agnostic)

Adapted from `scenario-godot-pipeline-automation` (Scenario Labs, MIT) —
the expert knowledge distilled out of its Godot-specific implementation.
The Godot original proves each claim live in Godot 4.7.2 with measured
numbers; this version keeps the numbers and the checks, and leaves the API
calls to your engine.

Expert level here means the pipeline is evidence: a manifest is written
before the import and checked after, audits reject bad assets, and every
failure names its stage. The stance: fix import settings before the first
import, prove the run on a file, then scale to hundreds.

## Stance (the expert delta)

1. **Fix import settings before the first import.** A one-line import
   override changes the output. Set anisotropy, loop mode, texture
   filter and mipmaps in the imported definition. In the original, a
   32 px filter-off texture that was 4 KB on disk became a 16 KB
   uncompressed texture at runtime; after the first import, the project
   must be reimported.
2. **Keep a manifest of accepted assets.** The asset catalog is written
   before the import and checked after. One line per accepted asset:
   source, destination, type, triangle count, tags, license and vendor.
3. **Put an audit between import and use.** After import, audit rejects
   a file that costs more than 3x the category triangle budget or has an
   absurd aspect ratio. In the original, 3 of 12 AI-generated files were
   rejected (69k to 181k triangles).
4. **Parse bytes, not paths.** A raw asset file is binary data with a
   header and chunk sizes. Parse the header and chunk bytes, never the
   file name or its extension.
5. **A test must be seen failing.** A test that never fails proves
   nothing. Each test in the suite had a failing version: wrong values,
   skipped code, a swapped variable.
6. **Judge an export by its artifact.** An exit code of 0 does not mean a
   build exists. A web export that was skipped entirely still returned 0
   with no file. Verify the output exists, is over a size threshold, and
   (for a web build) has the expected number of sections in its project
   file.
7. **The importer is a program you can read.** Read its source before
   trusting it, because behavior that differs from the documentation is
   a source bug until proven otherwise.

## Establish first

- The scope: a one-off test render or a full 200-file pipeline.
- Game type (2D, 3D, mobile, web), art style, which asset types (GLB,
  textures, music, generated speech).
- The AI vendor, its cost, and its API key location (env var or secret
  store: never committed).
- CI provider (GitHub Actions, GitLab CI, Jenkins) and whether the
  runner is a container, a VM, or a self-hosted box.
- The budget for a single run (time and credits): a run is a real
  number of files, and files times generation time is the total.

## Workflow

1. **Set up.** Copy the project, keep the import cache, run the test
   suite once so the baseline is visible. GATE: tests pass and the run
   is under the duration budget.
2. **Manifest.** Write the asset manifest. GATE: one line per asset,
   4 fields each, a unique id, a source, a destination and a vendor.
3. **Generation.** Write one prompt per asset. GATE: prompts are saved,
   generation output matches the manifest, and no duplicate textures.
4. **Import.** Write an import preset with explicit settings, then run
   it. GATE: timings recorded per stage; 0 missing textures on the
   first run; the asset manifest reads in the engine.
5. **Audit.** Run the asset audit. GATE: reject ratio, one line per
   rejection with the reason, no rejected file used.
6. **Test suite.** GATE: full suite passes, and each failing version of
   each test is recorded as a commit or a note.
7. **Export.** GATE: the output artifact exists, is over the size
   threshold, and its project file has the expected sections.

## Numbers

| Value | Measured (original's machine) | Relative to |
| --- | --- | --- |
| Full pipeline, 200 files | 21.8 to 24.2 s | ingest 0.6 to 1.4 s, import 17.4 to 19.7, texture pass 0.4 to 0.5, import 1.9 to 2.7, audit 0.6 to 0.7 |
| Rerun with nothing changed | 0 files reimported | import cache hits |
| One file changed | 4 files touched | the file plus its dependencies |
| Basis Universal embed | 13.8 to 14.4 s | imported dir 80.6 MB vs 154.5 MB (about 48% smaller) |
| Reject line | over 3x the category triangle budget | 3 of 12 AI files, 69k to 181k triangles |
| Test-runner exit codes | 0 pass, 100 failures, 101 orphans, 103 headless refused, 104 version unsupported, 105 script errors | runner |
| CI script exit codes | 10 import, 11 tests, 12 export produced no file | CI |
| Import settings | anisotropy and loop in the imported definition; loop mode in the audio file | first import only |

## Quality gates

- **Measurable:** manifest, audit report, test suite and export artifact
  all exist and pass. Rejected files are named. The rerun touches 0
  files; one changed file touches exactly its dependencies.
- **Visual:** a windowed render of the imported scene, opened. Look for
  missing textures, wrong filter or anisotropy, and a broken loop.

## Common mistakes

| Mistake | What it looks like | Fix |
| --- | --- | --- |
| Importing before the preset is written | defaults baked in; a reimport needed | write the preset first |
| Trusting exit code 0 | a skipped export looks like a success | verify the artifact exists and has size |
| Judging an asset by its file name | a misnamed file slips through | parse the header bytes |
| A test that never fails | a suite that passes on broken code | a failing version per test |
| No audit between import and use | a 181k-triangle AI file ships | reject over 3x the category budget |
| Hard-coded credentials | secrets in git | env vars or a secret store |

## What this version drops (and why)

The Godot original's runnable layer is Godot-only and is intentionally
left out here: the `gd_pipeline` Python toolkit, GDScript AgentKit code
(pipeline, import, audit, test runner, CI scripts), `EditorImportPlugin`
/ `ResourceImporter` API calls, and headless `godot` commands. What
remains is the part that transfers: the manifest-first discipline, the
audit reject line, the parse-bytes rule, the test-must-fail rule, and the
judge-by-artifact rule. If you later adopt a specific engine, re-attach
that engine's API to each check — the numbers don't change.
