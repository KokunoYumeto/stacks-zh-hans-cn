"""Convert the released faithful French sources, without changing any source text.

Uses the existing reader adapter's prose, reference and fallback conventions.
Only the French edition is generated. No TeX engine or translation model runs.
"""
from __future__ import annotations

import argparse
import collections
import hashlib
import html
import importlib.util
import json
import re
import subprocess
from html.parser import HTMLParser
from pathlib import Path

SOURCE_COMMIT = "0fca0328aaf6a995831bb95be7ee243563bc6658"
RELEASE = "https://github.com/KokunoYumeto/stacks-fr/releases/tag/fr-2026.09.30-faithful116-r1"
REVIEW = "https://github.com/KokunoYumeto/stacks-fr/blob/main/editions/2026-09-30-faithful116/restoration/INDEX.fr.md"
SOURCE_BASE = f"https://github.com/KokunoYumeto/stacks-fr/blob/{SOURCE_COMMIT}/editions/2026-09-30-faithful116/chapters/"
NOTICE = (
    '<section class="notice" id="faithful-french-reader">'
    '<strong>Traduction française restaurée du Stacks Project.</strong> '
    'Ce lecteur est régénéré à partir des sources françaises publiées le 30 septembre 2026, '
    'fondées sur le texte officiel au commit <code>a04446e57ec1fbc252a871afcec7752fb2807b14</code>. '
    'Les propositions d’errata et les ajouts mathématiques restent séparés du texte traduit. '
    'Aucune relecture humaine experte n’est revendiquée. '
    '<a href="../fr-edition-editoriale-20260921/index.html">Consulter l’ancien lecteur éditorial</a>.'
    '</section>'
)
FOOTER = (
    'Traduction initiale : OpenAI Codex — GPT-5.6 Sol, effort Ultra, selon le producteur. '
    'Restauration et régénération de ce lecteur : OpenAI Codex — GPT-6.1 Sol, effort Ultra. '
    'Premier adaptateur web : OpenAI Codex — GPT-6 Astra, effort Ultra. '
    'Aucune relecture humaine experte n’est revendiquée.<br>'
    'Les constructions TeX non prises en charge restent visibles sous forme de code. '
    'Le PDF et le LaTeX complet restent les supports de référence. '
    '<a href="reader-fr-restored-source.zip">Sources complètes du lecteur web et du texte LaTeX</a>.'
)


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest().upper()


def write_json(path: Path, data) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def math_nodes(node):
    if isinstance(node, list):
        return [item for child in node for item in math_nodes(child)]
    if isinstance(node, dict):
        if node.get("t") == "Math":
            return [node["c"][1]]
        return [item for child in node.values() for item in math_nodes(child)]
    return []


class Page(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids, self.links, self.math = [], [], []
        self.current_math = None

    def handle_starttag(self, tag, attrs):
        data = dict(attrs)
        if data.get("id"):
            self.ids.append(data["id"])
        if tag == "a" and data.get("href"):
            self.links.append(data["href"])
        if tag == "span" and "math" in data.get("class", "").split():
            if self.current_math is not None:
                raise ValueError("Nested math span")
            self.current_math = []

    def handle_data(self, data):
        if self.current_math is not None:
            self.current_math.append(data)

    def handle_endtag(self, tag):
        if tag == "span" and self.current_math is not None:
            value = "".join(self.current_math)
            if value.startswith("\\(") and value.endswith("\\)"):
                value = value[2:-2]
            elif value.startswith("\\[") and value.endswith("\\]"):
                value = value[2:-2]
            else:
                raise ValueError("Unexpected math delimiters")
            self.math.append(value)
            self.current_math = None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--renderer", type=Path, required=True)
    parser.add_argument("--sources", type=Path, required=True)
    parser.add_argument("--selection", type=Path, required=True)
    parser.add_argument("--templates", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    spec = importlib.util.spec_from_file_location("existing_reader", args.renderer)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    selection = json.loads(args.selection.read_bytes())
    edition = json.loads((args.renderer.parent / "inputs/editions.json").read_bytes())["fr"]
    originals = {row["stem"]: row for row in edition["chapters"]}
    rows = []
    for chosen in selection["sources"]:
        filename = f'{chosen["chapter"]:03d}_{chosen["stem"]}.fr.tex'
        raw = (args.sources / filename).read_bytes()
        if len(raw) != chosen["selected_bytes"] or sha(raw) != chosen["selected_sha256"]:
            raise ValueError(f"Released source does not match selection: {filename}")
        row = dict(originals[chosen["stem"]])
        row.update(raw=raw, filename=filename, reader_source_sha256=sha(raw))
        # Decode TeX accents in navigation titles; never edit the source itself.
        title = subprocess.check_output([module.PANDOC, "-f", "latex", "-t", "plain", "--wrap=none"], input=row["title"].encode()).decode().strip()
        row["title"] = title
        rows.append(row)
    if len(rows) != 116 or len({row["stem"] for row in rows}) != 116:
        raise ValueError("The reader must cover exactly the released 116 source units")
    edition["chapters"] = rows
    anchors = {}
    tags = dict((label, tag) for tag, label in (
        line.split(",", 1) for line in (module.AUTH / "tags/tags").read_text().splitlines()
        if line and not line.startswith("#")
    ))
    for row in rows:
        for label in module.labels_of(row["raw"], row["stem"]):
            if label in anchors:
                raise ValueError(f"Duplicate source anchor: {label}")
            anchors[label] = {"stem": row["stem"], "tag": tags.get(label)}
    args.out.mkdir(parents=True, exist_ok=True)
    ui = module.I18N["fr"]
    checks = []
    cache = {}
    if args.resume and (args.out / "BUILD_PROGRESS.json").is_file():
        cache = {row["stem"]: row for row in json.loads((args.out / "BUILD_PROGRESS.json").read_bytes())["chapters"]}

    def wrap(stem, body, title):
        template = (args.templates / (stem + ".html" if stem else "index.html")).read_text(encoding="utf-8")
        if template.count('<main id="reading">') != 1:
            raise ValueError("Invalid historical template")
        if stem:
            def peers(match):
                data = json.loads(match[1])
                data["fr"] = module.labels_of(next(row["raw"] for row in rows if row["stem"] == stem), stem)
                return '<script type="application/json" id="language-anchors">' + json.dumps(data).replace("<", "\\u003c") + '</script>'
            template, count = re.subn('<script type="application/json" id="language-anchors">(.*?)</script>', peers, template, flags=re.S)
            if count != 1:
                raise ValueError("Missing peer-anchor metadata")
        template = re.sub('<title>.*?</title>', '<title>' + html.escape(title) + ' · Stacks</title>', template, count=1)
        template = re.sub('<main id="reading">.*?</main>', lambda _: '<main id="reading">' + NOTICE + body + '<footer>' + FOOTER + '</footer></main>', template, count=1, flags=re.S)
        # French titles in the sidebar are decoded from the same fixed sources.
        template = re.sub('<aside>.*?</aside>', lambda _: '<aside>' + module.sidebar(edition, ui, stem) + '</aside>', template, count=1, flags=re.S)
        return template

    for index, row in enumerate(rows):
        prior = cache.get(row["stem"])
        page_path = args.out / (row["stem"] + ".html")
        if prior and prior.get("html_transport") == "LF" and prior["source_sha256"] == sha(row["raw"]) and page_path.is_file() and sha(page_path.read_bytes()) == prior["html_sha256"] and (prior.get("ordered_math_ast_exact_and_html_multiset_exact") or prior.get("ordered_math_ast_and_html_exact")):
            checks.append(prior)
            print(f'fr {index+1}/116 {row["stem"]}: verified conversion reused', flush=True)
            continue
        stats = {"math": 0, "fallbacks": [], "unresolved_references": []}
        ready = module.prepare(row["raw"].decode("utf-8-sig"), row["stem"], "fr", anchors, stats)
        converted = subprocess.run([module.PANDOC, "-f", "latex+raw_tex", "-t", "json"], input=ready.encode(), stdout=subprocess.PIPE, stderr=subprocess.PIPE, cwd=module.ROOT, timeout=120, check=True)
        ast = json.loads(converted.stdout)
        expected_math = [re.sub(r"\\hypertarget\{([^{}]+)\}\{\}", "", text) for text in math_nodes(ast)]
        ast = module.transform_ast(ast, stats)
        if expected_math != math_nodes(ast):
            raise ValueError(f'Math AST changed: {row["stem"]}')
        rendered = subprocess.check_output([module.PANDOC, "-f", "json", "-t", "html5", "--mathjax", "--wrap=none", "--shift-heading-level-by=1"], input=json.dumps(ast, ensure_ascii=False).encode(), timeout=120).decode().replace("\r\n", "\n")
        check = Page()
        check.feed(rendered)
        # Pandoc places source footnotes at the end of the HTML document.
        # The mathematical AST stays ordered; rendered formulas must match as
        # an exact multiset, including every footnote formula and multiplicity.
        if collections.Counter(expected_math) != collections.Counter(check.math):
            missing = collections.Counter(expected_math) - collections.Counter(check.math)
            extra = collections.Counter(check.math) - collections.Counter(expected_math)
            raise ValueError(f'HTML formula multiset differs: {row["stem"]}: missing={list(missing.items())[:3]}, extra={list(extra.items())[:3]}')
        expected_labels = {label for label, item in anchors.items() if item["stem"] == row["stem"]}
        if expected_labels - set(check.ids):
            raise ValueError(f'Missing labels in {row["stem"]}: {sorted(expected_labels - set(check.ids))[:8]}')
        if stats["unresolved_references"]:
            raise ValueError(f'Unresolved references in {row["stem"]}: {stats["unresolved_references"][:8]}')
        for label in expected_labels:
            if anchors[label]["tag"]:
                rendered = rendered.replace('<span id="' + label + '"></span>', '<a class="tag" id="' + label + '" href="#' + label + '">[' + anchors[label]["tag"] + ']</a>')
        previous = f'<a href="{rows[index-1]["stem"]}.html">← {ui["previous"]}</a>' if index else '<span></span>'
        following = f'<a href="{rows[index+1]["stem"]}.html">{ui["next"]} →</a>' if index + 1 < len(rows) else ''
        pager = '<nav class="pager">' + previous + following + '</nav>'
        tools = '<div class="tools"><a href="' + SOURCE_BASE + row["filename"] + '">LaTeX de ce chapitre restauré</a><a href="' + RELEASE + '">' + ui["downloads"] + '</a><a href="' + REVIEW + '">Motifs des restaurations</a></div>'
        sections = re.findall('<h([2-4]) id="([^"]+)">(.*?)</h\\1>', rendered, re.S)
        toc = '<details class="toc"><summary>' + ui["section"] + '</summary>' + ''.join('<a href="#' + ident + '">' + re.sub('<[^>]+>', '', name) + '</a><br>' for _, ident, name in sections) + '</details>'
        body = '<div class="eyebrow">Français / ' + f'{row["chapter"]:03d}' + '</div><h1>' + html.escape(row["title"]) + '</h1>' + tools + pager + toc + '<article class="chapter-body">' + rendered + '</article>' + pager
        result = wrap(row["stem"], body, row["title"]).encode()
        (args.out / (row["stem"] + ".html")).write_bytes(result)
        checks.append({
            "chapter": row["chapter"], "stem": row["stem"], "title": row["title"],
            "source_filename": row["filename"], "source_sha256": sha(row["raw"]),
            "html_bytes": len(result), "html_sha256": sha(result),
            "html_transport": "LF",
            "labels": len(expected_labels), "math_nodes": len(expected_math),
            "ordered_math_ast_exact_and_html_multiset_exact": True, "fallback_count": len(stats["fallbacks"]),
            "html_footnote_placement": "Pandoc footnotes are placed after the chapter text; every formula and multiplicity remains exact",
            "unresolved_references": stats["unresolved_references"],
            "pandoc_warnings": converted.stderr.decode()[:1500],
        })
        write_json(args.out / "BUILD_PROGRESS.json", {"complete": False, "chapters": checks})
        print(f'fr {index+1}/116 {row["stem"]}: {len(expected_math)} exact formulas; {len(expected_labels)} labels', flush=True)
    home = '<div class="eyebrow">Français / 116</div><h1>Le Stacks Project en français</h1><p class="lead">Lisez la traduction restaurée dans votre navigateur et suivez les renvois entre les chapitres.</p><div class="tools"><a href="introduction.html">Commencer la lecture →</a><a href="' + RELEASE + '">PDF, LaTeX intégral et sources complètes</a><a href="' + REVIEW + '">Dossiers de restauration</a></div><ol class="contents">' + ''.join('<li><a href="' + row["stem"] + '.html"><span class="chapter-number">' + f'{row["chapter"]:03d}' + '</span>' + html.escape(row["title"]) + '</a></li>' for row in rows) + '</ol>'
    (args.out / "index.html").write_text(wrap("", home, "Le Stacks Project en français"), encoding="utf-8")
    bib = subprocess.check_output([module.PANDOC, "-f", "bibtex", "-t", "csljson"], input=(args.sources.parent / "my.bib").read_bytes())
    bibliography = module.bibliography_html({row["id"]: row for row in json.loads(bib)})
    template = (args.templates / "bibliography.html").read_text(encoding="utf-8")
    template = re.sub('<main id="reading">.*?</main>', lambda _: '<main id="reading">' + NOTICE + '<h1>Bibliographie</h1>' + bibliography + '<footer>' + FOOTER + '</footer></main>', template, count=1, flags=re.S)
    (args.out / "bibliography.html").write_text(template, encoding="utf-8")
    write_json(args.out / "BUILD_VALIDATION.json", {
        "status": "CONVERSION_PASS", "source_commit": SOURCE_COMMIT, "source_mutations": 0,
        "chapters": checks, "formula_nodes_exact": sum(row["math_nodes"] for row in checks),
        "source_labels": len(anchors), "pandoc_version": subprocess.check_output([module.PANDOC, "--version"], text=True).splitlines()[0],
        "qualification": "Conversion checks, not a new language, proof or expert audit",
    })
    print("CONVERSION COMPLETE: 116 released source units", flush=True)


if __name__ == "__main__":
    main()
