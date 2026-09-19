# Evidence cards: fresh bounded reassessment, 2026-09-19

[Index and evidence labels](README.md)

The public chapter was read at commit `782bf32b4a74bea784e831d585f7a235ce33638d`, SHA-256 `6A2CB37A984833F56B1BC7C4A198DBDE9F3447424111860F9F2E71A8A6D3D840`. These cards do not claim a newly rebuilt PDF or a corpus-wide review.

## ZH-BRAUER-001: skew field / division ring

**Evidence:** direct specialist-passage attestation for the recommended `除环`.

[戚天成, *PI 代数*, p. 23, immediately before and in Lemma 2.70](https://tcqi.github.io/files/notes/PIalg.pdf#page=23) uses the short phrase “设 Δ 是除环” while discussing maximal subfields. The retained PDF was freshly read at SHA-256 `1196B39B4DDD2EDEC5B174768BB50BA3FF144EE567346594719AE2AFE1E7354A`; the passage concerns a possibly noncommutative division ring, the same object defined in Stacks.

**Occurrence:** [English definition](https://github.com/stacks/stacks-project/blob/a04446e57ec1fbc252a871afcec7752fb2807b14/brauer.tex#L45-L50); [released Chinese definition](https://github.com/KokunoYumeto/stacks-zh-hans-cn/blob/782bf32b4a74bea784e831d585f7a235ce33638d/src/brauer.tex#L42-L46).

**Decision:** prefer `除环` for this sense. This recommendation is source-attested and context-matched; it is not a claim that the synonym `斜域` is mathematically wrong or unattested everywhere. `可除代数` refers to a division algebra with additional base-field structure and is not the best replacement for this bare ring definition.

**Release status:** the linked public chapter still uses `斜域`; the later local audit recorded `除环`. This index does not pretend that the local recommendation has already been propagated into the released PDF/LaTeX. The discrepancy is a concrete normalization follow-up, not a human-review gate.

**Confidence:** strong evidence for the acceptability of `除环` in this sense; a preference over all Chinese synonyms is an editorial judgment. Original audit occurrence: `P02-LSA-ZH-CH11-B007`.

