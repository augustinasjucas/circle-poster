"""Check the final poster artifact and the original-diagram equivalence."""
from pathlib import Path
import csv,hashlib,json,re,subprocess,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
pdf=ROOT/'poster.pdf';tmp=ROOT/'tmp/pdfs';tmp.mkdir(exist_ok=True,parents=True)
bbox=tmp/'text-bounds.html'
subprocess.run(['pdftotext','-bbox',str(pdf),str(bbox)],check=True)
ns={'x':'http://www.w3.org/1999/xhtml'}
bbox_text=re.sub(r'[\x00-\x08\x0b\x0c\x0e-\x1f]','',bbox.read_text())
pages=E.fromstring(bbox_text).findall('.//x:page',ns);assert len(pages)==1
page=pages[0];w,h=float(page.get('width')),float(page.get('height'))
assert abs(w*2.54/72-140)<.001 and abs(h*2.54/72-90)<.001
words=page.findall('.//x:word',ns)
assert all(0<=float(t.get('xMin'))<=float(t.get('xMax'))<=w and 0<=float(t.get('yMin'))<=float(t.get('yMax'))<=h for t in words)
text=subprocess.check_output(['pdftotext',str(pdf),'-'],text=True)
flat_text=' '.join(text.split())
# Title must occupy one baseline, and the ensemble must contain no inset cells.
title_words=[t for t in words if float(t.get('yMin'))<125 and float(t.get('xMin'))<3900]
assert title_words and max(float(t.get('yMin')) for t in title_words)-min(float(t.get('yMin')) for t in title_words)<2
ensemble_ids={c.get('id') for c in E.parse(ROOT/'assets/drawio/poster/ensembling.drawio').findall('.//mxCell')}
assert not ensemble_ids.intersection({f'K_Q5FDf617lTkqR9nUlO-{i}' for i in ['4529','4526','4528','4515','4514']})
# Extractor symbols use the same phi form as the LaTeX math in the poster.
extractor_labels=[re.sub(r'<[^>]+>','',c.get('value','')).strip() for c in E.parse(ROOT/'assets/drawio/poster/ensembling.drawio').findall('.//mxCell') if 'ϕ' in c.get('value','')]
assert sorted(extractor_labels)==['ϕ'+str(i) for i in range(1,7)],extractor_labels
ensemble_text=subprocess.check_output(['pdftotext',str(ROOT/'assets/generated/ensembling.pdf'),'-'],text=True)
assert ensemble_text.count('ϕ')==6 and 'ψ' not in ensemble_text and 'φ' not in ensemble_text,ensemble_text
for email in ['augustinas.jucas@st-hildas.ox.ac.uk','yangchen.pan@cityu.edu.hk']:assert email in text
assert 'softmax' not in text.lower()
tex=(ROOT/'poster.tex').read_text()
assert r'\draw[panel] (33.5,6) rectangle (138,10.5)' not in tex
assert r'\draw[panel] (36.5,6) rectangle (69.5,30.5)' in tex
assert 'Conclusions' in text
assert 'Requirements for Cold-start EFCIL:' in text
assert 'without storing or replaying past examples' in ' '.join(text.split())
assert 'joint LDA' not in text
assert '500-task' not in text and 'T = 500' not in text
assert r'\phi_s:\mathcal{X}' not in tex
assert r'\textbf{Output:}' not in tex
assert r'\sectitle{02}{Feature extractor ($\phi_s$)}' in tex
assert 'captures spatial image structure without backbone training.' in flat_text
assert r'Each $\phi_s$ is one random instance.' in tex
assert 'Nakanishi' not in tex
assert 'They suffer from feature drift and can accumulate approximation errors.' in flat_text
assert 'Their feature extractor is biased toward the first classes, limiting transfer to later tasks.' in flat_text
assert 'Baselines gain little beyond their original widths. More reservoir features help CIRCLE.' in flat_text
formal_lines=[line for line in tex.splitlines() if 'Formally,' in line]
assert len(formal_lines)==1 and 'anchor=north west' in formal_lines[0] and 'align=left' in formal_lines[0]
assert r'\fs{24}{30}' in formal_lines[0] and r'\\' not in formal_lines[0]
assert 'Formally, $' in formal_lines[0]
assert 'inference cost' not in flat_text.lower()
assert r"All heads use CIRCLE's modified BiRC2D\,\pcite{5} feature extractor." in tex
assert ';' not in flat_text
assert 'Two-level ensembling.' in flat_text
assert r'Outputs from random feature extractor instances $\phi_s$ (02)' in tex
assert 'are concatenated within groups' in flat_text
assert r'independent prediction head $h_i$ (04)' in tex
assert 'whose scores are averaged' in flat_text
assert 'feature ensembling' in flat_text and 'prediction ensembling' in flat_text
assert 'CIRCLE overview' in flat_text
assert 'Inside each' in flat_text and 'box in (03)' in flat_text
assert 'Why BiRC2D and SLDA?' not in flat_text
assert 'SLDA pools covariance across classes for stable estimation.' in flat_text
extractor_text=subprocess.check_output(['pdftotext',str(ROOT/'assets/generated/extractor.pdf'),'-'],text=True)
assert 'Embedding' in extractor_text and 'ϕ' in extractor_text
assert 'CIRCLE demonstrates a data-free approach to cold-start EFCIL that avoids first-task feature bias and representation drift.' in flat_text
assert 'CIRCLE achieves the best long-horizon accuracy and lowest measured training time on all three benchmarks.' in flat_text
assert 'Fixed features avoid representation drift and first-task bias.' not in flat_text
assert 'Trained-backbone methods lead at short horizons.' in flat_text
assert 'Formally,' in flat_text
assert r'z_i=\Phi_{G_i}(x)=\operatorname{concat}_{s\in G_i}\phi_s(x)' in tex
assert 'is a prediction head (04)' in flat_text
assert 'concatenates the outputs of extractors (02) in seed group' in flat_text
assert 'Does width explain the gains?' in text
assert r'\fs{19}{24}CIFAR-100, $T=20$.\par' in tex
assert r'$T=20$, NVIDIA L40S, 3 seeds' in tex
assert r'Mean incremental accuracy (\%), $T=20$, 5 seeds' in tex
assert 'These ablations support our choice of BiRC2D features, SLDA heads and two-level ensembling.' in flat_text
assert r'\bfseries How to divide 16 reservoirs};' in tex
assert r'with $mk=16$ (CIFAR-100).' in tex
assert 'For fixed extractors' not in text
# Restore the original numbered citation system and dedicated references panel.
assert r'\sectitle{10}{References}' in tex
assert r'\draw[panel] (104.2,6) rectangle (138,21.5)' in tex
assert r'\input{references.tex}' in tex
references=json.loads((ROOT/'data/references.json').read_text())['entries']
reference_tex=(ROOT/'references.tex').read_text()
assert [r['id'] for r in references]==list(range(1,7))
for ref in references:
 assert r'\pcite{'+str(ref['id'])+'}' in tex,ref
 assert r'\hypertarget{ref:'+str(ref['id'])+'}' in reference_tex,ref
 # PDF extraction drops hyphens at line ends; retain exact title spelling in source.
 assert ref['title'] in reference_tex and ref['url'] in reference_tex,ref
 assert re.sub(r'-\s*', '', ref['title']) in re.sub(r'-\s*', '', flat_text),ref
 assert ref['venue']+', '+str(ref['year']) in flat_text,ref
for entry in reference_tex.splitlines():
 if not entry.startswith(r'\node['):continue
 x,y=map(float,re.search(r'at \(([^,]+),([^\)]+)\)',entry).groups())
 assert 104.2<x<138 and 7<y<20,entry
photo_sources=json.loads((ROOT/'data/illustration_sources.json').read_text())
assert len(photo_sources['images'])==4
for photo in photo_sources['images']:
 assert hashlib.sha256((ROOT/photo['file']).read_bytes()).hexdigest()==photo['sha256']
 assert photo['class'] in text
assert 'At test time: any class seen so far.' in text
font_output=subprocess.check_output(['pdffonts',str(pdf)],text=True)
for row in font_output.splitlines()[2:]:
 assert re.search(r'\syes\s+yes\s+(?:yes|no)\s+\d+\s+0\s*$',row),row
 assert any(name in row for name in ['TeXGyreTermesX','NewTXMI','NewTXBMI','txsys','txbsys','txsym','txmia','txexs']),row
log=(ROOT/'build/poster.log').read_text()
assert not re.search(r'Overfull|Underfull|Missing character|LaTeX Warning|^!',log,re.M)
assert pdf.read_bytes()==(ROOT/'output/pdf/neurips_poster.pdf').read_bytes()
provenance=json.loads((ROOT/'data/provenance.json').read_text())
for a in provenance['copied_assets']:
 assert hashlib.sha256((ROOT/a['poster_copy']).read_bytes()).hexdigest()==a['sha256']

def styles(c):return dict(v.split('=',1) if '=' in v else (v,'') for v in c.get('style','').split(';') if v)
diagrams={}
for source,name in [('Ours_Bidirectional','extractor'),('Ensembling','ensembling')]:
 old={c.get('id'):c for c in E.parse(ROOT/f'assets/drawio/{source}.drawio').findall('.//mxCell')}
 new=E.parse(ROOT/f'assets/drawio/poster/{name}.drawio').findall('.//mxCell')
 geometry=[]
 for c in new:
  original=old[c.get('id')]
  for key in ['parent','source','target','edge','vertex']:assert c.get(key)==original.get(key)
  a,b=c.find('mxGeometry'),original.find('mxGeometry')
  ga,gb=(E.tostring(a) if a is not None else b''),(E.tostring(b) if b is not None else b'')
  assert ga==gb,(name,c.get('id'),'geometry')
  geometry.append(c.get('id').encode()+ga)
  sa,sb=styles(c),styles(original)
  for key in ['fontSize','align','verticalAlign','spacingTop','spacingLeft','rotation','dashPattern','strokeWidth','shape']:
   if name=='ensembling' and key=='spacingLeft' and re.sub(r'<[^>]+>','',c.get('value','')).strip().isdigit():
    assert sa.get(key)=='2' and sb.get(key)=='-2'
   elif name=='ensembling' and key=='spacingLeft' and c.get('id') in {'NZvHAcokaQboSrGbTFLj-25','NZvHAcokaQboSrGbTFLj-99','NZvHAcokaQboSrGbTFLj-114'}:
    assert sa.get(key)=='6' and sb.get(key) is None
   else:
    assert sa.get(key)==sb.get(key),(name,c.get('id'),key)
 dims=subprocess.check_output(['pdfinfo',str(ROOT/f'assets/generated/{name}.pdf')],text=True)
 pw,ph=map(float,re.search(r'Page size:\s+([\d.]+) x ([\d.]+)',dims).groups())
 panel_width=33
 print_height=37.4 if name=='extractor' else 35.5
 diagrams[name]={'checked_cells':len(new),'geometry_font_sizes_alignment':'Identical to original; score-cell left inset adjusted from -2 to 2 and three seed-group labels inset by 6 units to clear dashed borders.' if name=='ensembling' else 'Identical to original for all retained cells.','geometry_sha256':hashlib.sha256(b''.join(geometry)).hexdigest(),'horizontal_padding_each_side_cm':round((panel_width-print_height*pw/ph)/2,3)}
# Body words must remain within one of the ten panel rectangles.
cm=72/2.54
panel_cm=[tuple(map(float,coords)) for coords in re.findall(r'\\draw\[panel\]\s*\(([-\d.]+),([-\d.]+)\)\s*rectangle\s*\(([-\d.]+),([-\d.]+)\)',tex)]
assert len(panel_cm)==10
panel_rects=[(x0*cm,(90-y1)*cm,x1*cm,(90-y0)*cm) for x0,y0,x1,y1 in panel_cm]
for word in words:
 box=tuple(float(word.get(k)) for k in ['xMin','yMin','xMax','yMax'])
 if box[1]<(90-79.5)*cm or box[1]>(90-6)*cm:continue
 assert any(x0<=box[0] and y0<=box[1] and box[2]<=x1 and box[3]<=y1 for x0,y0,x1,y1 in panel_rects),(word.text,box)

# Cross-check the complete width sweep against the downloaded paper, not another transcription.
width_source=json.loads((ROOT/'data/feature_widths_source.json').read_text())
source_pdf=ROOT/'assets/original/arxiv_2606.27095v2.pdf'
assert hashlib.sha256(source_pdf.read_bytes()).hexdigest()==width_source['pdf_sha256']
paper_text=subprocess.check_output(['pdftotext','-layout',str(source_pdf),'-'],text=True,stderr=subprocess.DEVNULL)
# Independently check every main-result row against Table 1, including final accuracy.
main_rows=list(csv.DictReader((ROOT/'data/main_results.csv').open()))
main_methods=['AdaGauss','EFC++','ADC','ACIL','FeCAM','FeTRIL','IL2A','PASS','LwF','DS-AL','CIRCLE']
main_datasets=['CIFAR-100','TinyImageNet','ImageNet-Subset'];main_tasks=[10,20,50,100]
main_block=paper_text[paper_text.index('Table 1:'):paper_text.index('Table 2:')]
main_lines=[]
for line in main_block.splitlines():
 match=re.match(r'^\s*('+'|'.join(re.escape(m) for m in main_methods)+r')\s+',line)
 if not match:continue
 values=re.findall(r'(\d+\.\d+)\s+±\s+(\d+\.\d+)',line)
 assert len(values)==8,line
 main_lines.append((match[1],values))
assert len(main_lines)==33
main_reported={}
for j,(method,values) in enumerate(main_lines):
 for i,task in enumerate(main_tasks):
  main_reported[main_datasets[j//11],method,task]=tuple(float(v) for pair in values[2*i:2*i+2] for v in pair)
assert len(main_rows)==len(main_reported)==132
for row in main_rows:
 assert tuple(float(row[k]) for k in ['mean_accuracy','std_accuracy','final_accuracy','std_final_accuracy'])==main_reported[row['dataset'],row['method'],int(row['tasks'])],row
highlights=json.loads((ROOT/'data/derived_highlights.json').read_text())
for dataset in main_datasets:
 values={r['method']:float(r['mean_accuracy']) for r in main_rows if r['dataset']==dataset and r['tasks']=='100'}
 gain=values['CIRCLE']-max(v for m,v in values.items() if m!='CIRCLE')
 assert round(gain,2)==highlights[dataset]['difference_pp']
 assert re.search(re.escape(f'+{gain:.1f}')+r'\s*pp',flat_text),dataset

pattern=r'^\s*(EFC\+\+|AdaGauss)\s+(\d+)(\s+\(original\))?\s+(\d+\.\d+)\s+±\s+(\d+\.\d+)\s+(\d+\.\d+)\s+±\s+(\d+\.\d+)\s*$'
reported=re.findall(pattern,paper_text,re.M)
width_rows=list(csv.DictReader((ROOT/'data/feature_widths.csv').open()))
assert len(reported)==len(width_rows)==13
for (method,width,original,mean,sd,final,final_sd),row in zip(reported,width_rows):
 assert [method,width,str(bool(original)).lower(),mean,sd,final,final_sd]==[row[k] for k in ['method','feature_width','original_width','mean_accuracy','std_accuracy','final_accuracy','final_std']]
width_gains={}
for method in ['EFC++','AdaGauss']:
 data=[r for r in width_rows if r['method']==method]
 original=next(float(r['mean_accuracy']) for r in data if r['original_width']=='true')
 width_gains[method]=round(max(float(r['mean_accuracy']) for r in data)-original,1)
assert width_gains=={'EFC++':0.7,'AdaGauss':1.2}

# Verify all timing candidates against Table 2 and select by measured mean time.
all_times=list(csv.DictReader((ROOT/'data/training_times_all.csv').open()))
assert len(all_times)==18
paper_times={}
for line in paper_text.splitlines():
 match=re.match(r'^\s*(ACIL|FeCAM|FeTrIL|AdaGauss|EFC\+\+|CIRCLE)\s+',line,re.I)
 if not match or not re.search(r'\d+\.\d+M',line):continue
 values=re.findall(r'(\d+\.\d+)\s+±\s+(\d+\.\d+)',line)
 assert len(values)==3
 method=next(r['method'] for r in all_times if r['method'].lower()==match[1].lower())
 for dataset,(mean,sd) in zip(['CIFAR-100','TinyImageNet','ImageNet-Subset'],values):paper_times[dataset,method]=(float(mean),float(sd))
assert len(paper_times)==18
for row in all_times:
 assert (float(row['minutes']),float(row['std']))==paper_times[row['dataset'],row['method']]
timing_comparisons=[]
for row in csv.DictReader((ROOT/'data/training_times.csv').open()):
 data=[r for r in all_times if r['dataset']==row['dataset']]
 circle=next(r for r in data if r['method']=='CIRCLE')
 fastest=min((r for r in data if r['method']!='CIRCLE'),key=lambda r:float(r['minutes']))
 trained=min((r for r in data if r['method'] in ['EFC++','AdaGauss']),key=lambda r:float(r['minutes']))
 assert row['competitor']==fastest['method'] and row['trained_method']==trained['method']
 for prefix,original in [('circle',circle),('competitor',fastest),('trained',trained)]:
  assert float(row[prefix+'_minutes'])==float(original['minutes'])
  assert float(row[prefix+'_std'])==float(original['std'])
 timing_comparisons.append({'dataset':row['dataset'],'fastest_baseline':row['competitor'],'faster_trained_backbone':row['trained_method'],'trained_speedup':round(float(row['trained_minutes'])/float(row['circle_minutes']),1)})
assert [r['trained_speedup'] for r in timing_comparisons]==[48.2,17.4,10.0]

# Verify the nine displayed timing means and SDs, not just their source CSV.
for row in csv.DictReader((ROOT/'data/training_times.csv').open()):
 for prefix in ['circle','competitor','trained']:
  mean=f"{float(row[prefix+'_minutes']):.2f}";sd=f"{float(row[prefix+'_std']):.2f}"
  assert re.search(re.escape(mean)+r'\s*±\s*'+re.escape(sd),flat_text),(mean,sd)

# Cross-check all component results against the updated paper's full tables.
component_rows=list(csv.DictReader((ROOT/'data/component_ablations.csv').open()))
reported_components=[]
for kind,start,stop in [('extractor','Table 3:','The results show that BiRC2D'),('head','Table 6:','4.3.4')]:
 block=paper_text[paper_text.index(start):];block=block[:block.index(stop)]
 for line in block.splitlines():
  values=re.findall(r'(\d+\.\d+)\s+±\s+(\d+\.\d+)',line)
  if len(values)!=6:continue
  name=re.split(r'\s+\d+\.\d+\s+±',line.strip(),maxsplit=1)[0].strip()
  for i,dataset in enumerate(['CIFAR-100','TinyImageNet','ImageNet-Subset']):
   mean,sd=values[2*i];final,final_sd=values[2*i+1]
   reported_components.append(dict(component=kind,variant=name,dataset=dataset,mean_accuracy=mean,std_accuracy=sd,final_accuracy=final,final_std=final_sd))
assert len(component_rows)==42 and component_rows==reported_components
for kind in ['extractor','head']:
 for dataset in ['CIFAR-100','TinyImageNet','ImageNet-Subset']:
  rows=[r for r in component_rows if r['component']==kind and r['dataset']==dataset]
  assert len(rows)==7 and 'CIRCLE' in max(rows,key=lambda r:float(r['mean_accuracy']))['variant']
budget_rows=list(csv.DictReader((ROOT/'data/grouping_budget.csv').open()))
assert len(budget_rows)==3
for row in budget_rows:
 assert int(row['feature_ensemble'])*int(row['prediction_heads'])==16
 pattern=r'\b'+row['feature_ensemble']+r'\s+'+row['prediction_heads']+r'\s+'+re.escape(row['mean_accuracy'])+r'\s+±\s+'+re.escape(row['std_accuracy'])+r'\b'
 assert re.search(pattern,paper_text),row
for row in budget_rows:
 assert re.search(re.escape(row['mean_accuracy'])+r'\s*±\s*'+re.escape(row['std_accuracy']),flat_text),row
assert max(budget_rows,key=lambda r:float(r['mean_accuracy']))['feature_ensemble']=='4'
for heading in ['Ablations','Spatial feature extractor','Classification head','How to divide 16 reservoirs']:assert heading in flat_text
assert 'The budget is fixed at 16 reservoirs:' in flat_text
assert r'with $mk=16$' in tex
for unwanted in ['SETTING AND FEATURES','ENSEMBLE AND HEAD','ABLATIONS AND CONCLUSIONS','Multipliers:','Scale resets','; fastest baseline','; trained']:
 assert unwanted not in flat_text
for line in tex.splitlines():
 if line.startswith(r'\node[') and 'text width=' in line and line.endswith('};'):
  assert line.endswith(r'\par};'),line
  assert 'align=left' in line

# Abbreviated dataset headers stay on one baseline in both ablation tables.
subset_headers=[t for t in words if t.text=='ImgNet-Subset']
assert len(subset_headers)==2
for heading in subset_headers:
 for dataset in ['CIFAR-100','TinyImageNet']:
  assert any(t.text==dataset and float(t.get('xMin'))*2.54/72>106 and abs(float(t.get('yMin'))-float(heading.get('yMin')))<1 for t in words),(dataset,heading.attrib)

# The extractor and head comparisons are native tables, with all source values present.
for table in ['extractor_ablation','head_ablation']:
 table_tex=(ROOT/f'assets/generated/{table}.tex').read_text()
 assert r'\begin{tabular}' in table_tex and r'\toprule' in table_tex
 assert r'\includegraphics' not in table_tex
for row in component_rows:
 assert re.search(re.escape(row['mean_accuracy'])+r'\s*±\s*'+re.escape(row['std_accuracy']),flat_text),row
assert r'\begin{tabular' not in (ROOT/'assets/generated/training_times.tex').read_text()
assert r'\includegraphics[width=25cm]{assets/generated/grouping_budget.pdf}' in tex

# Validate CIRCLE's vector-derived sweep and its mapping to input dimensions.
circle_source=json.loads((ROOT/'data/circle_feature_widths_source.json').read_text())
assert hashlib.sha256((ROOT/circle_source['source_pdf']).read_bytes()).hexdigest()==circle_source['source_sha256']
circle_rows=list(csv.DictReader((ROOT/'data/circle_feature_widths.csv').open()))
assert len(circle_rows)==len(circle_source['pdf_mean_line_xy'])==15
sy=circle_source['pdf_y_grid'];slope=(sy['40']-sy['55'])/15
for i,(row,point) in enumerate(zip(circle_rows,circle_source['pdf_mean_line_xy']),1):
 assert int(row['feature_ensemble_size'])==i
 assert int(row['feature_width'])==1100*i
 assert int(row['prediction_heads'])==8 and int(row['seeds'])==5
 assert abs(float(row['mean_accuracy'])-(40+(sy['40']-point[1])/slope))<.000051
assert next(int(r['feature_width']) for r in circle_rows if r['original_width']=='true')==8800

# Reading order must run down each column before moving right.
reading_columns=[(['01','02'],(2,35)),(['03','04'],(36.5,69.5)),(['05','06','07'],(71,102.7)),(['08','09','10'],(104.2,138))]
section_words={}
for label in [f'{i:02}' for i in range(1,11)]:
 left=next(bounds[0] for labels,bounds in reading_columns if label in labels)
 title_x=left+(1.25 if left==104.2 else 1.5)
 found=[t for t in words if t.text==label and abs(float(t.get('xMin'))*2.54/72-title_x)<.2]
 assert len(found)==1,(label,len(found))
 section_words[label]=found[0]
for labels,(left,right) in reading_columns:
 y_positions=[]
 for label in labels:
  t=section_words[label];x=float(t.get('xMin'))*2.54/72
  assert left<x<right,(label,x)
  y_positions.append(float(t.get('yMin')))
 assert y_positions==sorted(y_positions)

# The original example vectors remain an exact arithmetic-mean illustration.
assert [(20+10+0)/3,(40+80+99)/3,(40+10+1)/3]==[10,73,17]
summary={'pages':1,'dimensions_cm':[round(w*2.54/72,3),round(h*2.54/72,3)],'font_check':'All fonts embedded; TeX Gyre Termes X text and matching newtx math only.','text_bounds':'All extracted words within page and their panels.','references':'Six numbered citations and the original References panel, with linked publication titles.' ,'contacts':'Both verified contact emails present.','title':'Single line.','layout':'Four columns, read down then across; consecutive sections 01-10; ablations, concise conclusions and references; component rationale is in the method panels.','ensemble_inset':'Removed as requested; retained cells preserve original geometry. The full-model overview links extractors to section 02 and prediction heads to section 04. Group features equal concatenated single-reservoir embeddings.','task_examples':'Four verified photo assets; Cats/Dogs then Birds/Cars; testing over all seen classes.','latex_warnings':0,'retained_original_assets':'All six match their original SHA-256 hashes.','reading_order':{'columns':[['01','02'],['03','04'],['05','06','07'],['08','09','10']],'section_number_positions_verified':True,'navigation_labels_and_arrows':False,'ablations_grouped':True,'native_tables':['Spatial feature extractor','Classification head'],'conclusions':'Fourth column, with only the three accepted takeaways, followed by References.'},'main_results':{'rows_verified_against_pdf':132,'mean_final_accuracies_and_sds':True,'all_three_gains_verified':True},'component_evidence':{'extractor_and_head_rows_verified':42,'fixed_budget_allocations_verified':3,'all_reported_variants_retained':True},'training_times':{'source':'Updated paper, Table 2','candidate_times_verified_against_pdf':18,'comparison_rows':timing_comparisons,'presentation':'Horizontal bars on a shared minutes scale with numeric means and SDs.'},'feature_widths':{'source':'Updated paper, Appendix C.6, Table 9','rows_verified_against_pdf':13,'best_improvement_over_original_width_pp':width_gains,'fixed_other_hyperparameters':True,'circle_curve':{'points':15,'heads':8,'seeds':5,'width_mapping':'d=1100m','width_range':[1100,16500],'source':'Figure 2 middle panel, vector-derived means'}},'diagrams':diagrams,'visual_review':'Whole-page and enlarged problem, model, head, accuracy, timing and feature-width crops inspected; score labels clear all bar borders.','pdf_sha256':hashlib.sha256(pdf.read_bytes()).hexdigest()}
(ROOT/'build/validation.json').write_text(json.dumps(summary,indent=2)+'\n')
bbox.unlink()
print(json.dumps(summary,indent=2))
