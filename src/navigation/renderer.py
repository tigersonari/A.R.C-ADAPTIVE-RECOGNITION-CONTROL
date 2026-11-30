"""Interface autoral do A.R.C. NAV (Desafio 13) renderizada em OpenCV/Pillow.

Tamanho logico fixo 1280 x 720: evita sobreposicao de texto ao redimensionar
uma janela OpenCV. Interface independente do reconhecimento e da webcam.
"""
from pathlib import Path
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont, ImageOps
import cv2
import numpy as np
from recognition.gestures import ROTULOS, DESCONHECIDO
from .content import PAGINAS

LARGURA = 1280
ALTURA = 720

FUNDO = '#09111b'
CAMADA = '#111f2e'
CAMADA_2 = '#142536'
BORDA = '#274053'
TEXTO = '#f0f5f7'
SUAVE = '#a6b8c8'
CLARO = '#6e879c'
DESTAQUE = '#53e2c2'
CORAL = '#ff9d82'

FONTES = [
    ('C:/Windows/Fonts/seguisb.ttf', 'C:/Windows/Fonts/segoeui.ttf'),
    ('C:/Windows/Fonts/arialbd.ttf', 'C:/Windows/Fonts/arial.ttf'),
    ('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf', '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'),
]


@lru_cache(maxsize=96)
def fonte(tamanho, negrito=False):
    for par in FONTES:
        caminho = par[0] if negrito else par[1]
        if Path(caminho).exists():
            return ImageFont.truetype(caminho, tamanho)
    return ImageFont.load_default()


def texto_limitado(draw, texto, tamanho, largura, max_linhas, negrito=False):
    """Quebra em linhas por largura real; evita ultrapassar paineis."""
    ft = fonte(tamanho, negrito)
    linhas = []
    atual = ''
    for palavra in texto.split():
        proxima = palavra if not atual else atual + ' ' + palavra
        if draw.textlength(proxima, font=ft) <= largura:
            atual = proxima
        else:
            if atual:
                linhas.append(atual)
            atual = palavra
    if atual:
        linhas.append(atual)
    if len(linhas) > max_linhas:
        linhas = linhas[:max_linhas]
        ultima = linhas[-1]
        while ultima and draw.textlength(ultima + '…', font=ft) > largura:
            ultima = ultima[:-1]
        linhas[-1] = ultima.rstrip() + '…'
    return linhas


def linhas(draw, texto, pos, tamanho, cor, largura, max_linhas=3, intervalo=1.35, negrito=False):
    x, y = pos
    f = fonte(tamanho, negrito)
    for i, l in enumerate(texto_limitado(draw, texto, tamanho, largura, max_linhas, negrito)):
        draw.text((x, y + i * int(tamanho*intervalo)), l, fill=cor, font=f)


def rotulo(draw, texto, x, y, cor=DESTAQUE, tam=12):
    draw.text((x,y),texto,fill=cor,font=fonte(tam,True))


def painel(draw, area, preenchimento=CAMADA, contorno=BORDA, raio=18):
    draw.rounded_rectangle(area, radius=raio, fill=preenchimento, outline=contorno, width=1)


def preview_camera(canvas, draw, quadro, rect, demonstracao):
    x1,y1,x2,y2=rect
    draw.rounded_rectangle(rect, radius=13, fill='#091621', outline='#385166', width=1)
    if quadro is not None:
        if isinstance(quadro, np.ndarray) and quadro.ndim == 3:
            rgb = cv2.cvtColor(quadro, cv2.COLOR_BGR2RGB)
            img = Image.fromarray(rgb)
            img.thumbnail((x2-x1-12,y2-y1-12), Image.Resampling.LANCZOS)
            px = x1 + (x2-x1-img.width)//2
            py = y1 + (y2-y1-img.height)//2
            canvas.paste(img, (px,py))
    elif demonstracao:
        # Placeholder declaradamente ilustrativo, sem fingir dados de camera.
        cx,cy=(x1+x2)//2,(y1+y2)//2
        draw.ellipse((cx-38,cy-38,cx+38,cy+38),outline='#244d5e',width=2)
        draw.ellipse((cx-19,cy-19,cx+19,cy+19),outline=DESTAQUE,width=2)
        draw.line((cx-57,cy,cx+57,cy),fill='#214556',width=1)
        draw.line((cx,cy-57,cx,cy+57),fill='#214556',width=1)
        draw.ellipse((cx-4,cy-4,cx+4,cy+4),fill=CORAL)
        rotulo(draw,'CÂMERA DESLIGADA — TESTE DE INTERFACE', x1+14, y2-26, SUAVE, 10)


def desenhar_interface(controle, frame_camera=None, candidato=DESCONHECIDO,
                       estavel=None, fps=0, demonstracao=True):
    """Retorna frame BGR pronto para cv2.imshow; nao altera nenhum estado."""
    estado=controle.estado
    pagina=controle.paginas[estado.pagina]
    img = Image.new('RGB', (LARGURA, ALTURA), FUNDO)
    d = ImageDraw.Draw(img)
    # marca editorial discreta e linha de separacao
    d.rounded_rectangle((28,26,37,68),radius=4,fill=DESTAQUE)
    d.text((52,26),'A.R.C.',fill=TEXTO,font=fonte(29,True))
    d.text((165,33),'NAV',fill=DESTAQUE,font=fonte(20,True))
    d.text((236,38),'INTERFACE DE NAVEGAÇÃO GESTUAL',fill=SUAVE,font=fonte(12))
    d.line((28,85,1250,85),fill='#263e50',width=1)
    estado_cor=DESTAQUE if estado.ativo else CORAL
    status='CONTROLES ATIVOS' if estado.ativo else 'CONTROLES BLOQUEADOS'
    d.ellipse((1032,44,1042,54),fill=estado_cor)
    d.text((1052,40),status,fill=estado_cor,font=fonte(13,True))

    if estado.foco:
        x1,y1,x2,y2=28,105,1250,650
        margem=66
        largura_texto=1115
    else:
        x1,y1,x2,y2=28,105,863,650
        margem=42
        largura_texto=750
    painel(d,(x1,y1,x2,y2),CAMADA,'#294559',18)
    d.rectangle((x1,y1+24,x1+5,y2-24),fill=DESTAQUE)
    rotulo(d,pagina.secao, x1+margem,y1+32)
    d.text((x2-120,y1+31), f'{estado.pagina+1:02d} / {len(controle.paginas):02d}',fill=SUAVE,font=fonte(15,True))
    d.line((x1+margem,y1+69,x2-margem,y1+69),fill='#294356',width=1)
    title_size=54 if estado.ampliado else 47
    titulos=texto_limitado(d,pagina.titulo,title_size, largura_texto,2,True)
    for i,txt in enumerate(titulos):
        d.text((x1+margem,y1+104+i*(title_size+14)),txt,fill=TEXTO,font=fonte(title_size,True))
    y_resumo=y1+110+len(titulos)*(title_size+14)+9
    corpo=23 if estado.ampliado else 20
    linhas(d,pagina.resumo,(x1+margem,y_resumo),corpo,SUAVE,largura_texto,2,1.5)
    y_topicos=max(y_resumo+85,y1+301)
    bullet=18 if estado.ampliado else 17
    max_topicos=2 if estado.notas else 3
    for i,top in enumerate(pagina.topicos[:max_topicos]):
        yy=y_topicos + i*51
        d.ellipse((x1+margem, yy+7,x1+margem+7,yy+14),fill=CORAL)
        linhas(d,top,(x1+margem+22,yy),bullet,TEXTO,largura_texto-35,2,1.25)
    if estado.notas:
        ny=y2-136
        d.rounded_rectangle((x1+margem,ny,x2-margem,y2-26),radius=10,fill='#203344',outline='#446273')
        rotulo(d,'NOTAS DE APOIO · POLEGAR PARA OCULTAR',x1+margem+16,ny+11,CORAL,11)
        linhas(d,pagina.nota,(x1+margem+16,ny+37),14,TEXTO,largura_texto-35,3,1.3)
    else:
        d.line((x1+margem,y2-42,x2-margem,y2-42),fill='#294356',width=1)
        mensagens=[]
        if estado.foco: mensagens.append('MODO FOCO')
        if estado.ampliado: mensagens.append('LEITURA AMPLIADA')
        if not mensagens: mensagens.append('GESTOS RECONHECIDOS · COMANDOS LOCAIS')
        rotulo(d,'   /   '.join(mensagens), x1+margem,y2-31,SUAVE,10)

    if not estado.foco:
        painel(d,(886,105,1250,356),CAMADA,'#294559')
        rotulo(d,'CÂMERA / LANDMARKS',902,120,SUAVE,12)
        if not demonstracao:
            d.text((1167,121), f'{fps:.0f} FPS',fill=CLARO,font=fonte(11))
        preview_camera(img,d,frame_camera,(902,147,1234,340),demonstracao)
        painel(d,(886,371,1250,486),CAMADA,'#294559')
        rotulo(d,'RECONHECIMENTO',902,386,SUAVE,12)
        d.text((902,412),ROTULOS.get(estavel,'AGUARDANDO GESTO') if estavel else 'AGUARDANDO GESTO',
               fill=DESTAQUE if estavel else SUAVE,font=fonte(19,True))
        d.text((902,449),'Candidato: '+ROTULOS.get(candidato,'NÃO CLASSIFICADO'),
               fill=SUAVE,font=fonte(12))
        painel(d,(886,500,1250,650),CAMADA,'#294559')
        rotulo(d,'MAPA DE COMANDOS',902,516,SUAVE,12)
        comandos=[('ABERTA','ativar'),('FECHADA','bloquear'),('INDICADOR','avançar'),('V','voltar'),
                  ('TRÊS','modo foco'),('PINÇA','ampliar'),('POLEGAR','notas')]
        for i,(g,a) in enumerate(comandos):
            coluna=i//4
            linha=i%4
            xx=902+coluna*168
            yy=541+linha*26
            d.ellipse((xx,yy+5,xx+6,yy+11),fill=DESTAQUE if i<2 else CORAL)
            d.text((xx+13,yy),g,fill=TEXTO,font=fonte(12,True))
            d.text((xx+89,yy+2),a,fill=SUAVE,font=fonte(10))
    else:
        # Foco: nao competimos com o conteudo; apenas o gesto confirmado permanece visivel.
        rotulo(d,'MODO FOCO',1000,126,DESTAQUE,12)
        d.text((1000,150),ROTULOS.get(estavel,'') if estavel else 'SEM COMANDO',
               fill=SUAVE,font=fonte(12))

    # Linha de feedback e atalhos SEM sobrepor a area de leitura.
    d.text((30,666), 'ÚLTIMA AÇÃO',fill=CLARO,font=fonte(10,True))
    ultima=estado.ultima_acao
    f=fonte(13)
    while d.textlength(ultima,font=f)>565:
        ultima=ultima[:-2]+'…'
    d.text((132,660),ultima,fill=DESTAQUE if estado.ativo else CORAL,font=f)
    d.text((775,663),'O/F: controles   1/2: páginas   3: foco   P: ampliar   T: notas',
           fill=SUAVE,font=fonte(11))
    d.text((1110,690),'S: captura  •  L: log  •  Q: sair',fill=CLARO,font=fonte(10))
    rgb=np.asarray(img,dtype=np.uint8)
    return cv2.cvtColor(rgb,cv2.COLOR_RGB2BGR)
