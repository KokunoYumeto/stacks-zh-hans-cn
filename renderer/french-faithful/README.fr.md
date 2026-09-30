# Sources du lecteur français restauré

Cette archive contient le lecteur web français du Stacks Project, les 116 unités
LaTeX dont il provient, le texte LaTeX intégral, les dépendances de compilation
du PDF et les outils de conversion web. Le texte français est celui de la
traduction restaurée publiée le 30 septembre 2026, et non celui de l’ancienne
édition éditorialement modifiée.

## Lire et retrouver le texte source

Ouvrez `site/fr/index.html` pour parcourir les chapitres. Les styles et la
navigation sont dans `site/assets`. Le rendu mathématique utilise MathJax
3.2.2 et XyJax-v3 3.0.1 depuis les adresses publiques déjà fixées dans le
lecteur : une connexion réseau reste nécessaire pour charger ces dépendances.
Les constructions TeX non prises en charge restent visibles sous forme de code.
Les liens vers les téléchargements publics nécessitent également le réseau ;
les sources correspondantes sont déjà présentes dans cette archive.

Le texte modifiable intégral est `tex/stacks_fr_faithful_116.tex`. Les unités
éditables individuelles sont dans `tex/chapters`. Pour recompiler le PDF,
suivez `tex/COMPILATION.md` ; le PDF publié reste disponible dans la
[version française restaurée](https://github.com/KokunoYumeto/stacks-fr/releases/tag/fr-2026.09.30-faithful116-r1).

Les sources françaises sont liées au commit publié
`0fca0328aaf6a995831bb95be7ee243563bc6658`. La source anglaise officielle de
référence est le commit `a04446e57ec1fbc252a871afcec7752fb2807b14` du Stacks
Project. Les propositions de corrections de la source et les ajouts indépendants
ne sont pas intégrés comme s’ils appartenaient au texte officiel.

## Régénérer le lecteur web

Utilisez Python 3.11 ou ultérieur et Pandoc 3.9.0.2 pour reproduire la conversion
enregistrée. Depuis la racine de cette archive :

```text
python renderer/build_faithful_french_reader.py --renderer renderer/base/build_multilingual.py --sources tex/chapters --selection tex/manifests/FRENCH_RESTORATION_ASSEMBLY_MANIFEST.json --templates templates/fr --out regenerated
```

Cette commande ne modifie aucun fichier LaTeX et ne lance pas de moteur TeX.
Les gabarits conservent la configuration et les correspondances de navigation
du lecteur existant, sans inclure le corps de l’ancienne édition française.
Les fichiers présents dans `site/fr` sont les résultats complets de la conversion.
`BUILD_VALIDATION.json` relie chaque unité source à son résultat HTML.
`CONTENU_ET_EMPREINTES.json` décrit les fichiers et leurs empreintes SHA-256.

Les contrôles portent sur l’identité des sources, les formules dans la structure
de conversion, leur présence et leur multiplicité en HTML, les identifiants et
la navigation. Pandoc place les notes après le texte du chapitre ; les formules
de ces notes sont conservées. Ces contrôles ne constituent pas une nouvelle
relecture linguistique, une vérification de toutes les démonstrations ou une
certification humaine de la traduction.

## Provenance et licence

Traduction initiale : OpenAI Codex — GPT-5.6 Sol, effort Ultra, selon le
producteur. Restauration et régénération du lecteur : OpenAI Codex — GPT-6.1
Sol, effort Ultra. Premier adaptateur web : OpenAI Codex — GPT-6 Astra,
effort Ultra. Aucune relecture humaine experte n’est revendiquée.

Cette traduction est indépendante et n’est pas approuvée par les auteurs du
Stacks Project. La licence GNU FDL et les attributions héritées sont conservées
dans `tex/COPYING` et `tex/CONTRIBUTORS`.

Les [dossiers de restauration](https://github.com/KokunoYumeto/stacks-fr/blob/main/editions/2026-09-30-faithful116/restoration/INDEX.fr.md)
expliquent les changements de fidélité au texte source. Les spécialistes sont
invités à les examiner et à proposer des améliorations. L’ancien lecteur
éditorial demeure accessible séparément ; il n’est pas le texte de cette archive.
