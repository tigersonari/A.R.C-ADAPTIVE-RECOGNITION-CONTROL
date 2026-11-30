"""Prova de conceito do A.R.C. - desafios 5 a 13.

Exemplos:
    python src/main.py --modo camera
    python src/main.py --modo maos
    python src/main.py --modo analise
    python src/main.py --modo gestos
    python src/main.py --modo nav --demo
    python src/main.py --modo nav
"""
import argparse
from datetime import datetime
import sys
import time

import cv2

from config import (
    CAMERA_WIDTH, CAMERA_HEIGHT, EVIDENCE_DIR, WINDOW_TITLE,
    MODEL_PATH, MAX_HANDS, HAND_DETECTION_CONFIDENCE,
    HAND_PRESENCE_CONFIDENCE, TRACKING_CONFIDENCE,
)
from capture.camera import Camera
from ui.landmarks import desenhar_landmarks, desenhar_painel


def args_cli():
    parser = argparse.ArgumentParser(description='A.R.C. - Webcam e rastreamento de maos')
    parser.add_argument('--modo', choices=['camera', 'maos', 'analise', 'gestos', 'nav'], default='maos',
                        help='camera = D6; maos = D7/D8; analise = D9/D10; gestos = D12; nav = D13')
    parser.add_argument('--demo', action='store_true', help='No modo nav, executar sem webcam usando as teclas')
    parser.add_argument('--camera', type=int, default=0, help='Indice da webcam (padrao: 0)')
    parser.add_argument('--sem-espelho', action='store_true', help='Nao espelhar a imagem')
    return parser.parse_args()


def executar(modo, indice_camera=0, espelho=True, demo=False):
    if modo == 'nav':
        from navigation.runner import executar_nav
        return executar_nav(indice_camera, espelho, demonstracao=demo)
    tracker = None
    estabilizador = None
    reconhecedor_temporal = None
    ultima_classe_confirmada = None
    if modo == 'gestos':
        from recognition.stability import EstabilizadorGestos
        reconhecedor_temporal = EstabilizadorGestos(min_quadros=6, min_milisegundos=350)
    if modo in ('analise', 'gestos'):
        from processing.temporal import EstabilizadorExtensao
        estabilizador = EstabilizadorExtensao(janela=5)
    camera = Camera(index=indice_camera, width=CAMERA_WIDTH, height=CAMERA_HEIGHT)
    try:
        # Importacao tardia: modo camera funciona sem arquivo de modelo.
        if modo in ('maos', 'analise', 'gestos'):
            from tracking.hand_tracker import HandTracker
            tracker = HandTracker(
                MODEL_PATH, MAX_HANDS, HAND_DETECTION_CONFIDENCE,
                HAND_PRESENCE_CONFIDENCE, TRACKING_CONFIDENCE,
            )

        camera.iniciar()
        cv2.namedWindow(WINDOW_TITLE, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(WINDOW_TITLE, 960, 720)
        inicio = time.perf_counter()
        anterior = inicio
        ultimo_timestamp = -1
        print('A.R.C. em execucao. Pressione Q para sair e S para salvar evidencia.')

        while True:
            frame = camera.ler_frame()
            if espelho:
                frame = cv2.flip(frame, 1)

            agora = time.perf_counter()
            fps = 1.0 / max(agora - anterior, 1e-6)
            anterior = agora
            quantidade = 0

            if tracker is not None:
                # VIDEO exige timestamp inteiro estritamente crescente (ms).
                timestamp_ms = max(ultimo_timestamp + 1, int((agora - inicio) * 1000))
                ultimo_timestamp = timestamp_ms
                resultado = tracker.processar(frame, timestamp_ms)
                quantidade = desenhar_landmarks(frame, resultado)
                if modo in ('analise', 'gestos') and getattr(resultado, 'hand_landmarks', None):
                    from processing.coordinates import normalizar_landmarks
                    from processing.features import extrair_caracteristicas
                    from ui.analysis import desenhar_analise
                    try:
                        mao = normalizar_landmarks(resultado.hand_landmarks[0])
                        caracteristicas = extrair_caracteristicas(mao)
                        caracteristicas = estabilizador.atualizar(caracteristicas)
                        if modo == 'analise':
                            desenhar_analise(frame, mao, caracteristicas)
                        elif modo == 'gestos':
                            from recognition.gestures import classificar_gesto, diagnosticar_pinca
                            from ui.gestures import desenhar_reconhecimento
                            candidato = classificar_gesto(mao, caracteristicas)
                            confirmado = reconhecedor_temporal.atualizar(candidato, timestamp_ms)
                            desenhar_reconhecimento(frame, candidato, confirmado, caracteristicas,
                                                    diagnosticar_pinca(mao, caracteristicas))
                            if confirmado != ultima_classe_confirmada:
                                if confirmado is not None:
                                    print(f'GESTO ESTAVEL: {confirmado} (sem acionar comandos)')
                                ultima_classe_confirmada = confirmado
                    except ValueError as exc:
                        # Frames ruidosos nao devem interromper a captura.
                        estabilizador.reiniciar()
                        if reconhecedor_temporal is not None:
                            reconhecedor_temporal.reiniciar()
                            ultima_classe_confirmada = None
                        print(f'AVISO: Coordenadas descartadas neste frame: {exc}')
                elif modo in ('analise', 'gestos'):
                    estabilizador.reiniciar()
                    if reconhecedor_temporal is not None:
                        reconhecedor_temporal.reiniciar()
                        ultima_classe_confirmada = None
                        from recognition.gestures import SEM_MAO
                        from ui.gestures import desenhar_reconhecimento
                        desenhar_reconhecimento(frame, SEM_MAO, None)


            desenhar_painel(frame, modo, quantidade, fps, espelho)
            cv2.imshow(WINDOW_TITLE, frame)
            tecla = cv2.waitKey(1) & 0xFF
            if tecla in (ord('q'), ord('Q'), 27):
                break
            if tecla in (ord('s'), ord('S')):
                EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
                caminho = EVIDENCE_DIR / f'arc_{modo}_{datetime.now():%Y%m%d_%H%M%S}.png'
                if cv2.imwrite(str(caminho), frame):
                    print(f'Evidencia registrada: {caminho}')
                else:
                    print('Nao foi possivel salvar o print. Confira permissoes da pasta.')

    finally:
        camera.encerrar()
        if tracker is not None:
            tracker.encerrar()
        cv2.destroyAllWindows()


def main():
    args = args_cli()
    if args.camera < 0:
        print('ERRO: O indice da camera deve ser zero ou positivo.', file=sys.stderr)
        return 2
    try:
        executar(args.modo, args.camera, not args.sem_espelho, args.demo)
        return 0
    except (RuntimeError, FileNotFoundError, ValueError, OSError) as exc:
        print(f'ERRO: {exc}', file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print('\nAplicacao interrompida.')
        return 130


if __name__ == '__main__':
    sys.exit(main())
