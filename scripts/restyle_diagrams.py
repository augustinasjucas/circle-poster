"""Recolor the original draw.io cells without moving or resizing diagram content.

Colors, font family and equivalent font-matched math markup change.
Twelve score labels also receive the explicitly requested left-padding fix. The
three seed-group labels receive an inset to clear their dashed borders. The
ensemble's percent signs are removed because the implementation averages raw
SLDA scores. Thesis-specific references and the redundant extractor inset are
omitted. Every
retained cell, connector, font size and alignment is checked against the source.
"""
from pathlib import Path
import json,re,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'assets/drawio/poster';OUT.mkdir(exist_ok=True)
INK='#26323D'
GROUP_LABEL_IDS={'NZvHAcokaQboSrGbTFLj-25','NZvHAcokaQboSrGbTFLj-99','NZvHAcokaQboSrGbTFLj-114'}
COLOR_MAP={
 '#ff6666':'#D7EEEA','#ea6b66':'#D7EEEA','#ffe342':'#EDF6F4',
 '#a9c4eb':'#EDF6F4','#e6e6e6':'#FFFFFF',
 '#99ffcc':'#B8DEDA','#ffff33':'#E0EFEC',
 '#99ccff':'#CDE7E2','#663300':'#77B4AB','#333333':'#AED1CA',
}

def styles(c):
 return dict(v.split('=',1) if '=' in v else (v,'') for v in c.get('style','').split(';') if v)
def putstyle(c,d):c.set('style',';'.join(f'{k}={v}' if v else k for k,v in d.items())+';')
# U+03D5 matches the straight-stem LaTeX \phi; U+03C6 is the alternate phi form.
def markup(match):
 v=match.group(1)
 if m:=re.fullmatch(r'\\phi_([1-6s])',v):return f'<i>ϕ</i><sub>{m[1]}</sub>'
 if m:=re.fullmatch(r'\\Phi_\{G_([1-3])\}',v):return f'<i>Φ</i><sub><i>G</i><sub>{m[1]}</sub></sub>'
 if m:=re.fullmatch(r'h_([1-3])',v):return f'<i>h</i><sub>{m[1]}</sub>'
 if m:=re.fullmatch(r'G_([1-3])\s*=\s*\\\{(\d),(\d)\\\}',v):return f'<i>G</i><sub>{m[1]}</sub> = {{{m[2]},{m[3]}}}'
 if m:=re.fullmatch(r'(\d+)\\%',v):return m[1]
 if r'\times L' in v:return '× <i>L</i>'
 if v==r'\frac{1}{3}\sum':
  return '<span style="display:inline-flex;align-items:center;gap:.3em"><span style="display:inline-block;line-height:1;text-align:center;font-size:.8em"><span style="display:block;border-bottom:1px solid #26323D">1</span><span style="display:block">3</span></span>Σ</span>'
 raise ValueError('Unrecognized math label: '+repr(v))

report={}
for original,name in [('Ours_Bidirectional','extractor'),('Ensembling','ensembling')]:
 source=E.parse(ROOT/f'assets/drawio/{original}.drawio')
 tree=E.parse(ROOT/f'assets/drawio/{original}.drawio');root=tree.find('.//root')
 omitted=[]
 # The extractor is now defined explicitly in its own panel; omit its inset.
 inset_ids={f'K_Q5FDf617lTkqR9nUlO-{n}' for n in ['4529','4526','4528','4515','4514']}
 for c in list(root):
  d=styles(c);v=c.get('value','');g=c.find('mxGeometry')
  if name=='ensembling' and c.get('id') in inset_ids:
   omitted.append(c.get('id'));root.remove(c);continue
  if name=='extractor' and ('Section 4.2' in v or (d.get('shape')=='curlyBracket' and g is not None and float(g.get('x','0'))>590)):
   omitted.append(c.get('id'));root.remove(c);continue
  d['fontFamily']='TeXGyreTermesX';d.pop('fontSource',None)
  d['fontColor']=INK
  if 'strokeColor' in d and d['strokeColor'] not in ('none','inherit'):d['strokeColor']=INK
  if 'text' in d:d['strokeColor']='none'  # Match the original borderless text cells.
  fill=d.get('fillColor','')
  if fill.lower() in COLOR_MAP:d['fillColor']=COLOR_MAP[fill.lower()]
  if 'light-dark(' in fill:
   if '#00CC66' in fill:d['fillColor']='#E0EFEC'
   elif '#00CCCC' in fill:d['fillColor']='#A5D6CE'
   else:d['fillColor']='#CDE7E2'
  if v:
   # Preserve the original outer markup, sizes, spacing and alignment.
   v=re.sub(r'\sdata-font-src="[^"]*"','',v)
   v=re.sub(r'color:\s*light-dark\([^;]*?\);?','',v)
   v=re.sub(r'(?<!background-)color:\s*(?:#[0-9A-Fa-f]+|rgb\([^)]*\))\s*;?','',v)
   v=re.sub(r'background-color:\s*rgb\([^)]*\)\s*;?','background-color: transparent;',v)
   v=re.sub(r'\$\$(.*?)\$\$',markup,v)
   v=re.sub(r'\\\((.*?)\\\)',markup,v)
   c.set('value',v)
  # Name the single-reservoir output explicitly to distinguish it from group features.
  if name=='extractor' and c.get('id')=='l6394ajTKWHH6tfRQTn1-802':
   c.set('value','Embedding<br><i>ϕ</i><sub><i>s</i></sub>(<i>x</i>)')
  # Requested label inset: move all example score text off the bar borders.
  if name=='ensembling' and re.sub(r'<[^>]+>','',c.get('value','')).strip().isdigit():
   assert d.get('spacingLeft')=='-2'
   d['spacingLeft']='2'
  # Keep seed-group text clear of the dashed left border without moving cells.
  if name=='ensembling' and c.get('id') in GROUP_LABEL_IDS:
   assert 'spacingLeft' not in d
   d['spacingLeft']='6'
  putstyle(c,d)
 # Check every retained cell's complete geometry, terminals and text sizing.
 src={c.get('id'):c for c in source.findall('.//mxCell')}
 checked=0
 for c in tree.findall('.//mxCell'):
  old=src[c.get('id')]
  for key in ['parent','source','target','edge','vertex']:assert c.get(key)==old.get(key),(name,c.get('id'),key)
  ga,gb=c.find('mxGeometry'),old.find('mxGeometry')
  assert (E.tostring(ga) if ga is not None else None)==(E.tostring(gb) if gb is not None else None),(name,c.get('id'),'geometry')
  a,b=styles(c),styles(old)
  for key in ['fontSize','align','verticalAlign','spacingTop','spacingLeft','rotation','dashPattern','strokeWidth','shape']:
   if name=='ensembling' and key=='spacingLeft' and re.sub(r'<[^>]+>','',c.get('value','')).strip().isdigit():
    assert a.get(key)=='2' and b.get(key)=='-2'
   elif name=='ensembling' and key=='spacingLeft' and c.get('id') in GROUP_LABEL_IDS:
    assert a.get(key)=='6' and b.get(key) is None
   else:
    assert a.get(key)==b.get(key),(name,c.get('id'),key)
  checked+=1
 tree.write(OUT/f'{name}.drawio',encoding='utf-8',xml_declaration=True)
 report[name]={'retained_cells':checked,'geometry':'Identical to source for every retained cell, including connector points.','font_sizes_alignment_shapes':'Identical to source; numeric score cells have spacingLeft=2 instead of -2 and three seed-group labels have spacingLeft=6, explicitly requested by the author.' if name=='ensembling' else 'Identical to source.','omitted_annotations_or_redundant_inset':omitted,'score_label_padding':{'cells':12,'spacingLeft_before':-2,'spacingLeft_after':2} if name=='ensembling' else None,'group_label_padding':{'cells':3,'spacingLeft_before':None,'spacingLeft_after':6} if name=='ensembling' else None,'semantic_changes':['Percent signs removed from example class scores to match the public implementation.','Extractor labels use U+03D5 phi to match LaTeX phi, rather than the alternate U+03C6 form.'] if name=='ensembling' else ['Output embedding is explicitly labeled as the single-reservoir feature ϕ_s(x).']}
(ROOT/'data/diagram_equivalence.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report,indent=2))
