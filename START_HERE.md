# Start here: CIRCLE poster handoff

This is the complete editable poster project, ready to continue in a new chat.
Read this file, inspect `poster_preview.png`, and use `poster.tex` as the layout source.
`README.md` contains detailed methods, provenance and regeneration notes.

## Current state

- Final PDF: `output/pdf/neurips_poster.pdf` (identical to root `poster.pdf`).
- Format: **140 x 90 cm landscape**, NeurIPS 2026 main conference. Do not exceed it.
- Full title is on one line. Four columns read **down, then across**, sections 01-10.
- 01: Cold-start EFCIL definition, photo task examples, requirements and method families.
- 02: Feature extractor (phi_s), attributed as “Based on BiRC2D [5]”. Use numeric
  citation style consistently; do not combine author-year and bracketed citations.
- 03-04: Original ensembling diagram, then a compact streaming LDA classification head.
  Its six feature extractors use phi_1 through phi_6 in the same glyph form as LaTeX
  phi_s (Unicode U+03D5 in the draw.io HTML labels). Do not substitute psi or U+03C6.
  Below the ensemble, “Formally,” introduces the prediction equation and explicitly
  defines h_i and z_i = concat_{s in G_i} phi_s(x), the group-concatenated features.
  Keep this as one continuous, left-aligned 24/30 pt sentence with natural line
  wrapping. Do not insert manual line breaks before “where” or display the equation.
- 05-07: Horizon accuracy curves, training-time bars, and width study including CIRCLE.
  Width takeaway: “Existing methods gain little from increasing representation width,
  while CIRCLE benefits.” The protocol note sits above the plot.
- 08: **Latest requested change:** extractor and head ablations are native LaTeX tables.
  Each retains all seven variants across three datasets, means and uncertainties,
  matching dataset columns and bold CIRCLE rows. Both use “ImgNet-Subset” to keep
  all dataset headers on one line. The 16-reservoir allocation is a plot.
  Training times were also restored to a plot; do not accidentally revert these choices.
- 09: Three concise conclusions. Both verified author emails appear in the header.
- Six numbered citations link to dedicated panel 10 below Conclusions: EFC++, AdaGauss,
  ACIL, FeCAM, BiRC2D and streaming LDA. EFC++ cites the published IJCV 2026 version.
  The last column is 08 Ablations, 09 Conclusions, 10 References. Preserve the citations; `references.tex` and `data/references.json` hold their details.
- Latest PDF passed `scripts/validate_poster.py` and visual inspection.
  The report is included as `reports/validation.json`.

## Author preferences to preserve

- Keep content concise. Every sentence should earn its space; avoid redundant captions,
  protocol footers, speedup tags, navigation labels/arrows and decorative callouts.
- Uniform Times-family text and matching math everywhere: newtxtext/newtxmath,
  TeX Gyre Termes X. Dark text with restrained teal/neutral graphics.
- Preserve the existing original draw.io diagrams and their details. Recolor/edit their
  cells rather than approximating/redrawing the architecture. Retained geometry,
  connector routes, font sizes and alignment are checked against the originals.
- The extractor inset in the ensemble is intentionally removed. The 12 score labels
  have a deliberate left-inset adjustment from -2 to 2 so they clear bar borders.
- Keep the classifier explanation compact; do not restore full LDA derivations.
- Do not claim inference-cost results: the poster does not measure or show them.
  The third conclusion is “Trained-backbone methods lead at short horizons.”
- Keep photo task examples and test over all seen classes without task identity.
- No QR/code-promotion block, 500-task panel or separate joint-LDA property box.
- Preserve generous line spacing. Text-width TikZ nodes must end with `\par` INSIDE
  their font scope and use `align=left`; otherwise wrapped lines become cramped.
- Use the included CSVs and paper PDF for values, never invent results.

## Scientific detail that matters

The paper says probability averaging, but the checked public implementation averages
**raw SLDA class scores**, then takes argmax; it does not average head parameters.
The poster follows the implementation at commit
`c0518b85a22ec0cdab14f6cda94ebe4399b8547b`; see README for source links.
The updated paper is `assets/original/arxiv_2606.27095v2.pdf`.
The CIRCLE width curve comes from Figure 2 at k=8, with d=1100m (five seeds).
The baseline width sweeps are Table 9 (three seeds, other hyperparameters fixed).
Do not describe these as a dimension-matched or equal-budget comparison.

## Editing and building

- `poster.tex`: layout and prose. Coordinates are centimetres from bottom-left.
- `scripts/make_figures.py`: result plots, native training bars and ablation tables.
- `assets/generated/`: all ready-to-use assets, included so diagram tools/Python are
  unnecessary for layout-only edits. Edit the generator as well when changing its output.
- `assets/drawio/poster/`: editable restyled diagrams; originals are one directory up.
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
Diagram re-export additionally needs draw.io Desktop, Chrome and the matching fonts;
see README for `DRAWIO`/`CHROME` overrides. Existing model PDFs already embed fonts.

Render and inspect the full poster and enlarged changed panels after every revision.
If the runtime cannot build or render, state that limitation and return edited sources;
do not claim a verified PDF. Return both the updated PDF and updated project ZIP when possible.

## Suggested first message in the new chat

> Unzip this project, read START_HERE.md, and inspect poster_preview.png and poster.tex.
> Continue from the current design, preserving the listed preferences and scientific
> details. My next requested changes are: [describe changes]. After editing, rebuild
> and visually check the PDF, then return the PDF and an updated editable project ZIP.

The ZIP includes source files, generated assets, original diagrams/papers, data and the
current PDF/preview. Local virtual environments, caches, temporary files and old revision
snapshots are omitted. `SOURCE_MANIFEST.sha256` records all packaged file hashes.
