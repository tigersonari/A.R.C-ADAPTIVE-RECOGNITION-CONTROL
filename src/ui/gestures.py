"""Painel informativo do Desafio 12 (nao executa comandos)."""
import cv2
from recognition.gestures import ROTULOS, DESCONHECIDO


def desenhar_reconhecimento(frame, candidato, confirmado, caracteristicas=None, diagnostico=None):
    h, w = frame.shape[:2]
    if h < 360 or w < 380:
        return
    x, y = 8, 105
    largura = min(334, w - 16)
    altura = 205
    overlay = frame.copy()
    cv2.rectangle(overlay, (x, y), (x + largura, y + altura), (14, 25, 44), -1)
    cv2.addWeighted(overlay, 0.87, frame, 0.13, 0, frame)
    cv2.rectangle(frame, (x, y), (x + largura, y + altura), (225, 204, 32), 1)
    if diagnostico is None:
        detalhe = 'sem avaliacao'
        status_pinca = '--'
    else:
        aceita, motivo, medidas = diagnostico
        status_pinca = 'SIM' if aceita else 'NAO'
        detalhe = motivo
    linhas = (
        ('D12 | RECONHECIMENTO EXPERIMENTAL', (35, 221, 255), 0.43),
        ('Candidato: ' + ROTULOS.get(candidato, 'NAO CLASSIFICADO'), (237, 241, 245), 0.45),
        ('Estavel: ' + (ROTULOS.get(confirmado, '?') if confirmado else 'AGUARDANDO'),
            (105, 240, 174) if confirmado else (155, 169, 184), 0.45),
        ('Dist. pinça: ' + (f'{caracteristicas.distancia_polegar_indicador:.2f}' if caracteristicas else '--')
            + ' / limite 0.42', (237, 241, 245), 0.42),
        ('Pinça geometrica: ' + status_pinca, (105, 240, 174) if status_pinca == 'SIM' else (155, 169, 184), 0.43),
        ('Diagnostico: ' + detalhe, (237, 241, 245), 0.41),
        ('S = salvar | NAO EXECUTA ACOES', (100, 196, 243), 0.40),
    )
    for i, (msg, color, scale) in enumerate(linhas):
        cv2.putText(frame, msg, (x + 10, y + 22 + 27*i), cv2.FONT_HERSHEY_SIMPLEX,
                    scale, color, 1, cv2.LINE_AA)
