"""Testes offline da apresentação final: slides, pinça e notas do apresentador."""
from pathlib import Path
import sys
import unittest
import numpy as np
from unittest.mock import patch

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'src'))
from navigation.content import PAGINAS
from navigation.controller import ControleNav
from navigation.renderer import desenhar_interface, renderizar_projecao
from navigation.runner import executar_nav, PROJECAO


class ApresentacaoFinalTests(unittest.TestCase):
    def setUp(self):
        self.nav=ControleNav()
        self.nav.comando_teclado('o')

    def test_apresentacao_tem_16_slides_e_lembretes(self):
        self.assertEqual(len(PAGINAS),16)
        self.assertEqual(sum(s.tempo_segundos for s in PAGINAS),900)
        self.assertTrue(all(len(s.lembretes)==3 and Path(s.imagem).is_file() for s in PAGINAS))
        self.assertTrue(all(s.nota and 'SLIDE' not in s.nota[:10] for s in PAGINAS))

    def test_navegacao_percorre_todos_slides(self):
        for i in range(15):
            self.nav.comando_teclado('1')
            self.assertEqual(self.nav.estado.pagina,i+1)
        self.assertEqual(self.nav.comando_teclado('1')[1],None)
        self.nav.comando_teclado('2')
        self.assertEqual(self.nav.estado.pagina,14)

    def test_pinça_destaca_imagem_no_slide_com_foto(self):
        self.nav.estado.pagina=11 # slide 12 - correção da pinça
        self.assertTrue(PAGINAS[11].imagens_foco)
        self.nav.comando_teclado('p')
        self.assertTrue(self.nav.estado.imagem_em_foco)
        self.assertEqual(self.nav.estado.pagina,11)
        im=renderizar_projecao(self.nav)
        self.assertEqual(im.shape,(900,1600,3))
        self.nav.comando_teclado('p')
        self.assertFalse(self.nav.estado.imagem_em_foco)

    def test_pinça_amplia_slide_sem_imagem_destacavel(self):
        self.nav.estado.pagina=1 # slide 2
        self.assertFalse(PAGINAS[1].imagens_foco)
        original=renderizar_projecao(self.nav)
        self.nav.comando_teclado('p')
        self.assertTrue(self.nav.estado.ampliado)
        self.assertFalse(self.nav.estado.imagem_em_foco)
        ampliada=renderizar_projecao(self.nav)
        self.assertFalse(np.array_equal(original,ampliada))

    def test_mudar_pagina_fecha_imagem_em_foco(self):
        self.nav.estado.pagina=11
        self.nav.comando_teclado('p')
        self.nav.comando_teclado('1')
        self.assertEqual(self.nav.estado.pagina,12)
        self.assertFalse(self.nav.estado.ampliado)
        self.assertFalse(self.nav.estado.imagem_em_foco)

    def test_slide_com_duas_imagens_permite_trocar(self):
        self.nav.estado.pagina=7 # slide 8
        self.assertEqual(len(PAGINAS[7].imagens_foco),2)
        self.nav.comando_teclado('p')
        self.assertEqual(self.nav.estado.foco_indice,0)
        self.nav.proxima_imagem()
        self.assertEqual(self.nav.estado.foco_indice,1)
        self.nav.proxima_imagem()
        self.assertEqual(self.nav.estado.foco_indice,0)

    def test_polegar_revela_notas_do_arquivo(self):
        self.assertFalse(self.nav.estado.notas)
        self.nav.comando_teclado('t')
        self.assertTrue(self.nav.estado.notas)
        a=desenhar_interface(self.nav,demonstracao=True)
        self.assertEqual(a.shape,(720,1280,3))
        self.nav.comando_teclado('t')
        self.assertFalse(self.nav.estado.notas)

    def test_projecao_nao_depende_da_visibilidade_das_notas(self):
        original=renderizar_projecao(self.nav)
        self.nav.comando_teclado('t')
        self.assertTrue(np.array_equal(original,renderizar_projecao(self.nav)))

    def test_abrir_projecao_e_modo_tela_cheia_em_demo(self):
        # Teste de fluxo de janelas sem hardware ou monitor externo.
        with patch('navigation.runner.cv2.namedWindow') as nome, \
             patch('navigation.runner.cv2.resizeWindow'), \
             patch('navigation.runner.cv2.imshow'), \
             patch('navigation.runner.cv2.destroyAllWindows'), \
             patch('navigation.runner.cv2.setWindowProperty') as tela_cheia, \
             patch('navigation.runner.cv2.waitKey',side_effect=[ord('e'),ord('g'),ord('q')]):
            executar_nav(demonstracao=True)
            self.assertTrue(any(a.args[0]==PROJECAO for a in nome.call_args_list))
            self.assertTrue(tela_cheia.called)

    def test_cada_slide_tem_imagem_de_projecao(self):
        for i in range(len(PAGINAS)):
            with self.subTest(slide=i+1):
                self.nav.estado.pagina=i
                self.assertEqual(desenhar_interface(self.nav).shape,(720,1280,3))
                self.assertEqual(renderizar_projecao(self.nav,960,540).shape,(540,960,3))


if __name__=='__main__':unittest.main()
