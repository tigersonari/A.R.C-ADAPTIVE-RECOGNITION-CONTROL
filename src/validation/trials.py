"""Protocolo D14: resultados SOMENTE a partir de tentativas reais informadas.

Nao gera acertos ficticios, nao converte simulacao de teclado em
medicao de reconhecimento por webcam.
"""
import csv
import unicodedata
from collections import Counter
from pathlib import Path

GESTOS = (
    ('MAO_ABERTA', 'ativar'),
    ('PUNHO_FECHADO', 'bloquear'),
    ('INDICADOR', 'avancar'),
    ('DOIS_DEDOS', 'voltar'),
    ('TRES_DEDOS', 'foco'),
    ('PINCA', 'imagem'),
    ('POLEGAR', 'notas'),
)
COLUNAS = (
    'tentativa', 'gesto_esperado', 'gesto_observado',
    'acao_esperada', 'acao_observada', 'origem', 'condicao',
    'fps_aproximado', 'observacoes',
)


def _limpo(valor):
    """Normaliza escrita sem mascarar a diferenca entre classes."""
    valor = unicodedata.normalize('NFKD', str(valor or '').strip().upper())
    norm = ''.join(ch for ch in valor if not unicodedata.combining(ch)).replace(' ', '_')
    return {'DOIS_DEDOS_(V)':'DOIS_DEDOS','DOIS_DEDOS_V':'DOIS_DEDOS',
            'TRES_DEDOS_(3)':'TRES_DEDOS','MAO_ABERTA_(5)':'MAO_ABERTA'}.get(norm,norm)


def gerar_modelo(caminho, tentativas_por_gesto=5):
    """Gera 35 linhas SEM resultado preenchido; exige execução na webcam."""
    if not 1 <= tentativas_por_gesto <= 100:
        raise ValueError('Quantidade de tentativas por gesto deve estar entre 1 e 100.')
    caminho = Path(caminho)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    if caminho.exists():
        raise FileExistsError(f'Registro ja existe, nao vou sobrescrever: {caminho}')
    with caminho.open('w', encoding='utf-8-sig', newline='') as arquivo:
        writer = csv.DictWriter(arquivo, fieldnames=COLUNAS, delimiter=';')
        writer.writeheader()
        n = 0
        for gesto, acao in GESTOS:
            for _ in range(tentativas_por_gesto):
                n += 1
                writer.writerow({'tentativa':f'T{n:02d}', 'gesto_esperado':gesto,
                                 'acao_esperada':acao})
    return caminho


def avaliar(caminho):
    """Mede apenas registros informados: o denominador mostra a cobertura."""
    with Path(caminho).open('r', encoding='utf-8-sig', newline='') as arquivo:
        reader = csv.DictReader(arquivo, delimiter=';')
        if not reader.fieldnames or not set(COLUNAS).issubset(reader.fieldnames):
            raise ValueError('CSV incompleto: confira as colunas do modelo D14.')
        linhas = list(reader)
    if not linhas:
        raise ValueError('CSV sem linhas de tentativa.')
    ids = [r['tentativa'].strip() for r in linhas]
    if len(ids) != len(set(ids)) or any(not id_ for id_ in ids):
        raise ValueError('Cada tentativa deve ter um identificador unico.')
    validos = {g for g,_ in GESTOS}
    acoes = dict(GESTOS)
    por_gesto = {}
    for g,_ in GESTOS:
        por_gesto[g] = {'planejadas':0,'webcam_registradas':0,'acertos':0,'erros':0}
    observadas = 0; webcam = 0; acertos = 0; acoes_registradas=0; acoes_ok=0
    teclado = 0; ambiguas = 0; confusoes = Counter()
    for r in linhas:
        esperado = _limpo(r['gesto_esperado'])
        if esperado not in validos:
            raise ValueError(f'Gesto esperado desconhecido em {r["tentativa"]}: {esperado}')
        if _limpo(r['acao_esperada']).lower() != acoes[esperado]:
            raise ValueError(f'Acao esperada nao corresponde ao gesto em {r["tentativa"]}.')
        por_gesto[esperado]['planejadas'] += 1
        visto = _limpo(r['gesto_observado'])
        origem = _limpo(r['origem'])
        if visto:
            observadas += 1
            if origem not in ('WEBCAM','TECLADO','DEMO'):
                ambiguas += 1  # preenchido mas sem origem conhecida: excluir dos resultados reais
            elif origem in ('TECLADO','DEMO'):
                teclado += 1
            else:
                webcam += 1
                por_gesto[esperado]['webcam_registradas'] += 1
                if visto == esperado:
                    acertos += 1
                    por_gesto[esperado]['acertos'] += 1
                else:
                    por_gesto[esperado]['erros'] += 1
                    confusoes[f'{esperado} -> {visto}'] += 1
        acao_observada = _limpo(r['acao_observada']).lower()
        if acao_observada and origem == 'WEBCAM' and visto:
            acoes_registradas += 1
            if acao_observada == acoes[esperado]:
                acoes_ok += 1
    return {
        'protocolo':'A.R.C. NAV — Desafio 14',
        'planejadas':len(linhas), 'com_gesto_observado':observadas,
        'webcam_validas':webcam, 'somente_teclado_ou_demo':teclado,
        'origem_nao_informada_ou_invalida':ambiguas,
        'acertos_reconhecimento':acertos, 'erros_reconhecimento':webcam-acertos,
        'taxa_acerto_webcam':round(100*acertos/webcam,2) if webcam else None,
        'acoes_avaliadas_webcam':acoes_registradas,'acoes_corretas_webcam':acoes_ok,
        'taxa_acao_webcam':round(100*acoes_ok/acoes_registradas,2) if acoes_registradas else None,
        'por_gesto':por_gesto, 'confusoes':dict(sorted(confusoes.items())),
        'aviso':('RESULTADOS PARCIAIS: nao generalizar porcentagens para outras pessoas/condicoes.'
                 if webcam < len(linhas) else
                 'AMOSTRA DE UMA SESSAO: nao e estimativa generalizavel de precisao.'),
    }
