"""Conteúdo final do A.R.C. NAV carregado de um pacote local de 16 slides.

Os slides são imagens exportadas do PowerPoint original. Os lembretes e notas
são guardados como metadados, não inseridos nas imagens de projeção.
"""
from dataclasses import dataclass
from pathlib import Path
import json

PROJECT_ROOT = Path(__file__).resolve().parents[2]
MANIFESTO = PROJECT_ROOT / 'assets' / 'apresentacao' / 'manifesto.json'


@dataclass(frozen=True)
class Pagina:
    secao: str
    titulo: str
    resumo: str
    topicos: tuple[str, ...]
    nota: str
    imagem: str = ''
    imagens_foco: tuple[str, ...] = ()
    lembretes: tuple[str, ...] = ()
    tempo_segundos: int = 55
    rotulo_foco: str = ''


def carregar_apresentacao(manifesto=MANIFESTO):
    caminho = Path(manifesto)
    if not caminho.is_file():
        raise FileNotFoundError(f'Apresentação final não encontrada: {caminho}. Copie também a pasta assets/.')
    dados = json.loads(caminho.read_text(encoding='utf-8'))
    paginas=[]
    for item in dados['slides']:
        img = caminho.parents[2] / item['imagem']
        focos = tuple(str(caminho.parents[2] / f) for f in item.get('imagens_foco',()))
        if not img.is_file():
            raise FileNotFoundError(f'Imagem do slide {item["numero"]} ausente: {img}')
        for foco in focos:
            if not Path(foco).is_file():
                raise FileNotFoundError(f'Imagem destacável do slide {item["numero"]} ausente: {foco}')
        if not item.get('nota') or len(item.get('lembretes', ())) != 3:
            raise ValueError(f'Slide {item["numero"]}: notas ou lembretes incompletos.')
        paginas.append(Pagina(
            secao=item['secao'], titulo=item['titulo'], resumo='',
            topicos=tuple(item.get('lembretes', ())), nota=item.get('nota',''),
            imagem=str(img), imagens_foco=focos, lembretes=tuple(item.get('lembretes', ())),
            tempo_segundos=item.get('tempo_segundos',55),rotulo_foco=item.get('rotulo_foco','')))
    if len(paginas)!=16:
        raise ValueError(f'Esperados 16 slides finais; encontrados {len(paginas)}.')
    return tuple(paginas)


PAGINAS = carregar_apresentacao()
