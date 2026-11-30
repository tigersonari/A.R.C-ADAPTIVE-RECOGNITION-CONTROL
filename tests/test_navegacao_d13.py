"""D13: testes do mapeamento gesto->comando, sem camera e sem GUI real."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from navigation.content import PAGINAS
from navigation.controller import ControleNav, ACOES
from recognition.gestures import (
    GESTOS, DESCONHECIDO, SEM_MAO, MAO_ABERTA, PUNHO_FECHADO,
    INDICADOR, DOIS_DEDOS, TRES_DEDOS, PINCA, POLEGAR,
)


class ControleNavD13Tests(unittest.TestCase):
    def setUp(self):
        self.c=ControleNav(intervalo_ms=650,liberar_ms=300)

    def ativar(self):
        self.assertEqual(self.c.aplicar(MAO_ABERTA),'Controles ativados.')

    def test_sete_gestos_mapeados(self):
        self.assertEqual(set(ACOES), set(GESTOS))

    def test_inicia_bloqueado(self):
        self.assertFalse(self.c.estado.ativo)
        self.assertEqual(self.c.estado.pagina,0)

    def test_nao_navega_antes_de_ativar(self):
        self.assertIsNone(self.c.aplicar(INDICADOR))
        self.assertEqual(self.c.estado.pagina,0)

    def test_aberta_ativa(self):
        self.ativar()
        self.assertTrue(self.c.estado.ativo)

    def test_aberta_repetida_nao_gera_novo_evento(self):
        self.ativar()
        self.assertIsNone(self.c.aplicar(MAO_ABERTA))
        self.assertEqual(self.c.estado.total_acoes,1)

    def test_punho_bloqueia(self):
        self.ativar()
        self.assertEqual(self.c.aplicar(PUNHO_FECHADO),'Controles bloqueados.')
        self.assertFalse(self.c.estado.ativo)
        self.assertIsNone(self.c.aplicar(TRES_DEDOS))
        self.assertFalse(self.c.estado.foco)

    def test_nao_registra_punho_ja_bloqueado(self):
        self.assertIsNone(self.c.aplicar(PUNHO_FECHADO))
        self.assertEqual(self.c.estado.total_acoes,0)

    def test_indicador_avanca(self):
        self.ativar()
        self.c.aplicar(INDICADOR)
        self.assertEqual(self.c.estado.pagina,1)

    def test_v_retrocede(self):
        self.ativar()
        self.c.aplicar(INDICADOR)
        self.c.aplicar(DOIS_DEDOS)
        self.assertEqual(self.c.estado.pagina,0)

    def test_limite_inicial(self):
        self.ativar()
        self.assertIsNone(self.c.aplicar(DOIS_DEDOS))
        self.assertEqual(self.c.estado.pagina,0)

    def test_limite_final(self):
        self.ativar()
        for _ in range(len(PAGINAS)+4): self.c.aplicar(INDICADOR)
        self.assertEqual(self.c.estado.pagina,len(PAGINAS)-1)
        self.assertIsNone(self.c.aplicar(INDICADOR))

    def test_tres_dedos_alterna_foco_sem_passar_pagina(self):
        self.ativar()
        pg=self.c.estado.pagina
        self.c.aplicar(TRES_DEDOS)
        self.assertTrue(self.c.estado.foco)
        self.assertEqual(self.c.estado.pagina,pg)
        self.c.aplicar(TRES_DEDOS)
        self.assertFalse(self.c.estado.foco)

    def test_pinca_amplia_sem_passar_pagina(self):
        self.ativar()
        self.c.aplicar(PINCA)
        self.assertTrue(self.c.estado.ampliado)
        self.assertEqual(self.c.estado.pagina,0)
        self.c.aplicar(PINCA)
        self.assertFalse(self.c.estado.ampliado)

    def test_polegar_mostra_notas_sem_passar_pagina(self):
        self.ativar()
        self.c.aplicar(POLEGAR)
        self.assertTrue(self.c.estado.notas)
        self.assertEqual(self.c.estado.pagina,0)
        self.c.aplicar(POLEGAR)
        self.assertFalse(self.c.estado.notas)

    def test_comandos_tem_resultados_diferentes(self):
        self.ativar()
        self.c.aplicar(TRES_DEDOS)
        self.c.aplicar(PINCA)
        self.c.aplicar(POLEGAR)
        self.assertTrue(self.c.estado.foco)
        self.assertTrue(self.c.estado.ampliado)
        self.assertTrue(self.c.estado.notas)
        self.assertEqual(self.c.estado.pagina,0)

    def test_estado_persiste_ao_bloquear_e_reativar(self):
        self.ativar()
        self.c.aplicar(INDICADOR)
        self.c.aplicar(PUNHO_FECHADO)
        self.c.aplicar(MAO_ABERTA)
        self.assertEqual(self.c.estado.pagina,1)

    def test_desconhecido_nao_executa(self):
        self.ativar()
        self.assertIsNone(self.c.aplicar(DESCONHECIDO))
        self.assertIsNone(self.c.aplicar(SEM_MAO))

    def test_um_disparo_por_pose_sustentada(self):
        self.assertEqual(self.c.receber(MAO_ABERTA,MAO_ABERTA,0),'Controles ativados.')
        self.assertIsNone(self.c.receber(MAO_ABERTA,MAO_ABERTA,2000))
        self.assertEqual(self.c.estado.total_acoes,1)

    def test_intervalo_impede_comandos_muito_proximos(self):
        self.c.receber(MAO_ABERTA,MAO_ABERTA,0)
        self.assertIsNone(self.c.receber(INDICADOR,INDICADOR,100))
        self.assertEqual(self.c.estado.pagina,0)
        self.c.receber(INDICADOR,INDICADOR,800)
        self.assertEqual(self.c.estado.pagina,1)

    def test_repeticao_exige_liberacao_neutra(self):
        self.c.receber(MAO_ABERTA,MAO_ABERTA,0)
        self.c.receber(INDICADOR,INDICADOR,700)
        self.assertEqual(self.c.estado.pagina,1)
        self.assertIsNone(self.c.receber(INDICADOR,INDICADOR,2000))
        self.c.receber(None,SEM_MAO,2100)
        self.c.receber(None,SEM_MAO,2500)
        self.c.receber(INDICADOR,INDICADOR,2800)
        self.assertEqual(self.c.estado.pagina,2)

    def test_ruido_de_um_frame_nao_rearma(self):
        self.c.receber(MAO_ABERTA,MAO_ABERTA,0)
        self.c.receber(INDICADOR,INDICADOR,1000)
        self.c.receber(None,DESCONHECIDO,1300)
        self.c.receber(INDICADOR,INDICADOR,1500)
        self.assertEqual(self.c.estado.pagina,1)

    def test_troca_de_classe_confirmada_pode_funcionar(self):
        self.c.receber(MAO_ABERTA,MAO_ABERTA,0)
        self.c.receber(INDICADOR,INDICADOR,900)
        self.c.receber(DOIS_DEDOS,DOIS_DEDOS,1700)
        self.assertEqual(self.c.estado.pagina,0)

    def test_liberacao_neutra_sem_classe_nao_produz_comandos(self):
        self.c.receber(None,SEM_MAO,0)
        self.c.receber(None,DESCONHECIDO,350)
        self.assertEqual(self.c.estado.total_acoes,0)

    def test_historico_da_acao(self):
        self.ativar()
        self.c.aplicar(INDICADOR)
        self.assertEqual(self.c.historico[-1]['gesto'],INDICADOR)
        self.assertEqual(self.c.historico[-1]['pagina'],2)

    def test_teclas_simulam_gestos_na_demo(self):
        self.assertEqual(self.c.comando_teclado('O')[0],MAO_ABERTA)
        self.assertEqual(self.c.comando_teclado('1')[0],INDICADOR)
        self.assertEqual(self.c.comando_teclado('2')[0],DOIS_DEDOS)
        self.assertEqual(self.c.comando_teclado('3')[0],TRES_DEDOS)
        self.assertEqual(self.c.comando_teclado('p')[0],PINCA)
        self.assertEqual(self.c.comando_teclado('t')[0],POLEGAR)
        self.assertEqual(self.c.comando_teclado('f')[0],PUNHO_FECHADO)

    def test_tecla_desconhecida_nao_altera(self):
        self.assertEqual(self.c.comando_teclado('x'),(None,None))

    def test_paginas_tem_notas_diferenciadas(self):
        self.assertGreaterEqual(len(PAGINAS),6)
        self.assertEqual(len(set(p.titulo for p in PAGINAS)),len(PAGINAS))
        self.assertTrue(all(p.nota for p in PAGINAS))

    def test_construtor_parametros_invalidos(self):
        for k in ({'paginas':[]},{'intervalo_ms':-1},{'liberar_ms':-1}):
            with self.subTest(k=k):
                with self.assertRaises(ValueError): ControleNav(**k)


if __name__=='__main__': unittest.main()
