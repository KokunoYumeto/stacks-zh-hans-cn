"""Validate only the regenerated French reader and its actual local references."""
from __future__ import annotations

import argparse
import collections
import hashlib
import importlib.util
import json
import re
import subprocess
from pathlib import Path
from urllib.parse import unquote, urlsplit


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reader", type=Path, required=True)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("fr_reader", Path(__file__).with_name("build_faithful_french_reader.py"))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    build = json.loads((args.reader / "BUILD_VALIDATION.json").read_bytes())
    if build["status"] != "CONVERSION_PASS" or len(build["chapters"]) != 116:
        raise ValueError("Incomplete conversion")
    pages, inventory, errors = {}, [], []
    for path in sorted(args.reader.glob("*.html")):
        raw = path.read_bytes()
        text = raw.decode("utf-8")
        page = module.Page()
        page.feed(text)
        pages[path.name] = page
        inventory.append({"path": "fr/" + path.name, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest().upper()})
        duplicate = [name for name, count in collections.Counter(page.ids).items() if count > 1]
        if duplicate:
            errors.append([path.name, "duplicate_ids", duplicate[:10]])
        if '<html lang="fr">' not in text or text.count("<h1>") != 1:
            errors.append([path.name, "language_or_heading"])
        if 'id="faithful-french-reader"' not in text or 'id="faithful-french-edition"' in text:
            errors.append([path.name, "edition_notice"])
        if re.search(r'[A-Z]:[\\/](?:Users|stacks_fr)|Bearer\s+[A-Za-z0-9]|ghp_[A-Za-z0-9]', text):
            errors.append([path.name, "private_material"])
    if len(pages) != 118:
        errors.append(["scope", "French page count", len(pages)])
    other_paths = set(subprocess.check_output([
        "git", "-C", str(args.repo), "ls-tree", "-r", "--name-only", "HEAD", "--", "zh", "ja", "ko", "en", "assets", "index.html",
    ], text=True).splitlines())
    link_count = 0
    for filename, page in pages.items():
        for href in page.links:
            parsed = urlsplit(href)
            if parsed.scheme or parsed.netloc:
                continue
            link_count += 1
            target = (Path("fr") / (unquote(parsed.path) or filename)).as_posix()
            target = str(Path(args.repo / target).resolve().relative_to(args.repo.resolve())).replace("\\", "/")
            if target.startswith("fr/") and target.endswith(".html"):
                name = Path(target).name
                if name not in pages:
                    errors.append([filename, "missing_french_page", href])
                elif parsed.fragment and unquote(parsed.fragment) not in set(pages[name].ids):
                    errors.append([filename, "missing_anchor", href])
            elif target not in other_paths and not (args.repo / target).is_file():
                errors.append([filename, "missing_file", href])
    for row in build["chapters"]:
        raw = (args.reader / (row["stem"] + ".html")).read_bytes()
        if hashlib.sha256(raw).hexdigest().upper() != row["html_sha256"]:
            errors.append([row["stem"], "conversion_output_hash"])
        if len(pages[row["stem"] + ".html"].math) != row["math_nodes"]:
            errors.append([row["stem"], "formula_count"])
    report = {
        "status": "PASS" if not errors else "FAIL", "source_units": 116, "html_pages": len(pages),
        "local_french_links_checked": link_count, "formula_nodes_exact": build["formula_nodes_exact"],
        "source_labels": build["source_labels"], "source_mutations": 0, "errors": errors,
        "files": inventory, "human_review_claimed": False, "full_visual_or_language_audit_claimed": False,
    }
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in report.items() if key not in ["errors", "files"]}))
    print(json.dumps(errors[:20], ensure_ascii=False))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
