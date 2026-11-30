"""Integracao simulada do modo gestos, sem uso de webcam fisica."""
from contextlib import ExitStack
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import sys
import unittest
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
import main as app

class CameraFake:
    def __init__(self, **kwargs): pass
    def iniciar(self): pass
    def ler_frame(self): return np.zeros((480,640,3),dtype=np.uint8)
    def encerrar(self): pass

class TrackerFake:
    def __init__(self,*args): pass
    def processar(self,frame,timestamp_ms):
        p=[SimpleNamespace(x=.4,y=.6,z=.0) for _ in range(21)]
        p[0]=SimpleNamespace(x=.5,y=.85,z=.0)
        p[5]=SimpleNamespace(x=.35,y=.65,z=.0)
        p[17]=SimpleNamespace(x=.65,y=.65,z=.0)
        p[9]=SimpleNamespace(x=.50,y=.55,z=.0)
        return SimpleNamespace(hand_landmarks=[p])
    def encerrar(self): pass

class SemMaoFake(TrackerFake):
    def processar(self,frame,timestamp_ms):
        return SimpleNamespace(hand_landmarks=[])

class TestModoGestosD12(unittest.TestCase):
    def _rodar(self,tracker):
        with ExitStack() as stack:
            stack.enter_context(patch('main.Camera',CameraFake))
            stack.enter_context(patch('tracking.hand_tracker.HandTracker',tracker))
            for meth in ('namedWindow','resizeWindow','imshow','destroyAllWindows'):
                stack.enter_context(patch('main.cv2.'+meth))
            stack.enter_context(patch('main.cv2.waitKey',return_value=ord('q')))
            app.executar('gestos')

    def test_modo_gestos_com_mao_sem_executar_comandos(self):
        self._rodar(TrackerFake)

    def test_modo_gestos_sem_mao_sem_executar_comandos(self):
        self._rodar(SemMaoFake)

    def test_argumentos_aceitam_modo_gestos(self):
        with patch.object(sys,'argv',['main.py','--modo','gestos']):
            self.assertEqual(app.args_cli().modo,'gestos')
