"""Recortes auditáveis de PDFs oficiais com Poppler; não usa OCR nem redesenha figuras."""
import re, subprocess, math, xml.etree.ElementTree as ET
from pathlib import Path
from PIL import Image, ImageChops
NS={'x':'http://www.w3.org/1999/xhtml'}

def pages(pdf):
    raw=subprocess.check_output(['pdftotext','-bbox-layout',str(pdf),'-'])
    result=[]
    for p in ET.fromstring(raw).findall('.//x:page',NS):
        lines=[]
        for line in p.findall('.//x:line',NS):
            lines.append(dict(text=' '.join(w.text or '' for w in line),**{k:float(v) for k,v in line.attrib.items()}))
        result.append(dict(width=float(p.get('width')),height=float(p.get('height')),lines=lines))
    return result

def segments(start,end,layout):
    """Coordenadas em pontos, com cabeçalhos/rodapés fora do recorte."""
    first,y=start;last,stop=end
    for number in range(first,last+1):
        page=layout[number-1];top=y-3 if number==first else 70;bottom=stop-4 if number==last else 777
        if bottom-top>12:yield number,(24,max(70,top),page['width']-24,min(777,bottom))

def render(root,pdf,qid,label,regions,layout):
    out=root/'materiais/questoes'/qid;out.mkdir(parents=True,exist_ok=True);assets=[]
    for part,(page,box) in enumerate(regions,1):
        x,y,right,bottom=box;prefix=out/f'{label}-{part}'
        subprocess.run(['pdftoppm','-f',str(page),'-l',str(page),'-r','144','-x',str(math.floor(x*2)),'-y',str(math.floor(y*2)),'-W',str(math.ceil((right-x)*2)),'-H',str(math.ceil((bottom-y)*2)),'-singlefile','-png',str(pdf),str(prefix)],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
        png=prefix.with_suffix('.png');im=Image.open(png).convert('RGB');diff=ImageChops.difference(im,Image.new('RGB',im.size,'white')).convert('L').point(lambda n:255 if n>40 else 0);bounds=diff.getbbox()
        if not bounds:png.unlink();continue
        a,b,c,d=bounds;im=im.crop((max(0,a-10),max(0,b-10),min(im.width,c+10),min(im.height,d+10)));jpg=prefix.with_suffix('.jpg');im.save(jpg,quality=92);png.unlink()
        assets.append(dict(src='/'+str(jpg.relative_to(root)),page=page,box=[round(v,3) for v in box]))
    return assets

def option_anchors(q,layout):
    found=[]
    for number in q['pdfPages']:
        for line in layout[number-1]['lines']:
            if re.fullmatch(r'\([ABCDE]\)',line['text']) and line['xMin']<50 and 70<=line['yMin']<777:found.append((number,line['yMin'],line['text'][1]))
    # Nenhum recorte é atribuído se não houver exatamente A–E em ordem.
    return sorted(found) if ''.join(x[2] for x in sorted(found))=='ABCDE' else []

def upgrade(root,rows):
    cache={};report=[]
    for q in rows:
        if q['type']!='multiple':continue
        bad=[k for k,v in q['options'].items() if not re.sub(r'\s+','',v)]
        if not bad:continue
        pdf=root/q['pdf'].lstrip('/');layout=cache.setdefault(q['pdf'],pages(pdf));anchors=option_anchors(q,layout)
        if not anchors:
            q['requiresOriginal']=True;report.append(dict(id=q['id'],status='conferir no original',reason='alternativas vazias sem âncoras A–E inequívocas'));continue
        last=anchors[-1];following=[]
        for number in range(last[0],min(len(layout),q['pdfPages'][-1]+1)+1):
            for line in layout[number-1]['lines']:
                if line['text']==str(q['official_number']+1) and line['xMin']<50 and 70<=line['yMin']<777 and (number,line['yMin'])>(last[0],last[1]):following.append((number,line['yMin']))
        end=min(following) if following else (q['pdfPages'][-1],777)
        # No BB, a letra fica ao centro do diagrama, não acima dele.
        # Limites conferidos visualmente nas páginas 22–23 do caderno oficial.
        reviewed = {'A':[(22,(24,178,571,365))], 'B':[(22,(24,380,571,566))], 'C':[(22,(24,574,571,750))], 'D':[(23,(24,71,571,250))], 'E':[(23,(24,305,571,545))]} if q['id']=='bb2023-ti-67' else {'A':[(13,(24,230,571,510))], 'B':[(14,(24,71,571,355))], 'C':[(14,(24,366,571,645))], 'D':[(15,(24,71,571,269))], 'E':[(15,(24,270,571,454))]} if q['id']=='cnu2024-bloco2-39' else None
        if reviewed is None:
            q['requiresOriginal']=True;report.append(dict(id=q['id'],status='conferir no original',reason='diagrama novo requer limites visuais revisados'));continue
        images={}
        for i,(page,y,letter) in enumerate(anchors):
            stop=anchors[i+1][:2] if i<4 else end
            images[letter]=render(root,pdf,q['id'],'alternativa-'+letter,reviewed[letter] if reviewed else segments((page,y),stop,layout),layout)
            if not images[letter]:raise ValueError('Recorte vazio: '+q['id']+' '+letter)
        q['optionImages']=images;q['options']={k:'Diagrama da alternativa '+k+' no documento oficial.' for k in 'ABCDE'};q['requiresOriginal']=True
        q['visualReview']=dict(method='Recortes do PDF oficial por coordenadas conferidas visualmente, sem reconstrução',status='conferido visualmente no PDF oficial',version=1)
        report.append(dict(id=q['id'],status='alternativas gráficas extraídas',pages=q['pdfPages'],options={k:[x['page'] for x in v] for k,v in images.items()}))
    return report
