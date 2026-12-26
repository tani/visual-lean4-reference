# Visual Lean 4 Reference

[Browse the reference](https://tani.github.io/visual-lean4-reference/)

Lean 4のタクティックを、図形による証明状態の変化、実際のInfoView、実行可能な証明例を通じて理解する日本語リファレンスです。

- Lean 4.19.0 / Std のタクティック登録構文188件、リファレンス項目186件（独自の swap を含む）。
- 172件の成功例（4件は追加の信頼基盤を利用）、3件の意図的な未証明例、9件の実エラー例、2件の未実行内部構文。
- 175の図解・350のLean InfoView。最初の20図は手作業で、残りは実際の式構造から生成します。
- HTMLの図はTypstから直接SVG出力。PDF、Typst、検証用リソース、オフラインHTMLはウェブサイトからダウンロードできます。

## Build and verify

Install Lean using the pinned toolchain in lean-toolchain, Python 3.12, and the DejaVu Sans/Mono and Noto Sans CJK JP fonts. On Ubuntu, install fonts-dejavu-core, fonts-dejavu-extra and fonts-noto-cjk.

    python -m pip install -r requirements.txt
    python scripts/build.py

Open dist/index.html (or serve dist with a static HTTP server). The build reruns the Lean examples and diagnostics, extracts exact tactic source spans and proof states from InfoTree, renders the native Typst diagrams and PDF, and validates the generated HTML against the extracted data. The downloadable source and HTML archives are generated within dist/downloads. The build also renders the 1200 × 630 social preview from the Typst template and verified intro diagram, adds Open Graph and Twitter Card tags to the static HTML, and checks their URLs and image dimensions. Fragment links share the same site-wide preview.

## Repository structure

- reference/: Lean examples and extraction, inventory, diagram mapping, Typst template and verification scripts.
- web/: CSS and browser-side code for the HTML reference.
- scripts/: full build, native SVG export, static HTML export and HTML integrity checks.
- .github/workflows/pages.yml: verify/build on pushes and pull requests, publish static Pages on main.

Generated PDFs, SVGs, standalone Typst, HTML, the OGP image and archives are not checked in. GitHub Actions builds and uploads them. Set Settings → Pages → Build and deployment → Source to GitHub Actions for the initial Pages deployment.

## Verification scope

The verification concerns the exact examples and diagrams in this reference, not general correctness of all tactic implementations. Mathlib-specific tactics, the internal conv language category, and later Lean versions are outside its scope. The auto-generated figures are bounded projections of elaborated expressions; correspondence lines do not prove causal dependencies. The displayed proof states are extracted snapshots, not a live Lean editor.
