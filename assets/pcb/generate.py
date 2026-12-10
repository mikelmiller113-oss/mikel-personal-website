import zipfile,re,math
from PIL import Image,ImageDraw
import numpy as np
import json,base64
from pathlib import Path
P=Path(__file__).parent
photos=[r'C:\Users\13373\Documents\xwechat_files\wxid_5kcd2100o9dl29_b233\temp\RWTemp\2026-12\069aef252011cc327860e4e59335f07f\7ae1fd7ce4d1c669c5d2f76dd9c72991.jpg',r'C:\Users\13373\Documents\xwechat_files\wxid_5kcd2100o9dl29_b233\temp\RWTemp\2026-12\069aef252011cc327860e4e59335f07f\abed2c918ecf45ae9a100cb3856d6830.jpg']
quads=[[(560,625),(980,1167),(627,1455),(210,860)],[(530,604),(957,825),(635,1475),(205,1300)]]
for i,(fn,quad) in enumerate(zip(photos,quads)):
    # output corners map to the four photographed board corners
    width,height=(900,600) if i==0 else (600,900)
    out=[(0,0),(width,0),(width,height),(0,height)]; A=[]; B=[]
    for (x,y),(u,v) in zip(out,quad):
        A.extend([[x,y,1,0,0,0,-u*x,-u*y],[0,0,0,x,y,1,-v*x,-v*y]]); B.extend([u,v])
    coeff=np.linalg.solve(np.array(A),np.array(B))
    image=Image.open(fn).transform((width,height),Image.Transform.PERSPECTIVE,coeff,Image.Resampling.BICUBIC)
    if i==1: image=image.transpose(Image.Transpose.ROTATE_270)
    image.save(P/f'light-{i}.jpg',quality=92)

def draw_gerbers(zipfile_path,name):
    z=zipfile.ZipFile(zipfile_path)
    def content(suffix):
        n=next(n for n in z.namelist() if n.endswith(suffix))
        return z.read(n).decode('ascii',errors='ignore')
    outline=content('.GKO')
    xy=[(int(x)/1e5,int(y)/1e5) for x,y in re.findall(r'X(-?\d+)Y(-?\d+)',outline)]
    minx,maxx=min(x for x,y in xy),max(x for x,y in xy); miny,maxy=min(y for x,y in xy),max(y for x,y in xy)
    scale=1200/max(maxx-minx,maxy-miny); W=round((maxx-minx)*scale); H=round((maxy-miny)*scale)
    def coord(x,y): return ((x-minx)*scale,(maxy-y)*scale)
    for side,layers in [('front',['.GTL','.GTO']),('back',['.GBL','.GBO'])]:
        im=Image.new('RGB',(W,H),'#102c25' if name=='tree' else '#101c35'); d=ImageDraw.Draw(im)
        for layer in layers:
            data=content(layer); widths={int(k):float(v)*scale for k,v in re.findall(r'%ADD(\d+)C,([\d.]+)',data)}; aperture=10; last=None; color='#beaa73' if layer in ('.GTL','.GBL') else '#e9e6d5'
            for raw in data.split('*'):
                m=re.search(r'(?:G54)?D(\d+)',raw)
                if m and int(m.group(1))>=10: aperture=int(m.group(1))
                m=re.search(r'X(-?\d+)Y(-?\d+)(?:D0?([123]))?',raw)
                if not m: continue
                pt=coord(int(m.group(1))/1e5,int(m.group(2))/1e5); op=m.group(3); width=max(1,round(widths.get(aperture,1)))
                if op=='1' and last: d.line([last,pt],fill=color,width=width)
                if op=='3': d.ellipse((pt[0]-width/2,pt[1]-width/2,pt[0]+width/2,pt[1]+width/2),fill=color)
                last=pt
        im.save(P/f'{name}-{side}.png')
    print(name,W,H)
draw_gerbers(r'E:\项目\pcb\树影门票-NFC首件试制-Gerber.zip','tree')
draw_gerbers(r'E:\项目\pcb\工作室\TJCU_NTAG213_PCB_WITH_SWAN.zip','tjcu')
z=zipfile.ZipFile(r'E:\项目\pcb\树影门票-NFC首件试制-可编辑工程.zip')
for line in z.read('pcb/PCB2.epcb2').decode().splitlines():
    if '||' not in line: continue
    head,body=line.split('||',1)
    if json.loads(head).get('type')=='BLOB':
        obj=json.loads(body[:-1]); (P/('src-'+obj['filename'])).write_bytes(base64.b64decode(obj['content'].split(',')[1]))
# The colour artwork is embedded in the matching editable tree project.
for side,art in [('front','src-tree-clipped.png'),('back','src-tree-back-chip-clear.png')]:
    canvas=Image.new('RGBA',(1200,550),'#051b50')
    tree=Image.open(P/art).convert('RGBA').resize((900,550),Image.Resampling.LANCZOS)
    stub=Image.open(P/'src-ticket-stub.png').convert('RGBA').resize((300,550),Image.Resampling.LANCZOS)
    canvas.alpha_composite(stub,(0,0)); canvas.alpha_composite(tree,(300,0))
    canvas.convert('RGB').save(P/f'tree-{side}.png')
