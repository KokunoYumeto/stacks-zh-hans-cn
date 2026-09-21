# Frozen Chinese input for the existing programme reader

This package is a source/label handoff, **not a rendered or deployed HTML reader**.
It binds all 116 chapters to one immutable public translation commit. INPUT.json
gives exact source hashes and public URLs. LABEL_CROSSWALK.jsonl records physical
source/target lines, exact labels after the established chapter namespace, and
official stable tags where the pinned tag table supplies them. Unmapped labels
remain explicit; no mathematical correspondence is inferred from a similar name.

Read the [frozen input manifest](INPUT.json) and download the
[complete label crosswalk](LABEL_CROSSWALK.jsonl). All 21,447 target labels are
matched in source order to exact labels in the pinned English authority.
Official tags use the authority filename namespace, including `fdl` for the
translated `fdl-zh` licence. Labels without a tag remain listed in the manifest;
they still have exact source/target locations. A matching label identifies a
location, not proof that its translation has been linguistically certified.

The [published reader and editable sources](https://zenodo.org/records/22865712)
and [human-readable translation-choice index](../../translation-choices/README.md)
remain available while HTML integration proceeds.

The existing reader owner should consume this frozen snapshot instead of live
translation folders. Preserve all text and formulas, expose rendering limitations,
validate all generated references, and keep translation-choice review separate
from mathematical correction/admission. Connect the browser reading to the
existing programme navigation and other available language readers. Do not
replace the published PDF, direct LaTeX or complete editable source ZIP.

AI-assisted translation; no comprehensive expert human review. Expert corrections
are welcome. Translation-choice evidence is linked in INPUT.json; its coverage
is bounded, not an all-words audit. Japanese and Korean require their own frozen
inputs and are not silently represented by this Chinese package.
