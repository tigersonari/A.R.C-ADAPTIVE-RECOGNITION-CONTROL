"""Estabilidade da classificacao ao longo do tempo (Desafio 12)."""
from .gestures import GESTOS, DESCONHECIDO


class EstabilizadorGestos:
    """Exige um mesmo candidato em varios frames E por tempo minimo.

    Usa timestamps da webcam, e nao supoe FPS constante. Quando a deteccao
    some ou o candidato e desconhecido, limpa o estado imediatamente.
    Sem acionamento de comandos ou gatilhos nesta etapa.
    """
    def __init__(self, min_quadros=6, min_milisegundos=350):
        if min_quadros < 1 or min_milisegundos < 0:
            raise ValueError('Estabilidade com parametros invalidos.')
        self.min_quadros = min_quadros
        self.min_milisegundos = min_milisegundos
        self.reiniciar()

    def reiniciar(self):
        self.candidato = DESCONHECIDO
        self.quadros = 0
        self.inicio_ms = None
        self.estavel = None
        self.ultimo_timestamp = None

    def atualizar(self, candidato, timestamp_ms):
        if timestamp_ms < 0:
            raise ValueError('Timestamp invalido.')
        if self.ultimo_timestamp is not None and timestamp_ms < self.ultimo_timestamp:
            raise ValueError('Timestamp regrediu.')
        self.ultimo_timestamp = timestamp_ms
        if candidato not in GESTOS:
            self.reiniciar()
            # guardar o tempo de referencia mesmo em frames sem classe
            self.ultimo_timestamp = timestamp_ms
            return None
        if candidato != self.candidato:
            self.candidato = candidato
            self.inicio_ms = timestamp_ms
            self.quadros = 1
            self.estavel = None
        else:
            self.quadros += 1
        if (self.quadros >= self.min_quadros
                and timestamp_ms - self.inicio_ms >= self.min_milisegundos):
            self.estavel = candidato
        return self.estavel
