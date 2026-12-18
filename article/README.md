# Article CYB-3

Première version complète du 17 décembre 2026, mise en page révisée le 18 décembre, rédigée en français pour ID HAMIDE ABOUBAKER, Groupe 1. Le PDF comporte huit pages de corps en deux colonnes et une page de références. Les sections principales s’enchaînent désormais sans sauts de page forcés ; les travaux connexes commencent sur la première page. Les tableaux utilisent des règles horizontales et les colonnes des références sont équilibrées. Les comparaisons appariées ont été vérifiées à partir des 27 résultats. Cette version doit être relue par l’auteur avant soumission.

## Contenu

- `SDIA2026_CYB3_Groupe1_article.docx` : article Word modifiable, avec sept tableaux natifs.
- `SDIA2026_CYB3_Groupe1_article.pdf` : PDF issu du rendu du même Word.
- `SDIA2026_CYB3_Groupe1_article.md` : version lisible du texte et des tableaux.
- `content.json` : source du texte de l’article.
- `references.bib` : 20 références de recherche et trois sources logicielles/pédagogiques, reliées aux numéros de citation.
- `tables/` : sept tableaux, en Markdown et JSON.
- `figures/` : quatre figures originales, en PDF/SVG vectoriel et PNG à 220 dpi.
- `validation.json` : contrôles de données et de structure de la version livrée.

La collecte est `results/experiments/main-20261130/`. Les données historiques ne sont pas modifiées par les générateurs. B signifie retour brut expurgé, S+ retour structuré avec signal, S− retour structuré sans signal. Les durées incluent les actions postérieures à la première réussite. Les jetons partiels des générations abandonnées ne sont pas entièrement comptabilisés.

## Régénération

Exécuter depuis la racine du dépôt, dans un environnement Python disposant de `article/requirements.txt` et de Poppler (`pdftoppm`) :

```sh
python3 scripts/analyze_experiment.py
python3 scripts/build_article_assets.py
python3 scripts/build_article.py
```

Les deux premières commandes ne chargent aucun modèle et ne lancent aucun conteneur. Le troisième script produit le Word, le Markdown et la bibliographie. Le PDF doit ensuite être exporté depuis le Word par LibreOffice ou Word et vérifié visuellement. L’export exact livré a utilisé le moteur LibreOffice du runtime Codex, via `render_docx.py --emit_pdf` ; le chemin du renderer dépend de l’installation Codex et ne constitue pas une dépendance du projet expérimental.

Versions de production du document : Python 3.12.14, python-docx 1.2.0 et ReportLab 4.4.9. Les pages ont été inspectées après rendu. Une autre police disponible ou un autre moteur de rendu peut changer la pagination ; conserver la contrainte de huit à douze pages hors références.

## Vérification par rapport aux directives

- Titre, auteur, résumé de 198 mots et mots-clés.
- Introduction, question explicite et contributions.
- Travaux connexes organisés par thèmes avec 20 références de recherche ; 16 premières versions sont dans les trois dernières années au moment de la revue. La revue est identifiée comme rétrospective.
- Matériels, provenance des trois exercices, modèle, limites de visibilité, paramètres, matériel et protocole apparié à trois graines.
- Résultats par défi/graine, moyenne et écart-type, ablation et réussite répétée.
- Analyse des erreurs, incident de timeout, abandons de génération, durée totale distincte de la résolution, limites et menaces à la validité.
- Conclusion, déclaration d’assistance IA et références homogènes avec source BibTeX.

La présentation PowerPoint reste à préparer après la phase de compréhension. Le fichier `environment.json`, `.python-version` et les instructions de relance sont désormais disponibles à la racine du dépôt. La documentation décrit les limites de reconstruction des images et du moteur de modèle ; le rendu du document n’est pas une nouvelle reproduction de l’expérience.
