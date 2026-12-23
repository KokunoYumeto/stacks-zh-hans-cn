# Stacks Project 简体中文译本，2026 年 12 月 23 日版

依据英文原书 2026 年 12 月 17 日的修订 [`c304430680`](https://github.com/stacks/stacks-project/tree/c304430680067bbf297f5de395d173e0d2e42e3a)。译文由人工智能完成；以英文原书为准。

| 文件 | 内容 |
|---|---|
| `src/` | 全书的 LaTeX 源文件：`reader.tex` 是主文件，116 章各有一个文件，`index.tex` 是中英对照索引，`appendix_1_glossary.tex` 和 `appendix_2_notation.tex` 是两个附录，`fdl-body.tex` 是许可证英文原文 |
| `CHANGES_2026-12.tsv` | 2026 年 12 月 8 日至 17 日原书改动的清单 |
| `TERMS.tsv` | 术语表的表格文件 |
| `REFERENCES_CORRECTED.tsv` | 英文原书中章名与编号不符、译本已改正的十三处引用 |
| `CONTRIBUTORS`、`COPYING` | 原书的贡献者名单和许可证 |
| `SOURCES.sha256` | 源文件的校验和 |

## 编译

需要 TeX Live 或 MiKTeX（XeLaTeX、BibTeX、xeCJK、xy-pic、hyperref）和字体 Latin Modern、Noto Serif CJK SC、Noto Sans CJK SC。在 `src`
文件夹中依次运行：

```text
xelatex reader
bibtex reader
xelatex reader
xelatex reader
xelatex reader
```

每遍约需五到十分钟。如果想由本译本译成别的语言，或作改写，请从 `src` 中的各章开始：公式、标签和引用都与原书相同，只需处理其间的文字。

## 制作

- 原书：Aise Johan de Jong 与 `CONTRIBUTORS` 所列各位。
- 最初的译文：OpenAI Codex，GPT-5.6 Sol，推理强度 ultra（2026 年 8 月至 9 月）。
- 本版：Claude Opus 5.6（Anthropic），改动段落的翻译与复读、术语表和记号附录用推理强度 high，其余工作用推理强度 max。

许可证：GNU 自由文档许可证 1.2 版或任何更新版本，与原书相同。
