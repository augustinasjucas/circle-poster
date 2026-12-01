"""Recover Figure 2's fixed-k=8 mean curve from its vector PDF, without raster tracing.

Requires PyMuPDF only for extraction; normal poster builds use the included CSV.
The x-axis is m; convert to per-head width using the paper's CIFAR-100 d_r=1100.
"""
from pathlib import Path
import csv,hashlib,json,shutil
import fitz
ROOT=Path(__file__).resolve().parents[1]
source=ROOT/'assets/original/circle_feature_ensemble.pdf'
if not source.exists():
    shutil.copyfile(ROOT.parent/'final_neurips/figures/ensemble_size_ablation_sweep_f.pdf',source)
page=fitz.open(source)[0]
drawings=page.get_drawings()
# Four long horizontal grid lines mark 40,45,50,55; PDF uses downward y.
grid=[]
for d in drawings:
    if len(d['items'])==1 and d['items'][0][0]=='l':
        p,q=d['items'][0][1:]
        if abs(p.y-q.y)<1e-5 and q.x-p.x>100 and d['color'] and .8<d['color'][0]<.9:
            grid.append(p.y)
assert len(grid)==4
y40,y45,y50,y55=sorted(grid,reverse=True)
scale=(y40-y55)/15
assert abs((y40-y45)/scale-5)<1e-4
# Original Figure 2 labels k=8 with the green triangle curve.
curves=[d for d in drawings if len(d['items'])==14 and d['color'] and abs(d['color'][0]-.3294118)<1e-5 and d['fill'] is None]
assert len(curves)==1
curve=curves[0]
points=[curve['items'][0][1]]+[seg[2] for seg in curve['items']]
assert len(points)==15
step=(points[-1].x-points[0].x)/14
rows=[]
for m,p in enumerate(points,1):
    assert abs(p.x-(points[0].x+(m-1)*step))<1e-4
    mean=40+(y40-p.y)/scale
    rows.append({'method':'CIRCLE','feature_ensemble_size':m,'prediction_heads':8,'reservoir_width':1100,'feature_width':m*1100,'mean_accuracy':f'{mean:.4f}','seeds':5,'original_width':str(m==8).lower()})
assert abs(float(rows[7]['mean_accuracy'])-55.9)<.05
with (ROOT/'data/circle_feature_widths.csv').open('w') as f:
    w=csv.DictWriter(f,fieldnames=rows[0].keys());w.writeheader();w.writerows(rows)
meta={'source_pdf':'assets/original/circle_feature_ensemble.pdf','source_sha256':hashlib.sha256(source.read_bytes()).hexdigest(),'paper_url':'https://arxiv.org/pdf/2606.27095v2','figure':'Figure 2, middle panel (feature-ensembling sweep)','dataset':'CIFAR-100','tasks':20,'prediction_heads':8,'seeds':5,'metric':'Mean incremental accuracy (%)','points':15,'feature_ensemble_range':[1,15],'feature_width_range':[1100,16500],'width_mapping':'d = m * d_r; d_r = 1100, the published CIFAR-100 T=20 default; k=8 remains fixed.','mapping_basis':'Section 4.3 states non-ablated components use the default CIRCLE configuration; Appendix D.2 gives reservoir output dimension 1100 and k=8.','extraction':'Mean-line vector coordinates extracted with PyMuPDF; calibrated to the four printed y-axis grid lines. Derived means rounded to 4 decimals; no raw seed values inferred.','uncertainty':'CIRCLE plotted as mean line only; original shaded band not reinterpreted as seed-level data. Baseline Table 9 error bars remain sample SD.','pdf_y_grid':{'40':y40,'45':y45,'50':y50,'55':y55},'pdf_mean_line_xy':[[p.x,p.y] for p in points],'comparison':'Different mechanisms for changing width: reservoir concatenation for CIRCLE, final-stage width for EFC++, bottleneck width for AdaGauss. This is not an equal-width or equal-budget experiment.'}
# Check that the local source curve is the one embedded in the updated arXiv PDF.
latest=fitz.open(ROOT/'assets/original/arxiv_2606.27095v2.pdf')[9]
embedded=[d for d in latest.get_drawings() if len(d['items'])==14 and d['color'] and abs(d['color'][0]-.3294118)<1e-5]
embedded=max(embedded,key=lambda d:d['rect'].x0)
q=[embedded['items'][0][1]]+[seg[2] for seg in embedded['items']]
a=(q[-1].x-q[0].x)/(points[-1].x-points[0].x)
bx=q[0].x-a*points[0].x;by=q[0].y-a*points[0].y
error=max(max(abs(v.x-(a*u.x+bx)),abs(v.y-(a*u.y+by))) for u,v in zip(points,q))
assert error<1e-4
meta['arxiv_figure_crosscheck']={'pdf_page':10,'vector_points':15,'maximum_affine_coordinate_error_pt':error}
(ROOT/'data/circle_feature_widths_source.json').write_text(json.dumps(meta,indent=2)+'\n')
print('Recovered 15 CIRCLE means; k=8, d=1100m; width 1100–16500.')
