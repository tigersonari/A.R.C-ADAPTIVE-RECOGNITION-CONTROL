"""Desafio 15: integridade da entrega, projeção e disponibilidade do conteúdo."""
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'src'))
from navigation.content import carregar_apresentacao,PAGINAS
from navigation.controller import ControleNav
from navigation.renderer import renderizar_projecao
from recognition.gestures import PINCA
from validation.trials import GESTOS

class ReleaseD15Tests(unittest.TestCase):
    def setUp(self):
        self.nav=ControleNav()
        self.nav.comando_teclado('o')

    def test_16_slides_com_imagens_and_notas(self):
        self.assertEqual(len(PAGINAS),16)
        self.assertEqual(sum(pg.tempo_segundos for pg in PAGINAS),900)
        self.assertTrue(all(Path(pg.imagem).is_file() for pg in PAGINAS))
        self.assertTrue(all(pg.nota and len(pg.lembretes)==3 for pg in PAGINAS))

    def test_todos_os_arquivos_de_foco_existem(self):
        self.assertTrue(all(Path(p).is_file() for pg in PAGINAS for p in pg.imagens_foco))

    def test_total_sete_gestos_antes_de_comandos(self):
        self.assertEqual(len(GESTOS),7)

    def test_projecao_nao_revela_nota_apos_polegar(self):
        self.nav.estado.pagina=6
        a=renderizar_projecao(self.nav,640,360)
        self.nav.comando_teclado('t')
        b=renderizar_projecao(self.nav,640,360)
        self.assertTrue(np.array_equal(a,b))

    def test_foco_e_projecao_nao_alteram_o_slide_atual(self):
        self.nav.estado.pagina=11
        self.nav.comando_teclado('p')
        self.assertTrue(self.nav.estado.imagem_em_foco)
        self.nav.comando_teclado('3')
        self.assertEqual(self.nav.estado.pagina,11)

    def test_imagem_ausente_de_foco_e_detectada_ao_carregar(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t)
            assets=root/'assets'/'apresentacao'
            assets.mkdir(parents=True)
            (root/'assets'/'x.jpg').write_bytes(b'hello')
            item={'numero':1,'secao':'teste','titulo':'teste','imagem':'assets/x.jpg',
                  'imagens_foco':['assets/inexistente.jpg'],'nota':'texto',
                  'lembretes':['a','b','c']}
            (assets/'manifesto.json').write_text(json.dumps({'slides':[item]}),encoding='utf-8')
            with self.assertRaises(FileNotFoundError):carregar_apresentacao(assets/'manifesto.json')

    def test_ausencia_de_notas_interrompe_carregamento(self):
        with tempfile.TemporaryDirectory() as t:
            root=Path(t);a=root/'assets'/'apresentacao';a.mkdir(parents=True)
            (root/'assets'/'x.jpg').write_bytes(b'hello')
            item={'numero':1,'secao':'teste','titulo':'teste','imagem':'assets/x.jpg',
                  'imagens_foco':[],'nota':'','lembretes':['a','b','c']}
            (a/'manifesto.json').write_text(json.dumps({'slides':[item]}),encoding='utf-8')
            with self.assertRaises(ValueError):carregar_apresentacao(a/'manifesto.json')

    def test_arquivo_privado_e_ignorado_pelo_git(self):
        git=(Path(__file__).resolve().parents[1]/'.gitignore').read_text(encoding='utf-8')
        self.assertIn('assets/apresentacao/',git)

    def test_verificador_release_confirma_16_slides_e_privacidade(self):
        from pathlib import Path
        sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'scripts'))
        from verificar_release_d15 import verificar
        r=verificar(com_testes=False)
        self.assertTrue(r['aprovado_offline'])
        self.assertTrue(r['projecao_sem_notas_privadas'])
        self.assertEqual(r['slides_renderizados'],16)

if __name__=='__main__':unittest.main()
