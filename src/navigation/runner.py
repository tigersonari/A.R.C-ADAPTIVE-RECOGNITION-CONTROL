"""Desafio 13: interface de demonstracao A.R.C. NAV, com ou sem webcam."""
from datetime import datetime
import csv
import time
import cv2

from config import (
    CAMERA_WIDTH, CAMERA_HEIGHT, EVIDENCE_DIR, MODEL_PATH,
    MAX_HANDS, HAND_DETECTION_CONFIDENCE, HAND_PRESENCE_CONFIDENCE,
    TRACKING_CONFIDENCE,
)
from capture.camera import Camera
from navigation.controller import ControleNav
from navigation.renderer import desenhar_interface
from recognition.gestures import DESCONHECIDO, SEM_MAO, classificar_gesto
from recognition.stability import EstabilizadorGestos
from processing.coordinates import normalizar_landmarks
from processing.features import extrair_caracteristicas
from processing.temporal import EstabilizadorExtensao
from ui.landmarks import desenhar_landmarks

TITULO = 'A.R.C. NAV | Desafio 13 - Navegacao sem contato'


def salvar_log(controle):
    '''Exporta eventos realizados, distinguindo webcam e teclado.'''
    EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
    destino = EVIDENCE_DIR / f'arc_nav_d13_comandos_{datetime.now():%Y%m%d_%H%M%S}.csv'
    with destino.open('w', newline='', encoding='utf-8-sig') as arquivo:
        w = csv.DictWriter(arquivo, fieldnames=('origem','tempo_ms','gesto','acao','pagina'))
        w.writeheader()
        for evento in controle.historico:
            w.writerow({k: evento.get(k, '') for k in w.fieldnames})
    return destino


def executar_nav(indice_camera=0, espelho=True, demonstracao=False):
    """Executa os comandos apenas no conteudo local do visualizador.

    --demo: permite verificar visualizador e teclas sem webcam.
    Com webcam: frame -> Hand Landmarker -> D9/D10 -> D12 -> D13.
    """
    controle = ControleNav()
    classificador_temporal = EstabilizadorGestos(min_quadros=6, min_milisegundos=350)
    extensao = EstabilizadorExtensao(janela=5)
    camera = None
    tracker = None
    quadro = None
    candidato = SEM_MAO if not demonstracao else DESCONHECIDO
    estavel = None
    fps = 0
    ultima_leitura = time.perf_counter()
    inicio = ultima_leitura
    ultimo_timestamp = -1
    try:
        if not demonstracao:
            from tracking.hand_tracker import HandTracker
            camera = Camera(index=indice_camera, width=CAMERA_WIDTH, height=CAMERA_HEIGHT)
            tracker = HandTracker(
                MODEL_PATH, MAX_HANDS, HAND_DETECTION_CONFIDENCE,
                HAND_PRESENCE_CONFIDENCE, TRACKING_CONFIDENCE)
            camera.iniciar()
        cv2.namedWindow(TITULO, cv2.WINDOW_NORMAL)
        cv2.resizeWindow(TITULO, 1280, 720)
        print('A.R.C. NAV D13 iniciado. Teclas O/F/1/2/3/P/T | S captura | L exporta log | Q sai.')
        if demonstracao:
            print('MODO DEMO: a webcam esta desativada; as teclas simulam os gestos.')
        else:
            print('WEBCAM: os mesmos comandos tambem sao aceitos pelos gestos estaveis.')

        while True:
            agora = time.perf_counter()
            timestamp_ms = max(ultimo_timestamp + 1, int((agora-inicio)*1000))
            ultimo_timestamp = timestamp_ms
            if camera is not None:
                fps = 1.0 / max(agora-ultima_leitura, 1e-6)
                ultima_leitura = agora
                quadro = camera.ler_frame()
                if espelho:
                    quadro = cv2.flip(quadro,1)
                resultado = tracker.processar(quadro, timestamp_ms)
                desenhar_landmarks(quadro, resultado)
                maos = getattr(resultado, 'hand_landmarks', [])
                if maos:
                    try:
                        mao = normalizar_landmarks(maos[0])
                        car = extrair_caracteristicas(mao)
                        car = extensao.atualizar(car)
                        candidato = classificar_gesto(mao, car)
                        estavel = classificador_temporal.atualizar(candidato, timestamp_ms)
                    except ValueError:
                        extensao.reiniciar()
                        classificador_temporal.reiniciar()
                        candidato = DESCONHECIDO
                        estavel = None
                else:
                    extensao.reiniciar()
                    classificador_temporal.reiniciar()
                    candidato = SEM_MAO
                    estavel = None
                acao = controle.receber(estavel,candidato,timestamp_ms)
                if acao:
                    print(f'[GESTO] {acao} | pagina {controle.estado.pagina+1}')

            interface = desenhar_interface(controle, quadro, candidato, estavel,
                                          fps, demonstracao=demonstracao)
            cv2.imshow(TITULO, interface)
            codigo = cv2.waitKey(1) & 0xFF
            if codigo in (ord('q'),ord('Q'),27):
                break
            if codigo in (ord('s'),ord('S')):
                EVIDENCE_DIR.mkdir(parents=True, exist_ok=True)
                caminho = EVIDENCE_DIR / f'arc_nav_d13_{datetime.now():%Y%m%d_%H%M%S}.png'
                if cv2.imwrite(str(caminho),interface):
                    print(f'Evidencia do D13: {caminho}')
                else:
                    print('Nao foi possivel salvar a evidencia.')
            elif codigo in (ord('l'),ord('L')):
                destino = salvar_log(controle)
                print(f'Log de comandos D13: {destino}')
            elif codigo != 255:
                gesto, acao = controle.comando_teclado(chr(codigo))
                if gesto and acao:
                    print(f'[TECLADO / SIMULACAO] {acao} | pagina {controle.estado.pagina+1}')
    finally:
        if camera is not None:
            camera.encerrar()
        if tracker is not None:
            tracker.encerrar()
        cv2.destroyAllWindows()
