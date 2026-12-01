"""Logica do Desafio 13: gestos estaveis viram eventos de interface.

Nao depende de camera, OpenCV ou MediaPipe. Somente modifica o visualizador
local e seus estados, nao envia teclas ao sistema operacional.
"""
from dataclasses import dataclass
from recognition.gestures import (
    MAO_ABERTA, PUNHO_FECHADO, INDICADOR, DOIS_DEDOS,
    TRES_DEDOS, PINCA, POLEGAR, GESTOS,
)
from .content import PAGINAS

ACOES = {
    MAO_ABERTA: 'Ativar controles',
    PUNHO_FECHADO: 'Bloquear controles',
    INDICADOR: 'Próxima página',
    DOIS_DEDOS: 'Página anterior',
    TRES_DEDOS: 'Alternar modo foco',
    PINCA: 'Abrir / fechar imagem ou ampliar slide',
    POLEGAR: 'Mostrar / ocultar notas',
}


@dataclass
class EstadoNav:
    pagina: int = 0
    ativo: bool = False
    foco: bool = False
    ampliado: bool = False
    imagem_em_foco: bool = False
    foco_indice: int = 0
    notas: bool = False
    mensagem: str = 'Mostre a mão aberta para ativar os comandos.'
    ultima_acao: str = 'Nenhuma ação executada'
    total_acoes: int = 0


class ControleNav:
    """Valida comandos e aplica transicoes sobre um estado isolado.

    O mecanismo de seguranca foi mantido deliberadamente simples:
    * necessita do gesto *estavel* vindo do reconhecedor do D12;
    * um mesmo gesto mantido dispara uma unica vez;
    * para repetir a mesma pose, exige janela neutra >= liberar_ms;
    * aplica intervalo minimo entre comandos para reduzir repeticoes.

    Transicoes entre gestos distintos sao permitidas depois do cooldown,
    porem cada classe exige estabilidade no classificador do D12.
    """
    def __init__(self, paginas=PAGINAS, intervalo_ms=650, liberar_ms=300):
        if not paginas or intervalo_ms < 0 or liberar_ms < 0:
            raise ValueError('Parâmetros de navegação inválidos.')
        self.paginas = tuple(paginas)
        self.estado = EstadoNav()
        self.intervalo_ms = intervalo_ms
        self.liberar_ms = liberar_ms
        self._ultimo_gesto = None
        self._ultima_execucao_ms = None
        self._neutro_desde_ms = None
        self._ultimo_tempo_recebido = None
        self.historico = []

    def aplicar(self, gesto, origem='direto', tempo_ms=None):
        """Aplica a ação, devolvendo mensagem; não altera a webcam."""
        if gesto not in GESTOS:
            return None
        s = self.estado
        if gesto == MAO_ABERTA:
            if s.ativo:
                s.mensagem = 'Controles já estavam ativos.'
                return None
            s.ativo = True
            msg = 'Controles ativados.'
        elif gesto == PUNHO_FECHADO:
            if not s.ativo:
                s.mensagem = 'Controles já estavam bloqueados.'
                return None
            s.ativo = False
            msg = 'Controles bloqueados.'
        elif not s.ativo:
            s.mensagem = 'Comando ignorado: faça mão aberta para ativar.'
            return None
        elif gesto == INDICADOR:
            if s.pagina >= len(self.paginas) - 1:
                s.mensagem = 'Você já está na última página.'
                return None
            s.pagina += 1
            s.ampliado = False
            s.imagem_em_foco = False
            s.foco_indice = 0
            msg = f'Avançou para a página {s.pagina + 1}.'
        elif gesto == DOIS_DEDOS:
            if s.pagina <= 0:
                s.mensagem = 'Você já está na primeira página.'
                return None
            s.pagina -= 1
            s.ampliado = False
            s.imagem_em_foco = False
            s.foco_indice = 0
            msg = f'Retornou para a página {s.pagina + 1}.'
        elif gesto == TRES_DEDOS:
            s.foco = not s.foco
            msg = 'Modo foco ativado.' if s.foco else 'Modo foco desativado.'
        elif gesto == PINCA:
            s.ampliado = not s.ampliado
            tem_imagem = bool(self.paginas[s.pagina].imagens_foco)
            s.imagem_em_foco = tem_imagem and s.ampliado
            s.foco_indice = 0 if not s.ampliado else s.foco_indice
            msg = ('Imagem em destaque.' if s.imagem_em_foco else
                   'Imagem fechada.' if tem_imagem else
                   'Slide ampliado.' if s.ampliado else 'Ampliação desativada.')
        elif gesto == POLEGAR:
            s.notas = not s.notas
            msg = 'Notas de apoio exibidas.' if s.notas else 'Notas de apoio ocultadas.'
        else:
            return None
        s.mensagem = msg
        s.ultima_acao = msg
        s.total_acoes += 1
        self.historico.append({'gesto': gesto, 'acao': msg, 'pagina': s.pagina + 1,
                               'origem': origem, 'tempo_ms': tempo_ms})
        return msg

    def receber(self, confirmado, candidato, tempo_ms):
        """Recebe saida do D12. None significa ausência de acionamento.

        Um período neutro suficientemente longo rearma a mesma classe. Quando
        há reconhecimento estavel de uma nova classe, ela pode executar após
        o intervalo de segurança, sem exigir retirar a mão da câmera.
        """
        if tempo_ms < 0:
            raise ValueError('Tempo inválido.')
        if self._ultimo_tempo_recebido is not None and tempo_ms < self._ultimo_tempo_recebido:
            raise ValueError('Timestamp regrediu no controlador NAV.')
        self._ultimo_tempo_recebido = tempo_ms
        if candidato not in GESTOS:
            if self._neutro_desde_ms is None:
                self._neutro_desde_ms = tempo_ms
            elif tempo_ms - self._neutro_desde_ms >= self.liberar_ms:
                self._ultimo_gesto = None
        else:
            self._neutro_desde_ms = None
        if confirmado not in GESTOS:
            return None
        if confirmado == self._ultimo_gesto:
            return None
        if (self._ultima_execucao_ms is not None
                and tempo_ms - self._ultima_execucao_ms < self.intervalo_ms):
            return None
        self._ultimo_gesto = confirmado
        self._ultima_execucao_ms = tempo_ms
        return self.aplicar(confirmado, origem='webcam', tempo_ms=tempo_ms)

    def proxima_imagem(self):
        """Troca manualmente de imagem em um slide com várias fotos (tecla C)."""
        pg=self.paginas[self.estado.pagina]
        if not self.estado.imagem_em_foco or len(pg.imagens_foco)<2:
            return None
        self.estado.foco_indice=(self.estado.foco_indice+1)%len(pg.imagens_foco)
        msg=f'Imagem {self.estado.foco_indice+1} de {len(pg.imagens_foco)} em destaque.'
        self.estado.mensagem=msg
        self.estado.ultima_acao=msg
        return msg

    def comando_teclado(self, tecla):
        """Modo de demonstracao sem webcam, equivalente ao mapeamento gestual."""
        mapa = {
            'o': MAO_ABERTA, 'f': PUNHO_FECHADO,
            '1': INDICADOR, '2': DOIS_DEDOS,
            '3': TRES_DEDOS, 'p': PINCA, 't': POLEGAR,
        }
        gesto = mapa.get(str(tecla).lower())
        return (gesto, self.aplicar(gesto, origem='teclado')) if gesto else (None, None)

    def reiniciar_temporal(self):
        self._ultimo_tempo_recebido = None
        self._ultimo_gesto = None
        self._ultima_execucao_ms = None
        self._neutro_desde_ms = None
