"""Desafio 12: classificador experimental das sete configuracoes do A.R.C. NAV.

A classificacao e heuristica e nao aciona comandos. D12 pode revisar o
vocabulário se as poses se confundirem nos testes reais. Os dados de entrada
ja foram calculados pelos modulos do D9/D10.
"""
import math

DESCONHECIDO = 'DESCONHECIDO'
SEM_MAO = 'SEM_MAO'
MAO_ABERTA = 'MAO_ABERTA'
PUNHO_FECHADO = 'PUNHO_FECHADO'
INDICADOR = 'INDICADOR'
DOIS_DEDOS = 'DOIS_DEDOS'
TRES_DEDOS = 'TRES_DEDOS'
PINCA = 'PINCA'
POLEGAR = 'POLEGAR'

GESTOS = (MAO_ABERTA, PUNHO_FECHADO, INDICADOR, DOIS_DEDOS,
          TRES_DEDOS, PINCA, POLEGAR)
ROTULOS = {
    MAO_ABERTA: 'MAO ABERTA', PUNHO_FECHADO: 'PUNHO FECHADO',
    INDICADOR: 'INDICADOR', DOIS_DEDOS: 'DOIS DEDOS (V)',
    TRES_DEDOS: 'TRES DEDOS', PINCA: 'PINCA', POLEGAR: 'POLEGAR',
    SEM_MAO: 'SEM MAO', DESCONHECIDO: 'NAO CLASSIFICADO'
}

# Limiar experimental da pinça em unidades da largura aparente da palma.
# Foram flexibilizadas condições que rejeitavam o contato real entre as pontas.
# NÃO são limites de precisão validada: precisam ser calibrados na webcam.
LIMIAR_PINCA = 0.42
DISTANCIA_PINCA_AO_PUNHO_MIN = 0.72
DISTANCIA_PONTA_A_BASE_IND_MIN = 0.22
DISTANCIA_PONTA_A_BASE_POL_MIN = 0.15


def _dist(a, b):
    return math.sqrt(sum((a[k] - b[k]) ** 2 for k in range(3)))


def diagnosticar_pinca(mao, caracteristicas):
    """Retorna (aceita, motivo, medidas) para calibrar a pinça na webcam.

    A proximidade das pontas é medida em XY: as estimativas de profundidade
    podem ser instáveis quando os dedos se encostam ou se ocultam. Exigimos
    que o encontro não ocorra perto da palma, para proteger o punho fechado.
    Não implementa comandos nem altera os demais gestos.
    """
    if mao is None or caracteristicas is None or len(getattr(mao, 'pontos', ())) != 21:
        return False, 'sem 21 landmarks', {}
    p = mao.pontos
    d = caracteristicas.distancia_polegar_indicador
    if not math.isfinite(d):
        return False, 'distancia invalida', {}
    contato = tuple((p[4][i] + p[8][i]) / 2 for i in range(3))
    medidas = {
        'pontas_xy': d,
        'contato_punho': _dist(contato, p[0]),
        'indicador_base': _dist(p[8], p[5]),
        'polegar_base': _dist(p[4], p[2]),
    }
    if d > LIMIAR_PINCA:
        return False, 'pontas afastadas', medidas
    if medidas['contato_punho'] < DISTANCIA_PINCA_AO_PUNHO_MIN:
        return False, 'contato perto da palma', medidas
    if medidas['indicador_base'] < DISTANCIA_PONTA_A_BASE_IND_MIN:
        return False, 'indicador perto da base', medidas
    if medidas['polegar_base'] < DISTANCIA_PONTA_A_BASE_POL_MIN:
        return False, 'polegar perto da base', medidas
    return True, 'contato distal validado', medidas


def eh_pinca(mao, caracteristicas):
    """Identifica pinça com prioridade, sem confundir punho fechado ideal."""
    return diagnosticar_pinca(mao, caracteristicas)[0]


def classificar_gesto(mao, caracteristicas):
    """Retorna UMA das sete classes ou DESCONHECIDO.

    A ordem evita coincidencias indesejadas. Nao usa significado da acao;
    o reconhecimento do D12 nao altera slides ou interfaces externas.
    """
    if caracteristicas is None:
        return SEM_MAO
    if eh_pinca(mao, caracteristicas):
        return PINCA
    e = caracteristicas.dedos_possivelmente_estendidos
    pol, ind, med, ane, min_ = (bool(e.get(d, False)) for d in
        ('polegar', 'indicador', 'medio', 'anelar', 'mindinho'))
    if pol and ind and med and ane and min_:
        return MAO_ABERTA
    if not (pol or ind or med or ane or min_):
        return PUNHO_FECHADO
    if ind and not (pol or med or ane or min_):
        return INDICADOR
    if ind and med and not (pol or ane or min_):
        return DOIS_DEDOS
    if ind and med and ane and not (pol or min_):
        return TRES_DEDOS
    if pol and not (ind or med or ane or min_):
        return POLEGAR
    return DESCONHECIDO
