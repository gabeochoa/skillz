#!/usr/bin/env python3
"""Gate model provenance: every shipped model listed, grounded, sane.

Pure Python + Pillow + NumPy. Walks a resources tree for .gltf/.glb/.obj
models and checks each against the sources manifest (MODEL_SOURCES.md):

  unlisted   a model no manifest entry covers (file, folder, or glob)
  stale      a manifest entry naming a path that no longer exists
  grounding  min_y outside [-0.15, 0.05] m (--allow-grounding glob
             exempts birds, hanging props, centre-origin packs)
  generator  asset.generator contradicts the manifest row's claim
             (human-made vs script-generated; derived LODs exempt)
  unit scale max dimension over --max-dim-m (default 60) or under
             0.01 m (probable cm/mm export; flat indicator planes
             pass on their width)
  dead       (--code-dirs) no code/data file references the model

Manifest coverage understands the shapes real manifests use: exact
paths, folder prefixes (`models_kaykit/trees`), comma lists in one
table cell, and globs (`models_kaykit/*/*_low.gltf`). The generator
string of each glTF is reported so human-made vs script-generated
classification stays auditable against the manifest's Source column.

Usage:
    asset_provenance_check.py --models-dir resources/ \
        --manifest resources/MODEL_SOURCES.md \
        [--code-dirs src,resources/maps] [--max-dim-m 60]
    asset_provenance_check.py resources/   (positional alias)

Exit codes: 0 = pass, 1 = gate failed, 2 = bad input.
"""
import argparse
import fnmatch
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gltfutil import GltfError, load_model, load_obj_bounds  # noqa: E402

MODEL_EXTS = (".gltf", ".glb", ".obj")
TEXT_EXTS = (".cpp", ".h", ".hpp", ".c", ".json", ".md", ".py", ".txt",
             ".toml", ".cfg", ".e2e", ".cards")


def _cell_tokens(cell):
    """Backticked/comma tokens of one cell, with prefix inheritance.

    Manifests write `models_kenney/foliage`, `park`, `tutorial` — bare
    continuations inherit the directory of the previous token.
    """
    raw = re.findall(r"`([^`]+)`", cell)
    if not raw:
        raw = cell.split(",")
    out, prefix = [], ""
    for part in raw:
        tok = part.strip().strip("|").strip().strip("`").strip() \
            .strip('"').strip("'")
        if not tok or "---" in tok:
            continue
        if "/" in tok:
            prefix = tok.rsplit("/", 1)[0]
            out.append(tok)
        elif prefix:
            out.append(prefix + "/" + tok)
            out.append(tok)
        else:
            out.append(tok)
    return out


def parse_sources(text):
    """Extract candidate path tokens from a Markdown sources manifest.

    Returns (all_tokens, first_column_tokens, token_source) where
    token_source maps a first-column token to its row's Source text
    (for generator-claim cross-checks). First-column table tokens are
    paths by construction; other tokens are prose-adjacent and treated
    more cautiously by the stale check.
    """
    tokens, first_col, token_source = set(), set(), {}
    for line in text.splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")] \
            if line.startswith("|") else [line]
        for ci, cell in enumerate(cells):
            for tok in _cell_tokens(cell):
                tok = tok.replace("\\", "/").rstrip("/")
                if " " in tok and "/" not in tok and "*" not in tok:
                    continue  # prose phrase, not a path
                tokens.add(tok)
                if ci == 0 and line.startswith("|"):
                    first_col.add(tok)
                    if len(cells) >= 3:
                        token_source[tok] = cells[-1]
    return tokens, first_col, token_source


HUMAN_EXPORTERS = ("blender", "unigltf", "unitygltf", "maya",
                   "3ds max", "substance", "zbrush", "cinema 4d")


def generator_class(generator):
    g = (generator or "").lower()
    if not g:
        return None
    if ".py" in g or "_generator" in g or "make_" in g:
        return "script"
    if any(name in g for name in HUMAN_EXPORTERS):
        return "human"
    return None


def claim_class(source_text):
    s = (source_text or "").lower()
    # "AI-generated (derived from human-made)" is a generated claim:
    # derived assets count as generated even when the parent was not.
    if "generated" in s:
        return "generated"
    if "human-made" in s or "human made" in s:
        return "human"
    return None


def covered(relpath, tokens):
    """Most specific covering token: exact > glob > longest prefix."""
    rel = relpath.replace(os.sep, "/")
    best, best_score = None, -1
    for tok in tokens:
        t = tok.replace(os.sep, "/")
        score = None
        if rel == t:
            score = 10000 + len(t)
        elif any(ch in t for ch in "*?["):
            if fnmatch.fnmatch(rel, t) or fnmatch.fnmatch(
                    os.path.basename(rel), t) or \
                    fnmatch.fnmatch(rel, t + "/*"):
                score = 5000 + len(t)
        elif rel.startswith(t.rstrip("/") + "/"):
            score = len(t)
        elif "/" not in t and os.path.basename(rel) == t:
            score = 1
        if score is not None and score > best_score:
            best, best_score = t, score
    return best


def stale_tokens(tokens, first_col, root):
    stale = []
    parent = os.path.dirname(root.rstrip("/"))
    for tok in sorted(tokens):
        t = tok.replace(os.sep, "/")
        if t.startswith(".") and "/" not in t:
            continue  # bare extension mention (`.gltf`)
        if "/" not in t and any(o.endswith("/" + t) for o in tokens):
            continue  # bare continuation; its prefixed form is checked
        pathish = any(c in t for c in "/_.-*")
        is_path = (tok in first_col and pathish) \
            or t.lower().endswith(MODEL_EXTS)
        if not is_path:
            continue  # table header, mesh name, or prose/code mention
        if any(ch in t for ch in "*?["):
            import glob as glob_mod
            pats = [t, t.replace("/*/", "/**/")] if "/" in t \
                else [t, "**/" + t]
            found = any(glob_mod.glob(os.path.join(base, p),
                                      recursive=True)
                        for base in (root, parent) for p in pats)
            if not found:
                stale.append(tok)
        elif not os.path.exists(os.path.join(root, t)) and \
                not os.path.exists(os.path.join(parent, t)):
            stale.append(tok)
    return stale


def find_models(root):
    found = []
    for dirpath, _dirs, files in os.walk(root):
        for f in sorted(files):
            if f.lower().endswith(MODEL_EXTS):
                found.append(os.path.join(dirpath, f))
    return found


def referenced_basenames(refs_root):
    refs = set()
    for dirpath, dirs, files in os.walk(refs_root):
        dirs[:] = [d for d in dirs if d not in (".git", "__pycache__")]
        for f in files:
            if not f.lower().endswith(TEXT_EXTS):
                continue
            path = os.path.join(dirpath, f)
            try:
                if os.path.getsize(path) > 2_000_000:
                    continue
                with open(path, encoding="utf-8", errors="replace") as fh:
                    text = fh.read()
            except OSError:
                continue
            for name in re.findall(r"[\w./-]+\.(?:gltf|glb|obj)\b", text):
                refs.add(os.path.basename(name))
                refs.add(name.replace(os.sep, "/"))
    return refs


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("root", nargs="?", help="resources tree (or repo root)")
    ap.add_argument("--models-dir", help="alias for the positional root")
    ap.add_argument("--sources", "--manifest", dest="sources",
                    help="sources manifest (default: "
                         "<root>/MODEL_SOURCES.md)")
    ap.add_argument("--code-dirs",
                    help="comma list of dirs to scan for model "
                         "references (dead-asset check)")
    ap.add_argument("--check-refs", action="store_true",
                    help="flag models no text file references (dead)")
    ap.add_argument("--refs-root", help="tree to scan for references "
                    "(default: parent of root if root is resources/)")
    ap.add_argument("--max-dim-m", type=float, default=60.0,
                    help="maximum allowed model dimension, metres")
    ap.add_argument("--strict", action="store_true",
                    help="stale entries and dead assets fail too")
    ap.add_argument("--allow-grounding", action="append", default=[],
                    help="glob of models exempt from grounding "
                         "(birds, hanging props, centre-origin packs)")
    ap.add_argument("--allow-floating", action="append", default=[],
                    help="alias of --allow-grounding")
    ap.add_argument("--json", action="store_true")
    args = ap.parse_args(argv)

    if not args.root and not args.models_dir:
        print("error: give a root or --models-dir", file=sys.stderr)
        return 2
    root = os.path.abspath(args.models_dir or args.root)
    if not os.path.isdir(root):
        print(f"error: not a directory: {root}", file=sys.stderr)
        return 2
    sources = args.sources
    if not sources:
        for cand in (os.path.join(root, "MODEL_SOURCES.md"),
                     os.path.join(root, "resources", "MODEL_SOURCES.md")):
            if os.path.isfile(cand):
                sources = cand
                break
    if not sources or not os.path.isfile(sources):
        print("error: sources manifest not found; pass --sources",
              file=sys.stderr)
        return 2
    model_root = root if os.path.basename(root) != "resources" or \
        os.path.isfile(os.path.join(root, "MODEL_SOURCES.md")) else root
    if os.path.basename(os.path.dirname(sources)) == "resources" and \
            os.path.isdir(os.path.join(root, "resources")):
        model_root = os.path.join(root, "resources")
    with open(sources, encoding="utf-8") as f:
        tokens, first_col, token_source = parse_sources(f.read())

    refs = None
    if args.code_dirs:
        refs = set()
        base = os.path.dirname(model_root) \
            if os.path.basename(model_root) == "resources" else model_root
        for d in args.code_dirs.split(","):
            refs |= referenced_basenames(os.path.join(base, d.strip()))
    elif args.check_refs:
        refs_root = args.refs_root or (
            os.path.dirname(model_root)
            if os.path.basename(model_root) == "resources" else model_root)
        refs = referenced_basenames(refs_root)

    models, failures, warnings = [], [], []
    for path in find_models(model_root):
        rel = os.path.relpath(path, model_root)
        entry = {"file": rel.replace(os.sep, "/"),
                 "covered_by": covered(rel, tokens), "failures": []}
        if entry["covered_by"] is None:
            entry["failures"].append("unlisted in sources manifest")
        try:
            if path.lower().endswith(".obj"):
                info = load_obj_bounds(path)
            else:
                info = load_model(path)
            bmin, bmax = info["bounds_min"], info["bounds_max"]
            height = float(bmax[1] - bmin[1])
            max_dim = float((bmax - bmin).max())
            entry["generator"] = info["generator"]
            entry["min_y"] = round(float(bmin[1]), 4)
            entry["height_m"] = round(height, 3)
            entry["tri_count"] = info["tri_count"]
            exempt = any(
                fnmatch.fnmatch(entry["file"], pat)
                or fnmatch.fnmatch(os.path.basename(path), pat)
                for pat in args.allow_grounding + args.allow_floating)
            # Embed allowance: roots/boulders sink 10-30% by design,
            # so the sunk bound scales with height (blueprint flat
            # bound is the floor of the allowance).
            embed_allow = max(0.15, 0.30 * height)
            if bmin[1] > 0.05 or bmin[1] < -embed_allow:
                msg = (f"grounding: min_y {bmin[1]:.3f} m outside "
                       f"[-{embed_allow:.2f}, 0.05]")
                if exempt:
                    warnings.append(f"{entry['file']}: {msg} (exempt)")
                else:
                    entry["failures"].append(msg)
            if max_dim > args.max_dim_m:
                entry["failures"].append(
                    f"unit scale: max dimension {max_dim:.3f} m "
                    f"(limit {args.max_dim_m} m)")
            elif max_dim < 0.01 and info["tri_count"] > 2:
                entry["failures"].append(
                    f"unit scale: max dimension {max_dim:.3f} m "
                    "(under 0.01 m; probable mm export)")
            # Generator vs manifest claim cross-check.
            claim = claim_class(token_source.get(
                entry["covered_by"] or "", ""))
            gen_class = generator_class(info["generator"])
            entry["claim"] = claim
            entry["generator_class"] = gen_class
            derived = any(t in os.path.basename(path)
                          for t in ("_low", "_LOD"))
            if claim == "human" and gen_class == "script":
                entry["failures"].append(
                    f"generator mismatch: manifest claims human-made "
                    f"but generator is '{info['generator']}'")
            elif claim == "generated" and gen_class == "human" \
                    and not derived:
                entry["failures"].append(
                    f"generator mismatch: manifest claims generated "
                    f"but generator is '{info['generator']}' "
                    "(derived LODs keep the parent generator and are "
                    "exempt by name)")
        except (GltfError, OSError, KeyError, IndexError) as exc:
            entry["failures"].append(f"unreadable: {exc}")
        if refs is not None:
            name = os.path.basename(path)
            rel_fwd = rel.replace(os.sep, "/")
            if name not in refs and rel_fwd not in refs and \
                    not any(r.endswith("/" + name) for r in refs):
                msg = "dead: referenced by no code/data file"
                if args.strict:
                    entry["failures"].append(msg)
                else:
                    warnings.append(f"{entry['file']}: {msg}")
        models.append(entry)
        for fail in entry["failures"]:
            failures.append(f"{entry['file']}: {fail}")

    stale = stale_tokens(tokens, first_col, model_root)
    for tok in stale:
        msg = f"stale manifest entry (path missing): {tok}"
        if args.strict:
            failures.append(msg)
        else:
            warnings.append(msg)

    generated = sum(1 for m in models if ".py" in m.get("generator", ""))
    report = {"root": model_root, "sources": sources,
              "model_count": len(models),
              "script_generated_count": generated,
              "models": models, "stale_entries": stale,
              "warnings": warnings, "failures": failures}
    if args.json:
        print(json.dumps(report, indent=1))
    else:
        print(f"{len(models)} models under {model_root} "
              f"({generated} script-generated by generator string)")
        for w in warnings:
            print(f"WARN: {w}")
        for fail in failures:
            print(f"FAIL: {fail}")
        print("PASS" if not failures else "GATE FAILED")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
