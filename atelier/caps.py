import sys,re,html,os
from PIL import Image
f=sys.argv[1]; d=os.path.dirname(f)
t=open(f,encoding='utf-8',errors='ignore').read()
for m in re.finditer(r'<img[^>]*src="([^"]+)"[^>]*>',t):
    src=m.group(1); after=t[m.end():m.end()+500]
    alt=re.search(r'alt="([^"]*)"',m.group(0)); alt=alt.group(1) if alt else ''
    cap=re.sub(r'<[^>]+>',' ',after); cap=html.unescape(re.sub(r'\s+',' ',cap)).strip()[:110]
    p=os.path.join(d,src)
    try: sz=Image.open(p).size
    except Exception: sz=None
    if sz and max(sz)<200: continue
    print(src, sz, '|', alt[:60], '|', cap)
