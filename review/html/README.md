# Connected CJK Stacks reader: integration index

The purpose is browser reading: follow a chapter, click a cited result, compare
the available languages and consult the reasons for a translation choice.
This index supplies exact inputs to the existing programme reader. **It is not
a claim that the complete CJK HTML reader is already online.**

| Edition | Frozen navigation input | Translation-choice review | Published reader and editable sources |
| --- | --- | --- | --- |
| zh-Hans-CN | [116 chapters and label map](https://github.com/KokunoYumeto/stacks-zh-hans-cn/blob/1da23168802c10dca723832f7ae2842fc2e37ee2/review/html/2026.09.21-zh-normalization-r1/README.md) | [Human-readable review](https://github.com/KokunoYumeto/stacks-zh-hans-cn/blob/8643f3692cb0b79681f8c7c27458c1e7c52a1374/review/translation-choices/README.md) | [Zenodo](https://zenodo.org/records/22865712) · [GitHub](https://github.com/KokunoYumeto/stacks-zh-hans-cn/releases/tag/zh-hans-cn-2026.09.21-normalization-r1) |
| ja-JP | [116 chapters and label map](https://github.com/KokunoYumeto/stacks-ja-jp/blob/2037e1ba78903b20375e7c2ebc9d4a48681051e5/review/html/2026.09.21-full116-input/README.md) | [Human-readable review](https://github.com/KokunoYumeto/stacks-ja-jp/blob/72d82226a88909698e7902614e9c2d1f428c9714/review/translation-choices/README.md) | [Zenodo](https://zenodo.org/records/22839685) · [GitHub](https://github.com/KokunoYumeto/stacks-ja-jp/releases/tag/ja-jp-2026.09.19-full116-r1) |
| ko-KR | [116 chapters and label map](https://github.com/KokunoYumeto/stacks-ko-kr/blob/3525d92a2bef46eb30c1787c0fc9d13e5ad0ff25/review/html/2026.09.21-full116-input/README.md) | [Human-readable review](https://github.com/KokunoYumeto/stacks-ko-kr/blob/d0d0958de85104bb97c08895c4bd78ee14bbee04/review/translation-choices/README.md) | [Zenodo](https://zenodo.org/records/22849667) · [GitHub](https://github.com/KokunoYumeto/stacks-ko-kr/releases/tag/ko-kr-2026.09.19-full116-r1) |

All three snapshots have the same 21,447 source-label locations in the same
chapter order. Their individual maps retain exact translation line links.
21,437 locations have official tags; the other ten remain navigable through
their chapter labels. The pinned English links preserve the exact authority;
official tag pages link to the live upstream edition. No source text or
mathematical statement was changed by constructing this index.

The [machine-readable catalogue](CJK_READERS.json) binds immutable commits,
source hashes and the three full crosswalks. A renderer can join on the pinned
authority and source URL, without assuming that different language filenames
are identical. The files are referenced, not copied into another large archive.

Translation-choice review is incomplete and explicitly bounded. Label equality
does not certify wording, grammar, terminology or mathematics. These are
unofficial AI-assisted translations without comprehensive expert human review;
expert corrections are warmly welcome. Review remains distinct from source
errata and original AI additions.

## Browser integration still to verify

The existing reader pipeline must generate and test the chapter/result routes,
language switching, actual CJK and mathematical display, and links to available
choice explanations. Connect those pages to the existing
[mathematics programme](https://kokunoyumeto.github.io/program-matematika-indonesia/en/)
and [Open Logic translations](https://kokunoyumeto.github.io/OpenLogic-translations/).
Those programme entry links do not establish reciprocal navigation. Preserve
unrendered material explicitly; never drop difficult formulas silently.
Only an actual rendered and publicly checked reader establishes HTML coverage.
The PDF, direct cumulative LaTeX and complete buildable source ZIP stay available.
