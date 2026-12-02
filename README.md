# CIRCLE — NeurIPS 2026 poster

Editable poster for **Data-Free Reservoir Features for Efficient Long-Horizon Cold-Start Continual Learning**.

**Continuing in a new chat? Read [START_HERE.md](START_HERE.md) first** for the current state, author preferences and build instructions.

## Print and build

One **140 × 90 cm landscape** page, within the [NeurIPS 2026 main-conference limit](https://neurips.cc/Conferences/2026/PosterInstructions). Print at **100% / actual size**. The final PDF is `poster.pdf`, also copied to `output/pdf/neurips_poster.pdf`. `poster_preview.png` is the screen preview.

Generated diagram PDFs and plot assets are included. Normal builds require TeX Live / MacTeX with `newtxtext`, `newtxmath`, TikZ and `latexmk`:

```bash
make
make preview  # optional. Requires Poppler
```

For Overleaf, upload the project excluding `.venv/`, `tmp/`, and `build/`. Select `poster.tex` and pdfLaTeX. Python and draw.io are not needed for a normal poster build.

## Figures and layout

The full title occupies one line in a shorter header. Four columns (33, 33, 31.7 and 33.8 cm) now follow one reading order: **down each column, then left to right**. The spatial sequence and consecutive section numbers carry the reading order. Navigation labels and inter-panel arrows are removed. Sections are numbered consecutively: first column (01 setting, 02 extractor), second (03 full-model overview, 04 prediction head), third (05 accuracy, 06 training time, 07 width study), and fourth (08 unified ablations, 09 conclusions, 10 references). The original numbered citations and References panel are restored. Conclusions contains only the three accepted takeaways. The reasons for choosing BiRC2D and SLDA are explained briefly in their method panels, rather than in a separate section. The classifier retains the compact update/prediction story. The joint-LDA summary and 500-task aside remain removed.

The model figures are edited copies of the original **draw.io** models, not schematic replacements. They retain the image patches, flattened 3D tensors, reservoir layers, pooling, projections, seed/group definitions, feature cubes, classification heads, grouping outlines, averaging connectors and illustrative class-score bars.

`scripts/restyle_diagrams.py` changes colors and font family while preserving every retained cell's geometry, connector terminals/control points, original font sizes, alignment, line widths and dash patterns. At the author's explicit request, all twelve score cells now use `spacingLeft=2` instead of `-2`. The three seed-group labels also use `spacingLeft=6` to leave a clear gap beside the dashed group borders. These changes affect only text insets, preserving every bar and connector. `data/diagram_equivalence.json` records that comparison. Eight thesis-specific section-reference annotations are omitted from the extractor. No model element is omitted. Percent signs on the ensemble's example bars are removed to match the public implementation's class-score averaging. The example score vectors average exactly to `(10, 73, 17)`.

Panel 02 is titled “Feature extractor (`phi_s`)” and identifies one adapted BiRC2D instance from the overview. Its output label is now “Embedding phi_s(x)”, explicitly identifying one reservoir's output. Section 03 is titled “CIRCLE overview” and shows the complete model. Its introduction explicitly describes two-level ensembling: independent random extractor instances from section 02 are grouped and their outputs concatenated (feature ensembling); each group feeds an independent prediction head from section 04, and the head scores are averaged (prediction ensembling). Section 04 is titled “Prediction head h_i” and explicitly explains the h_i boxes in section 03.

The original ensemble diagram remains intact, including its six extractors, concatenation cubes, heads, score bars and averaging connectors. Its redundant extractor miniature remains omitted. All 95 retained cells keep their geometry, font sizes and alignment, with the previously requested text-padding adjustments. The six extractor labels use the straight-stem phi glyph `ϕ_1` through `ϕ_6` (U+03D5), matching LaTeX `\phi`. The feature diagram's output-label cell has new text but retains its original geometry and font size. Below the overview, one continuous 24/30 pt sentence defines each prediction head and explicitly equates `z_i = Phi_{G_i}(x) = concat_{s in G_i} phi_s(x)`. The overview diagram is printed at 35.5 cm high and the extractor at 37.4 cm high to leave room for the explanatory text. Their aspect ratios and internal cell geometry are unchanged.

All text uses the same Times family: `newtxtext` / TeX Gyre Termes X, with matching `newtxmath`. Diagram exports embed the same TeX Gyre Termes X font files. This avoids platform font substitution. All body text and labels use one dark color. Teal fills and lines identify CIRCLE. The other fills and lines use a restrained palette. The QR code and promotional block are removed.

## Important method verification: paper versus public code

The [published paper, section 3.2](https://arxiv.org/html/2606.27095v2#S3.SS2), describes averaging softmax probabilities. The current public implementation instead averages **raw SLDA class scores**, then takes argmax:

- [`ReservoirLearner.predict`, lines 160–170](https://github.com/augustinasjucas/circle/blob/c0518b85a22ec0cdab14f6cda94ebe4399b8547b/continual/learners/reservoir_learner.py#L160-L170) sums `head.predict_scores(features)` and divides by the ensemble size.
- [`LinearDiscriminantAnalysisHead._predict_scores`, lines 208–232](https://github.com/augustinasjucas/circle/blob/c0518b85a22ec0cdab14f6cda94ebe4399b8547b/continual/learners/classification_heads/prototype.py#L208-L232) returns `features @ coefficients + bias`, without softmax. `SLDASharedCovarianceHead` inherits this method.

Verified repository commit: `c0518b85a22ec0cdab14f6cda94ebe4399b8547b`. The poster follows that implementation and says **average class scores**. This is output ensembling. The head parameters are not averaged. The paper/code discrepancy remains for the authors to reconcile. The paper and implementation were not edited.

The head section defines `h_i` and keeps only the poster-level story: three zero-initialized running statistics (class counts, class sums and shared second moments), compact per-sample updates, and the linear prediction `h_i(z_i) = W_i^T z_i + b_i`. One sentence explains that class means and shared covariance determine weights and bias in closed form. Detailed priors, covariance normalization, regularization and weight/bias derivations are omitted. The panel follows the ensemble diagram in the second column. Only the compact update and prediction story remains.

The definition explicitly prohibits storing or replaying past examples. The “Requirements for Cold-start EFCIL:” list states no replay, no pretraining and no large first task. These three requirements sit on one compact row above the method families. The family headings name EFC++/AdaGauss and ACIL/FeCAM to connect the setting to the reported comparisons. Full sentences explain how continually trained backbones suffer from feature drift and accumulated approximation errors, while freezing after task 1 leaves a feature extractor biased toward the first classes.

The problem-setting example shows two training tasks: **Cats / Dogs**, then **Birds / Cars**, with actual photo thumbnails and class captions. Both tasks feed the test-time box, which explicitly permits any seen class without task identity. These are illustrative stock photos, not experimental samples. Photo sources, hashes and the Pexels license are recorded in `data/illustration_sources.json`. The downloaded assets are in `assets/examples/`.

## Experimental evidence

The accuracy plots retain Table 1's reported means and standard-deviation bands for 10, 20, 50 and 100 tasks. The dashed curve is an envelope of the other eight baselines. EFC++ and AdaGauss have their own curves. All ten baselines enter the comparison. The three gains at 100 tasks compare CIRCLE with the strongest of all ten. CIRCLE's slight rise is an averaging effect, as explained in the paper's Appendix C.2.

The training-time comparison uses the restored horizontal bars on a common linear 0-400 minute scale: CIRCLE, the fastest reported baseline, and the faster of EFC++/AdaGauss for each dataset. It shows the measured means/SDs in minutes, with CIRCLE in teal. There are no speedup tags, family tags or protocol footers. A small note alongside the training heading states T=20, NVIDIA L40S and three seeds. All 18 candidate times are in `data/training_times_all.csv`. Displayed selections are in `data/training_times.csv`.

The new feature-dimensionality panel plots **all 13 rows of Table 9 in the updated paper, Appendix C.6**: EFC++ at widths 64–1536 and AdaGauss at 16–512. It reports mean incremental accuracy with sample-standard-deviation error bars, highlights each method's original width with a dark ring, and uses a logarithmic width axis. This is a separate CIFAR-100, 20-task, three-seed study with the other hyperparameters held fixed. EFC++ gains at most 0.7 pp over its original width and AdaGauss 1.2 pp before deteriorating at larger widths. The poster does not present this as a dimensionality-matched comparison with CIRCLE. Data and source details are in `data/feature_widths.csv` and `data/feature_widths_source.json`. The downloaded v2 PDF is retained in `assets/original/arxiv_2606.27095v2.pdf`.

CIRCLE now appears on the same width plot in teal. Its 15-point **fixed-eight-head** curve comes from Figure 2's feature-ensembling panel. Convert reservoir count to per-head input width with `d = 1100m`, using the published CIFAR-100 default reservoir dimension and the ablation's fixed-other-components protocol. The CIRCLE curve spans 1,100–16,500 features and uses five seeds. The baseline width studies use three. The source metadata retains the differing seed counts and width protocols. The note above the width plot is deliberately limited to “CIFAR-100, T=20.” The conclusion below it reads: “Baselines gain little beyond their original widths. More reservoir features help CIRCLE.” The scope explicitly refers to gains beyond the original baseline widths (0.7/1.2 pp). The width and fixed-budget plots explicitly identify CIFAR-100. CIRCLE is shown as a mean line. Baseline error bars remain sample SD. These are different ways to vary representation width, rather than an equal-budget experiment.

`scripts/extract_circle_widths.py` recovers the original mean-line coordinates from the vector PDF and calibrates them against its y-axis grid lines. It does not infer seed-level results or trace pixels. The included CSV is sufficient for normal builds. Regenerating it requires `PyMuPDF`. The source PDF, its hash, coordinate calibration and width conversion are recorded in `data/circle_feature_widths_source.json`. Values are in `data/circle_feature_widths.csv`.

One **Ablations** box groups three component tests, separated by subheadings and rules:

- **Spatial feature extractor:** A native LaTeX table retains all seven frozen extractor alternatives from Table 3 across all three datasets, with the SLDA readout. The extractor-specific settings and ensemble sizes were tuned per variant.
- **Classification head:** A native LaTeX table retains all seven analytic heads from Table 6 across the three datasets. Its control sentence states that all heads use CIRCLE's modified BiRC2D [5] feature extractor. The large TinyImageNet uncertainty of Ridge RLS is preserved.
- **How to divide 16 reservoirs:** A sentence before the plot explicitly fixes the total budget at 16 reservoir instances and defines the changing allocation: `m` reservoirs per head and `k` prediction heads, with `mk=16`, followed by “(CIFAR-100)” in the same sentence. The heading remains “How to divide 16 reservoirs.” The restored horizontal-bar figure shows the allocations and their exact mean incremental accuracy: `(m,k)=(4,4)` gives `52.97 ± 0.31`, `(1,16)` gives `49.35 ± 0.11`, and `(16,1)` gives `45.37 ± 0.99` mean incremental accuracy on CIFAR-100 at 20 tasks.

The ablation panel ends with a larger takeaway: “These ablations support our choice of BiRC2D features, SLDA heads and two-level ensembling.” This 23/29 pt takeaway matches the reservoir-budget sentence and sits on one line below the reservoir-budget plot, with no forced line break. The plot is shifted upward by 0.2 cm without resizing. The last column is widened by 1.3 cm, taken from the third column, so the complete takeaway fits at this font size. The third-column plots are 28.7 cm wide; the native ablation tables are widened to 31.3 cm without changing their type sizes.

The component tables and grouping plot use mean incremental accuracy and sample SD over five seeds. The section 08 metric line states T=20 and five seeds once for the whole section. Every reported variant is retained. Bold rows identify CIRCLE in the tables, and teal identifies the best fixed-budget allocation in the plot. Values were extracted from the updated PDF into `data/component_ablations.csv` and `data/grouping_budget.csv`, with protocols recorded in `data/component_ablations_source.json`. The compact comparison descriptions retain the essential controls and per-variant tuning qualifications. Repeated protocol strings and interpretations of visibly leading curves are omitted.

The conclusions summarize the contribution and the measured results: CIRCLE demonstrates a data-free approach to cold-start EFCIL that avoids first-task feature bias and representation drift, achieves the best long-horizon accuracy and lowest measured training time on all three benchmarks, and trained-backbone methods lead at short horizons. The conclusion emphasizes the broader design contribution rather than listing its components. Its panel is expanded into the existing gaps while retaining 24/30 pt body text. The unsupported inference-cost claim is removed. Repeated numerical gains and ablation summaries are removed. The 500-task experiment remains omitted.

All text-width TikZ nodes end their paragraphs before leaving their font-setting scope, preserving the requested leading for wrapped lines. Text is ragged right. This fixes the cramped multi-line text throughout the poster. Plot axes and table headers carry metric names and units, replacing redundant captions. The extractor and readout comparisons use native LaTeX tables with aligned dataset columns. Both abbreviate ImageNet-Subset as “ImgNet-Subset” so all dataset headers fit on one line. Training time and fixed-budget grouping are figures. Horizon and feature-width trends remain plots.

## Citations

The original numbered reference system is restored: EFC++ [1], AdaGauss [2], ACIL [3], FeCAM [4], BiRC2D [5] and streaming LDA [6]. `references.tex` supplies panel 10 below Conclusions, including authors, full titles, venues and years. Each full title links to its primary publication. The normal build depends on `references.tex`, and `data/references.json` retains the publication metadata. The concise component rationale remains in the feature-extractor and prediction-head panels. Conclusions contains only the three accepted takeaways.

## Contacts

Both contacts are printed beneath their corresponding author names and have clickable mailto links:

- Augustinas Jučas: `augustinas.jucas@st-hildas.ox.ac.uk`
- Yangchen Pan: `yangchen.pan@cityu.edu.hk`

Both are listed in the [published paper](https://arxiv.org/html/2606.27095v2). Yangchen's email is also confirmed on his [CityU faculty profile](https://www.ds.cityu.edu.hk/people/academic-staff/professor-yangchen-pan).

## Editing and regeneration

- `poster.tex`: layout, text, head equations and contact block, in centimetres from the bottom-left page corner.
- `references.tex`: numbered, linked bibliography. Metadata in `data/references.json`.
- `assets/drawio/Ensembling.drawio`, `Ours_Bidirectional.drawio`: untouched original diagram sources.
- `assets/drawio/poster/`: restyled editable copies.
- `assets/original/`: untouched reference PDFs from the paper.
- `scripts/restyle_diagrams.py`: palette/font changes and source-equivalence checks.
- `scripts/export_diagrams.py`: draw.io SVG export, followed by Chrome PDF export with embedded font files.
- `scripts/make_figures.py`: accuracy plots, feature-width sweep, native LaTeX component-ablation tables, training-time bars and fixed-budget grouping plot generated from the CSV data.
- `data/`: original result/timing values, derived highlights and provenance.

To regenerate plots and timing graphics:

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
make figures
make preview
```

To regenerate the model figure PDFs, install draw.io Desktop and Chrome, and set `DRAWIO` and, if necessary, `CHROME` to their executable paths:

```bash
DRAWIO="/Applications/draw.io.app/Contents/MacOS/draw.io" make diagrams
make preview
```

## Verification

Inspect `build/validation.json` for physical dimensions, page bounds, embedded fonts, source hashes and the final PDF hash. The poster is also rendered and checked as a whole and in enlarged crops. The LaTeX build should have no overflow, missing-glyph or other layout warnings.

## Final audit

`reports/final_audit.json` records the final source-data, notation, citation/link, font, page/panel-bound and visual checks. All 132 main-result rows were independently checked against Table 1, alongside 18 timing entries, 13 baseline width settings, 15 vector-derived CIRCLE width points, 42 component-ablation entries and 3 fixed-budget allocations. The width takeaway was scoped to gains beyond the original baseline widths, and both single-dataset plots now identify CIFAR-100. The documented probability-versus-score averaging discrepancy between the paper and implementation remains, with the poster following the checked implementation.
