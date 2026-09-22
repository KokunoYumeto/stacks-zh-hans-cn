# Rebuild this reading interface / 重建 / 再生成 / 재생성 / Reconstruire

Python 3.11+ and Pandoc 3.6.4 or newer are required. Run:
`python build_multilingual.py --out ../rebuilt`
Then: `python validate_site.py ../rebuilt`.

中文：本目录包含固定版的完整章节 LaTeX、构建器与依赖清单。网页不是新的翻译或人工审校。
日本語：固定版の章別 LaTeX、生成器、依存情報を収録しています。新訳・人手による査読ではありません。
한국어: 고정된 장별 LaTeX, 생성기 및 의존성 정보를 포함합니다. 새 번역이나 인간 검토가 아닙니다.
Français : ce dossier contient tous les chapitres LaTeX figés, le générateur et ses dépendances. Ce n’est ni une nouvelle traduction ni une relecture humaine.

The exact input identity is in `inputs/editions.json`. Original PDF/direct cumulative
LaTeX/full buildable TeX-source releases remain linked from every edition page.
The enclosed inputs reproduce the HTML, not all typography of the original PDFs.
For PDF reproduction, use those full source archives, with their styles and figures.

Prose is converted by Pandoc; mathematical expressions use MathJax 3.2.2
(https://docs.mathjax.org/en/v3.2/) and XyJax-v3 3.0.1
(https://github.com/sonoisa/XyJax-v3). These pinned browser dependencies load from
jsDelivr and require a network connection. No analytics or authentication.
Unsupported TeX is displayed as code rather than silently removed. XyJax diagrams
do not provide the same screen-reader accessibility as ordinary MathJax formulas.
Static full-corpus validation and sampled browser inspection do not prove every
formula rendering, mathematical claim or translation choice correct.

Source licence: GFDL 1.2 or later; see `authority/COPYING` and original editions.
HTML adapter and navigation: OpenAI Codex — GPT-6 Astra, Ultra effort.
Translations: OpenAI Codex — GPT-5.6 Sol. Translation effort levels and later
normalization/correction provenance remain recorded separately in each edition.
翻译：OpenAI Codex — GPT-5.6 Sol。网页阅读器：GPT-6 Astra，Ultra effort。
翻訳：OpenAI Codex — GPT-5.6 Sol。ウェブリーダー：GPT-6 Astra、Ultra effort。
번역: OpenAI Codex — GPT-5.6 Sol. 웹 리더: GPT-6 Astra, Ultra effort.
Traductions : OpenAI Codex — GPT-5.6 Sol. Lecteur HTML : GPT-6 Astra, Ultra effort.
There has been no expert human review implied by this interface.
