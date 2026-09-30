"""Repair only French reader notices and edition links; preserve chapter bodies.

The pinned historical HTML is not silently represented as the restored edition.
This deterministic metadata patch is independent of mathematical conversion.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
from pathlib import Path


OLD = "https://github.com/KokunoYumeto/stacks-fr/releases/tag/fr-2026.09.21-complete116-r1"
NEW = "https://github.com/KokunoYumeto/stacks-fr/releases/tag/fr-2026.09.30-faithful116-r1"
DOWNLOAD = "https://github.com/KokunoYumeto/stacks-fr/releases/download/fr-2026.09.30-faithful116-r1/"
REVIEW = "https://github.com/KokunoYumeto/stacks-fr/blob/main/editions/2026-09-30-faithful116/restoration/INDEX.fr.md"
PINNED = "d2815a8bf8a275b491c44271f0f87d93b3214b39"
MARKER = '<main id="reading">'
NOTICE = (
    '<section class="notice" id="faithful-french-edition" aria-labelledby="faithful-french-title">'
    '<h2 id="faithful-french-title">Traduction française restaurée et lecteur historique</h2>'
    '<p>Le PDF et les sources publiés le 30 septembre 2026 rétablissent les lectures du Stacks Project '
    'officiel au commit <code>a04446e57ec1fbc252a871afcec7752fb2807b14</code>. '
    'Les corrections proposées et les ajouts restent séparés du texte traduit.</p>'
    '<p>Cette page HTML provient encore de l’édition du 21 septembre, qui comporte des modifications '
    'mathématiques éditoriales. Elle est conservée pour consultation historique : '
    '<strong>elle ne représente pas le texte de la traduction restaurée</strong>. '
    'Pour lire cette dernière, utilisez le PDF ou les sources ci-dessous.</p>'
    '<div class="tools">'
    f'<a href="{DOWNLOAD}01_stacks_project_french_complete_116.pdf">Lire le PDF restauré</a>'
    f'<a href="{DOWNLOAD}02_stacks_project_french_complete_116.tex">LaTeX intégral restauré</a>'
    f'<a href="{DOWNLOAD}03_stacks_project_french_complete_source.zip">Sources complètes et compilation</a>'
    f'<a href="{REVIEW}">Motifs des restaurations</a>'
    '<a href="https://doi.org/10.5281/zenodo.23069850">Version restaurée sur Zenodo</a>'
    f'<a href="{OLD}">Édition antérieure conservée</a>'
    '</div>'
    '<p>Traduction initiale : OpenAI Codex — GPT-5.6 Sol, effort Ultra, selon le producteur. '
    'Restauration et présent signalement : OpenAI Codex — GPT-6.1 Sol, effort Ultra. '
    'Aucune relecture humaine experte n’est revendiquée.</p>'
    '</section>'
)


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest().upper()


def git(repo: Path, *arguments: str) -> bytes:
    return subprocess.check_output(["git", "-C", str(repo), *arguments])


def transform(raw: bytes) -> tuple[bytes, list[dict]]:
    text = raw.decode("utf-8")
    if text.count(MARKER) != 1 or 'id="faithful-french-edition"' in text:
        raise ValueError("Expected one unpatched French reading area")
    if '<html lang="fr">' not in text:
        raise ValueError("Not a French reader page")
    operations = []
    old_href, new_href = f'href="{OLD}"', f'href="{NEW}"'
    count = text.count(old_href)
    if count:
        text = text.replace(old_href, new_href)
        operations.append({"old": old_href, "new": new_href, "count": count})
    text = text.replace(MARKER, MARKER + NOTICE, 1)
    result = text.encode("utf-8")
    inverse = text.replace(MARKER + NOTICE, MARKER, 1)
    for op in reversed(operations):
        if inverse.count(op["new"]) != op["count"]:
            raise ValueError("Inverse link count differs")
        inverse = inverse.replace(op["new"], op["old"])
    if inverse.encode("utf-8") != raw:
        raise ValueError("Metadata inverse changed historical chapter bytes")
    return result, operations


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    repo = args.repo.resolve()
    if git(repo, "rev-parse", "HEAD").decode().strip() != PINNED:
        raise ValueError("Historical Pages head differs from independently checked pin")
    pages = sorted((repo / "fr").glob("*.html"))
    if len(pages) != 118:
        raise ValueError(f"Expected 118 French pages, found {len(pages)}")
    planned = []
    for page in pages:
        rel = page.relative_to(repo).as_posix()
        raw = page.read_bytes()
        if raw != git(repo, "show", f"{PINNED}:{rel}"):
            raise ValueError(f"Uncommitted pre-existing page edit: {rel}")
        result, operations = transform(raw)
        planned.append((page, result, {
            "path": rel, "before_bytes": len(raw), "before_sha256": sha(raw),
            "after_bytes": len(result), "after_sha256": sha(result),
            "link_replacements": operations, "chapter_bytes_preserved_by_exact_inverse": True,
        }))
    # All preimages and inverses pass before any bulk mechanical edit is made.
    for page, result, _ in planned:
        page.write_bytes(result)
    report = {
        "schema": "french_reader_notice_repair_v1", "status": "LOCAL_VALIDATED",
        "historical_pages_commit": PINNED,
        "restored_release": NEW, "zenodo_doi": "10.5281/zenodo.23069850",
        "scope": "French HTML metadata and edition links only; mathematical bodies unchanged",
        "html_regenerated_from_restored_sources": False,
        "pages_checked": len(planned), "exact_inverses_passed": len(planned),
        "changes": [row for _, _, row in planned],
    }
    args.report.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"status": report["status"], "pages": len(planned), "exact_inverses": len(planned)}))


if __name__ == "__main__":
    main()
