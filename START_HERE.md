# Start here: CIRCLE poster handoff

This is the complete editable poster project, ready to continue in a new chat.
Read this file, inspect `poster_preview.png`, and use `poster.tex` as the layout source.
`README.md` contains detailed methods, provenance and regeneration notes.
The requested poster edits are complete at this handoff. Continue from the user's next
instruction. Use the current source files and CSVs as the source of truth, and treat
this document as context rather than a reason to undo later user-approved changes.

## Current state

- Final PDF: `output/pdf/neurips_poster.pdf` (identical to root `poster.pdf`).
- Format: **140 x 90 cm landscape**, NeurIPS 2026 main conference. Do not exceed it.
- Column widths are 33, 33, 31.7 and 33.8 cm. The last column gained 1.3 cm
  from the third column so the ablation takeaway fits at the budget sentence font size.
- Full title is on one line. Four columns read **down, then across**, sections 01-10.
- 01: Cold-start EFCIL definition, photo task examples, requirements and method families.
- 02: One adapted BiRC2D feature extractor (phi_s), with its spatial-structure and
  no-backbone-training rationale in the short introductory paragraph.
  Its diagram output is explicitly labeled Embedding phi_s(x), a single reservoir
  embedding rather than a concatenated group vector.
- 03: CIRCLE overview, the full model. Its caption explicitly describes two-level
  feature and prediction ensembling: group independent random instances phi_s (02),
  concatenate their outputs, send each group to an independent head h_i (04), then
  average head scores. Section 04 explains the h_i boxes and gives the SLDA rationale
  alongside the closed-form readout explanation.
  Its six feature extractors use phi_1 through phi_6 in the same glyph form as LaTeX
  phi_s (Unicode U+03D5 in the draw.io HTML labels). Do not substitute psi or U+03C6.
  Below the ensemble, “Formally,” introduces the prediction equation and explicitly
  defines h_i as a prediction head and z_i = Phi_{G_i}(x) =
  concat_{s in G_i} phi_s(x), the group-concatenated features.
  Keep this as one continuous, left-aligned 24/30 pt sentence with natural line
  wrapping. Do not insert manual line breaks before “where” or display the equation.
- 05-07: Horizon accuracy curves, training-time bars, and width study including CIRCLE.
  Width takeaway: “Baselines gain little beyond their original widths. More reservoir features help CIRCLE.” The CIFAR-100 protocol note sits above the plot. The fixed-budget plot identifies CIFAR-100 in the explanatory sentence below its heading. The width takeaway refers to gains beyond the
  original baseline widths, not gains from the smallest tested widths.
- 08: A larger, single-line takeaway at the bottom of the panel states that the ablations
  support the choices of BiRC2D features, SLDA heads and two-level ensembling.
  It uses 23/29 pt type, matching the budget sentence, below the reservoir plot
  with no forced line break. Extractor and head ablations
  are native LaTeX tables.
  Each retains all seven variants across three datasets, means and uncertainties,
  matching dataset columns and bold CIRCLE rows. Both use “ImgNet-Subset” to keep
  all dataset headers on one line. The 16-reservoir allocation is a plot.
  Training times were also restored to a plot. Do not accidentally revert these choices.
  The head ablation heading is **Classification head**. Its control sentence is
  “All heads use CIRCLE's modified BiRC2D [5] feature extractor.”
- 09: Three concise conclusions cover the method contribution, measured results and
  short-horizon limitation. The first point emphasizes the data-free approach to cold-start EFCIL and its
  avoidance of first-task feature bias and representation drift. Both verified author emails appear in the header.
- The original numbered citation system is restored: six sources [1]-[6] and
  dedicated panel 10, References, below Conclusions. Full publication titles link
  to their sources. Use references.tex and data/references.json for the entries.
  Section 09 contains only the three accepted conclusions. The component rationale
  remains in 02 and 04, with no separate rationale subsection.
- Compact experiment notes: training times show T=20, NVIDIA L40S and 3 seeds.
  The width note shows only CIFAR-100 and T=20, as requested.
  Width mappings, head counts and seed details remain in the source metadata. The section 08 metric line states T=20 and 5 seeds once for all
  ablations, including the CIFAR-100 fixed-budget plot.
- Latest PDF passed `scripts/validate_poster.py` and visual inspection.
  The validation report is included as `reports/validation.json`. The final audit
  and its documented paper/code averaging mismatch are in `reports/final_audit.json`.

## Exact wording recently approved

- Train throughout: “They suffer from feature drift and can accumulate approximation errors.”
- Freeze after first task: “Their feature extractor is biased toward the first classes,
  limiting transfer to later tasks.”
- Overview introduction: “Two-level ensembling.” It explains random feature extractor
  instances, grouped concatenation, independent prediction heads and score averaging,
  explicitly naming feature ensembling and prediction ensembling.
- First conclusion: “CIRCLE demonstrates a data-free approach to cold-start EFCIL that avoids first-task feature bias and representation drift.”
- Second conclusion: “CIRCLE achieves the best long-horizon accuracy and lowest measured training time on all three benchmarks.”
- Third conclusion: “Trained-backbone methods lead at short horizons.”
- Use numbered citations consistently, with the original References panel.
  BiRC2D is [5] and streaming LDA is [6].

## Author preferences to preserve

- Do not use semicolons in the poster prose.
- Keep the three conclusions in one flowing text node with paragraph spacing, so
  longer bullets wrap without overlapping the next bullet.
- Keep content concise. Every sentence should earn its space. Avoid redundant captions,
  protocol footers, speedup tags, navigation labels/arrows and decorative callouts.
- Uniform Times-family text and matching math everywhere: newtxtext/newtxmath,
  TeX Gyre Termes X. Dark text with restrained teal/neutral graphics.
- Preserve the existing original draw.io diagrams and their details. Recolor/edit their
  cells rather than approximating/redrawing the architecture. Retained geometry,
  connector routes, font sizes and alignment are checked against the originals.
- The extractor inset in the ensemble is intentionally removed. The 12 score labels
  have a deliberate left-inset adjustment from -2 to 2 so they clear bar borders.
  The three seed-group labels use spacingLeft=6 to clear their dashed group borders.
- Keep the classifier explanation compact. Do not restore full LDA derivations.
- Do not claim inference-cost results: the poster does not measure or show them.
  The third conclusion is “Trained-backbone methods lead at short horizons.”
- Keep photo task examples and test over all seen classes without task identity.
- No QR/code-promotion block, 500-task panel or separate joint-LDA property box.
- Preserve generous line spacing. Text-width TikZ nodes must end with `\par` INSIDE
  their font scope and use `align=left`. Otherwise wrapped lines become cramped.
- Use the included CSVs and paper PDF for values, never invent results.

## Scientific detail that matters

The paper says probability averaging, but the checked public implementation averages
**raw SLDA class scores**, then takes argmax. It does not average head parameters.
The poster follows the implementation at commit
`c0518b85a22ec0cdab14f6cda94ebe4399b8547b`. See README for source links.
The updated paper is `assets/original/arxiv_2606.27095v2.pdf`.
The CIRCLE width curve comes from Figure 2 at k=8, with d=1100m (five seeds).
The baseline width sweeps are Table 9 (three seeds, other hyperparameters fixed).
Do not describe these as a dimension-matched or equal-budget comparison.
The task-example photos are Pexels stock images under the Pexels License, used only
as illustrations. Source URLs, licence link and file hashes are in
`data/illustration_sources.json`. These are not benchmark samples or public-domain claims.

## Editing and building

- `poster.tex`: layout and prose. Coordinates are centimetres from bottom-left.
- `scripts/make_figures.py`: result plots, native training bars and ablation tables.
- `assets/generated/`: all ready-to-use assets, included so diagram tools/Python are
  unnecessary for layout-only edits. Edit the generator as well when changing its output.
- `assets/drawio/poster/`: editable restyled diagrams. Originals are one directory up.
- `data/`: CSV values, source metadata, hashes and diagram-equivalence report.
- `requirements.txt`: Python plotting dependency. Optional curve re-extraction needs PyMuPDF.

Compile layout-only changes with TeX Live/MacTeX (newtx, TikZ, array, booktabs):

```bash
mkdir -p build output/pdf
latexmk -pdf -interaction=nonstopmode -halt-on-error -outdir=build poster.tex
cp build/poster.pdf poster.pdf
cp build/poster.pdf output/pdf/neurips_poster.pdf
pdftoppm -singlefile -scale-to 3000 -png poster.pdf poster_preview
python3 scripts/validate_poster.py
```

For data/plot changes: create a Python venv, install `requirements.txt`, then run
`make figures` and the compilation commands above. Poppler provides pdftoppm,
pdftotext and pdffonts. Overleaf can compile `poster.tex` with pdfLaTeX directly.
Diagram re-export additionally needs draw.io Desktop, Chrome and the matching fonts.
See README for `DRAWIO`/`CHROME` overrides. Existing model PDFs already embed fonts.
`make diagrams` first regenerates the edited draw.io copies from the originals using
`scripts/restyle_diagrams.py`. Put persistent diagram edits in that script too, or
regeneration will overwrite manual edits to `assets/drawio/poster/`.
For an export-only change to the existing ensemble source, run:

```bash
python3 scripts/export_diagrams.py ensembling
```

The export script accepts `extractor`, `ensembling`, or both (both are the default).
It defaults to macOS Chrome. Set `CHROME` to the local executable on other systems.
The validator includes assertions for approved wording. Update those when the user
changes wording. Retain the scientific-data, font, page-bound and diagram-geometry checks.

Render and inspect the full poster and enlarged changed panels after every revision.
If the runtime cannot build or render, state that limitation and return edited sources.
Do not claim a verified PDF. Return both the updated PDF and updated project ZIP when possible.

## Suggested first message in the new chat

> Unzip this project, read START_HERE.md, and inspect poster_preview.png and poster.tex.
> Continue from the current design, preserving the listed preferences and scientific
> details. My next requested changes are: [describe changes]. After editing, rebuild
> and visually check the PDF, then return the PDF and an updated editable project ZIP.

The ZIP includes source files, generated assets, original diagrams/papers, data and the
current PDF/preview. Local virtual environments, caches, temporary files and old revision
snapshots are omitted. `SOURCE_MANIFEST.sha256` records all packaged file hashes.
