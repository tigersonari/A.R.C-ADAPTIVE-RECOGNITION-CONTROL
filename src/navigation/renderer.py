"""Visualizador final do A.R.C. NAV: 16 slides reais + lembretes privados.

A imagem destinada à projeção NUNCA inclui notas, webcam ou controles.
Esta separação evita que o roteiro seja mostrado involuntariamente ao público.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps
import cv2
import numpy as np
from recognition.gestures import ROTULOS, DESCONHECIDO

LARGURA, ALTURA = 1280, 720
FUNDO = '#080d18'
SURFACE = '#121a29'
PANEL = '#172236'
BORDA = '#31445c'
TEXTO = '#f5f4f8'
SUAVE = '#b7c3d0'
SUTIL = '#8193a9'
ROXO = '#e45ab4'
CIANO = '#52dfe9'
VERDE = '#65e2bd'
SALMAO = '#ffaf9a'

FONT_PATHS = [
 ('C:/Windows/Fonts/seguisb.ttf','C:/Windows/Fonts/segoeui.ttf'),
 ('C:/Windows/Fonts/arialbd.ttf','C:/Windows/Fonts/arial.ttf'),
 ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
]

@lru_cache(maxsize=80)
def fonte(size, bold=False):
    for x,y in FONT_PATHS:
        f = x if bold else y
        if Path(f).exists():
            return ImageFont.truetype(f,size)
    return ImageFont.load_default()


def wrap(draw,text,size,width,max_lines=7,bold=False):
    f=fonte(size,bold)
    out=[]
    for para in str(text).splitlines():
        curr=''
        for word in para.split():
            proposed=word if not curr else curr+' '+word
            if draw.textlength(proposed,font=f)<=width: curr=proposed
            else:
                if curr:out.append(curr)
                curr=word
        if curr:out.append(curr)
    if len(out)>max_lines:
        out=out[:max_lines]
        last=out[-1]
        while last and draw.textlength(last+'…',font=f)>width:
            last=last[:-1]
        out[-1]=last+'…'
    return out


def texto(draw,content,x,y,width,size=15,color=TEXTO,max_lines=8,line_spacing=1.27,bold=False):
    for i,line in enumerate(wrap(draw,content,size,width,max_lines,bold)):
        draw.text((x,y+i*int(size*line_spacing)),line,font=fonte(size,bold),fill=color)


def painel(draw, box, fill=SURFACE, outline=BORDA, radius=15):
    draw.rounded_rectangle(box,radius=radius,fill=fill,outline=outline,width=1)


@lru_cache(maxsize=45)
def _asset(path):
    return Image.open(path).convert('RGB').copy()


def imagem_ativa(controle):
    s=controle.estado
    p=controle.paginas[s.pagina]
    if s.imagem_em_foco and p.imagens_foco:
        idx=s.foco_indice%len(p.imagens_foco)
        return _asset(p.imagens_foco[idx]).copy(),True
    image=_asset(p.imagem).copy()
    if s.ampliado and not p.imagens_foco:
        # Zoom conservador (não altera o arquivo original) em slides só com texto.
        w,h=image.size
        fator=.84
        image=image.crop((int(w*(1-fator)/2),int(h*(1-fator)/2),
                          int(w*(1+fator)/2),int(h*(1+fator)/2)))
    return image,False


def encaixar(canvas, im, area, bg=FUNDO, padding=0):
    x1,y1,x2,y2=area
    iw=x2-x1-2*padding; ih=y2-y1-2*padding
    # Permite AMPLIAR a imagem real em foco, não apenas reduzi-la.
    scale=min(max(1,iw)/im.width,max(1,ih)/im.height)
    im=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),Image.Resampling.LANCZOS)
    x=x1+(x2-x1-im.width)//2
    y=y1+(y2-y1-im.height)//2
    canvas.paste(im,(x,y))
    return x,y,x+im.width,y+im.height


def preview_camera(canvas, d, frame, area, demonstracao):
    x1,y1,x2,y2=area
    d.rounded_rectangle(area,radius=10,fill='#07121f',outline='#3d5570')
    if isinstance(frame,np.ndarray) and frame.ndim==3:
        rgb=cv2.cvtColor(frame,cv2.COLOR_BGR2RGB)
        im=Image.fromarray(rgb)
        encaixar(canvas,im,(x1+4,y1+4,x2-4,y2-4))
    else:
        d.text((x1+25,(y1+y2)//2-8),
               'DEMONSTRAÇÃO SEM WEBCAM' if demonstracao else 'CÂMERA SEM IMAGEM',
               font=fonte(12,True),fill=SUTIL)


def renderizar_projecao(controle,largura=1600,altura=900):
    """Somente o slide/imagem em foco. Sem webcam, rótulos ou lembretes."""
    canvas=Image.new('RGB',(largura,altura),'#090d16')
    img, foco=imagem_ativa(controle)
    # Imagem de evidência em destaque, centralizada com margem discreta.
    pad=30 if foco else 0
    encaixar(canvas,img,(0,0,largura,altura),padding=pad)
    return cv2.cvtColor(np.array(canvas),cv2.COLOR_RGB2BGR)


def desenhar_interface(controle,frame_camera=None,candidato=DESCONHECIDO,
                       estavel=None,fps=0,demonstracao=True):
    s=controle.estado
    pg=controle.paginas[s.pagina]
    canvas=Image.new('RGB',(LARGURA,ALTURA),FUNDO)
    d=ImageDraw.Draw(canvas)
    # Cabeçalho de apresentador. Os espectadores verão a janela de projeção separada.
    d.rounded_rectangle((26,22,34,67),radius=4,fill=ROXO)
    d.text((49,27),'A.R.C.',font=fonte(27,True),fill=TEXTO)
    d.text((160,32),'NAV',font=fonte(19,True),fill=CIANO)
    d.text((238,35),'APRESENTAÇÃO FINAL · 16 SLIDES',font=fonte(12,True),fill=SUAVE)
    d.text((734,37),f'{s.pagina+1:02d} / {len(controle.paginas):02d}',font=fonte(18,True),fill=TEXTO)
    color=VERDE if s.ativo else SALMAO
    d.ellipse((996,40,1008,52),fill=color)
    d.text((1016,37),'ATIVO' if s.ativo else 'BLOQUEADO',font=fonte(13,True),fill=color)
    d.line((24,82,1256,82),fill='#2c3549',width=2)

    if s.foco:
        viewport=(24,102,1256,653)
        painel(d,viewport,fill='#0c1020',outline='#344057',radius=11)
        area=(41,107,1239,640)
    else:
        viewport=(24,102,898,653)
        painel(d,viewport,fill='#0c1020',outline='#344057',radius=11)
        area=(30,112,892,624)
    im,is_image=imagem_ativa(controle)
    placed=encaixar(canvas,im,area,padding=5 if is_image else 1)
    if is_image:
        d.rounded_rectangle((placed[0]-2,placed[1]-2,placed[2]+2,placed[3]+2),radius=4,outline=CIANO,width=2)
        if len(pg.imagens_foco)>1:
            d.text((44,628),f'IMAGEM {s.foco_indice+1}/{len(pg.imagens_foco)}  ·  C: próxima imagem  ·  PINÇA: fechar',font=fonte(12,True),fill=CIANO)
        else:
            d.text((44,628),'IMAGEM EM DESTAQUE  ·  PINÇA: fechar',font=fonte(12,True),fill=CIANO)
    if not s.foco:
        # Webcam.
        painel(d,(914,102,1256,317))
        d.text((930,116),'WEBCAM / LANDMARKS',font=fonte(13,True),fill=CIANO)
        d.text((1192,117),f'{fps:.0f} FPS',font=fonte(10),fill=SUTIL)
        preview_camera(canvas,d,frame_camera,(930,142,1240,299),demonstracao)
        # Classificação de gesto.
        painel(d,(914,329,1256,422))
        d.text((930,341),'GESTO RECONHECIDO',font=fonte(12,True),fill=SUTIL)
        name=ROTULOS.get(estavel,'AGUARDANDO') if estavel else 'AGUARDANDO'
        d.text((930,365),name,font=fonte(19,True),fill=CIANO if estavel else SUAVE)
        candidato_str=ROTULOS.get(candidato,'NÃO CLASSIFICADO')
        texto(d,'Candidato: '+candidato_str,930,396,290,11,SUTIL,1)
        # Lembretes privados no painel do apresentador.\n
        painel(d,(914,434,1256,652),outline='#46506a')
        label='NOTAS DA APRESENTAÇÃO' if s.notas else 'LEMBRETES PARA FALAR'
        d.text((930,447),label,font=fonte(13,True),fill=ROXO)
        d.text((1192,447),f'~{pg.tempo_segundos}s',font=fonte(11),fill=SUTIL)
        if s.notas:
            texto(d,pg.nota,930,478,301,12,TEXTO,max_lines=10,line_spacing=1.24)
        else:
            yy=477
            for cue in pg.lembretes[:3]:
                d.ellipse((931,yy+6,937,yy+12),fill=CIANO)
                wrapped=wrap(d,cue,12,285,3)
                for j,line in enumerate(wrapped):
                    d.text((945,yy+j*16),line,font=fonte(12),fill=TEXTO)
                yy+=max(33,len(wrapped)*16+15)
    else:
        d.text((1117,627),'MODO FOCO',font=fonte(12,True),fill=CIANO)

    d.text((28,668),'ÚLTIMA AÇÃO',font=fonte(10,True),fill=SUTIL)
    texto(d,s.ultima_acao,135,664,450,13,VERDE if s.ativo else SALMAO,max_lines=1)
    d.text((625,661),'O/F controle  ·  1/2 páginas  ·  3 foco  ·  P pinça  ·  T notas',font=fonte(10),fill=SUAVE)
    d.text((856,690),'E projetar  ·  G tela cheia  ·  S captura  ·  L log  ·  Q sair',font=fonte(9),fill=SUTIL)
    return cv2.cvtColor(np.asarray(canvas,dtype=np.uint8),cv2.COLOR_RGB2BGR)
