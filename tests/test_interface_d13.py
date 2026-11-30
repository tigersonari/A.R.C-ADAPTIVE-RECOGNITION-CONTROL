"""D13: verificacao visual estrutural e integracao simulada da interface NAV."""
from contextlib import ExitStack
from pathlib import Path
from unittest.mock import patch
import sys
import tempfile
from types import SimpleNamespace
import unittest
import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from navigation.controller import ControleNav
from navigation.renderer import LARGURA, ALTURA, desenhar_interface
from navigation.runner import executar_nav, salvar_log
import main


class InterfaceD13Tests(unittest.TestCase):
    def setUp(self): self.c=ControleNav()

    def test_demo_retorna_imagem_bgr_1280_x_720(self):
        im=desenhar_interface(self.c,demonstracao=True)
        self.assertEqual(im.shape,(ALTURA,LARGURA,3))
        self.assertEqual(im.dtype,np.uint8)

    def test_webcam_quadro_eh_renderizado(self):
        frame=np.zeros((480,640,3),dtype=np.uint8)
        frame[:]=(17,63,128)
        im=desenhar_interface(self.c,frame,demonstracao=False)
        self.assertEqual(im.shape,(ALTURA,LARGURA,3))
        self.assertTrue(im.any())

    def test_modo_foco_modifica_layout(self):
        self.c.aplicar('MAO_ABERTA')
        normal=desenhar_interface(self.c)
        self.c.aplicar('TRES_DEDOS')
        foco=desenhar_interface(self.c)
        self.assertFalse(np.array_equal(normal,foco))

    def test_ampliacao_modifica_layout(self):
        self.c.aplicar('MAO_ABERTA')
        normal=desenhar_interface(self.c)
        self.c.aplicar('PINCA')
        zoom=desenhar_interface(self.c)
        self.assertFalse(np.array_equal(normal,zoom))

    def test_notas_modificam_layout(self):
        self.c.aplicar('MAO_ABERTA')
        normal=desenhar_interface(self.c)
        self.c.aplicar('POLEGAR')
        notas=desenhar_interface(self.c)
        self.assertFalse(np.array_equal(normal,notas))

    def test_renderiza_todas_paginas_sem_excecao(self):
        for i in range(len(self.c.paginas)):
            self.c.estado.pagina=i
            with self.subTest(i=i):
                self.assertEqual(desenhar_interface(self.c).shape,(720,1280,3))

    def test_sem_webcam_demo_pode_abrir_e_fechar(self):
        with ExitStack() as s:
            for f in ('namedWindow','resizeWindow','imshow','destroyAllWindows'):
                s.enter_context(patch('navigation.runner.cv2.'+f))
            s.enter_context(patch('navigation.runner.cv2.waitKey',return_value=ord('q')))
            executar_nav(demonstracao=True)

    def test_exporta_log_csv_distingue_teclado(self):
        self.c.comando_teclado('o')
        self.c.comando_teclado('1')
        with tempfile.TemporaryDirectory() as temp:
            with patch('navigation.runner.EVIDENCE_DIR',Path(temp)):
                path=salvar_log(self.c)
                self.assertTrue(path.is_file())
                content=path.read_text(encoding='utf-8-sig')
                self.assertIn('origem',content)
                self.assertIn('teclado',content)
                self.assertIn('INDICADOR',content)

    def test_loop_real_com_camera_simulada_sem_mao(self):
        class CameraFake:
            def __init__(self,**kw): pass
            def iniciar(self): pass
            def ler_frame(self): return np.zeros((480,640,3),np.uint8)
            def encerrar(self): pass
        class TrackerFake:
            def __init__(self,*a): pass
            def processar(self,frame,ms): return SimpleNamespace(hand_landmarks=[])
            def encerrar(self): pass
        with ExitStack() as stack:
            stack.enter_context(patch('navigation.runner.Camera',CameraFake))
            stack.enter_context(patch('tracking.hand_tracker.HandTracker',TrackerFake))
            for f in ('namedWindow','resizeWindow','imshow','destroyAllWindows'):
                stack.enter_context(patch('navigation.runner.cv2.'+f))
            stack.enter_context(patch('navigation.runner.cv2.waitKey',return_value=ord('q')))
            executar_nav(demonstracao=False)

    def test_cli_nav_e_demo(self):
        with patch.object(sys,'argv',['main.py','--modo','nav','--demo']):
            a=main.args_cli()
            self.assertEqual(a.modo,'nav')
            self.assertTrue(a.demo)

    def test_integracao_main_encaminha_para_nav(self):
        with patch('navigation.runner.executar_nav',return_value=None) as f:
            main.executar('nav',0,True,True)
            f.assert_called_once_with(0,True,demonstracao=True)

if __name__=='__main__': unittest.main()
