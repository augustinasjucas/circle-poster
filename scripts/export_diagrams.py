"""Export the edited original draw.io models with the poster's exact text fonts.

DRAWIO may point to an installed draw.io CLI. Chrome renders the exported SVG
with embedded TeX Gyre Termes X fonts, avoiding platform font substitution.
"""
from pathlib import Path
import os,shutil,subprocess,base64,re,sys,xml.etree.ElementTree as E
ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/'tmp/diagram-export';TMP.mkdir(exist_ok=True,parents=True)
DRAWIO=Path(os.environ.get('DRAWIO',shutil.which('drawio') or ('/Applications/draw.io.app/Contents/MacOS/draw.io' if Path('/Applications/draw.io.app').exists() else ROOT/'tmp/diagram-tools/draw.io.app/Contents/MacOS/draw.io')))
CHROME=os.environ.get('CHROME','/Applications/Google Chrome.app/Contents/MacOS/Google Chrome')
FONTS=Path(subprocess.check_output(['kpsewhich','TeXGyreTermesX-Regular.otf'],text=True).strip()).parent
OUT=ROOT/'assets/generated'

def export(name):
 svg=TMP/(name+'.svg')
 subprocess.run([str(DRAWIO),'-x','-f','svg','--svg-theme','light','--embed-svg-fonts','false','-o',str(svg),str(ROOT/f'assets/drawio/poster/{name}.drawio')],check=True,stdout=subprocess.DEVNULL)
 content=svg.read_text()
 content=re.sub(r'<\?xml[^>]*>','',content)
 content=re.sub(r'<!DOCTYPE[^>]*>','',content)
 size=re.search(r'viewBox="[^"]*?([\d.]+) ([\d.]+)"',content)
 # The SVG view box is always [0 0 width height].
 svgroot=E.fromstring(content)
 _,_,w,h=svgroot.attrib['viewBox'].split()
 css=''
 for face,weight,slant in [('Regular','400','normal'),('Italic','400','italic'),('Bold','700','normal')]:
  data=base64.b64encode((FONTS/f'TeXGyreTermesX-{face}.otf').read_bytes()).decode()
  css+=f'@font-face{{font-family:TeXGyreTermesX;src:url(data:font/otf;base64,{data});font-weight:{weight};font-style:{slant};}}'
 css+='*{font-family:TeXGyreTermesX !important;} html,body{margin:0;padding:0;} '
 css+=f'@page{{size:{w}px {h}px;margin:0;}}'
 html=TMP/(name+'.html');html.write_text('<!doctype html><html><head><meta charset="utf-8"><style>'+css+'</style></head><body>'+content+'</body></html>')
 subprocess.run([CHROME,'--headless','--disable-gpu','--no-pdf-header-footer','--no-margins','--run-all-compositor-stages-before-draw','--virtual-time-budget=4000',f'--user-data-dir={TMP/"chrome-profile"}',f'--print-to-pdf={OUT/(name+".pdf")}',html.as_uri()],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
 print('Exported',name,flush=True)

# Optional names allow a label-only change to re-export just the affected diagram.
for name in sys.argv[1:] or ['extractor','ensembling']:
 if name not in ['extractor','ensembling']:raise ValueError('Unknown diagram: '+name)
 export(name)
