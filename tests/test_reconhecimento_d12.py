"""Testes simulados do D12: nao equivalem a validacao da webcam."""
from pathlib import Path
from types import SimpleNamespace
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))
from recognition.gestures import (
    GESTOS, MAO_ABERTA, PUNHO_FECHADO, INDICADOR,
    DOIS_DEDOS, TRES_DEDOS, PINCA, POLEGAR, DESCONHECIDO,
    SEM_MAO, classificar_gesto, eh_pinca, diagnosticar_pinca,
)
from recognition.stability import EstabilizadorGestos

NOMES = ('polegar','indicador','medio','anelar','mindinho')


def dados(ativos=(), distancia=.8, pinça=False):
    p=[(0.0, -0.4, 0.0) for _ in range(21)]
    p[0]=(0.0,0.0,0.0)
    p[5]=(0.4,-0.7,0.0)
    p[2]=(-0.3,-0.65,0.0)
    if pinça:
        p[4]=(0.40,-1.35,0.0)
        p[8]=(0.48,-1.33,0.0)
    else:
        p[4]=(0.4,-0.25,0.0)
        p[8]=(0.4 + distancia, -0.25, 0.0)
    m=SimpleNamespace(pontos=tuple(p))
    c=SimpleNamespace(
        distancia_polegar_indicador=distancia if not pinça else .084,
        dedos_possivelmente_estendidos={name:name in ativos for name in NOMES},
    )
    return m,c


class GestosD12Test(unittest.TestCase):
    def test_sete_classes_sem_duplicatas(self):
        self.assertEqual(len(GESTOS),7)
        self.assertEqual(len(set(GESTOS)),7)

    def test_mao_aberta(self):
        self.assertEqual(classificar_gesto(*dados(NOMES)),MAO_ABERTA)

    def test_punho_fechado(self):
        self.assertEqual(classificar_gesto(*dados(())),PUNHO_FECHADO)

    def test_indicador(self):
        self.assertEqual(classificar_gesto(*dados(('indicador',))),INDICADOR)

    def test_dois_dedos(self):
        self.assertEqual(classificar_gesto(*dados(('indicador','medio'))),DOIS_DEDOS)

    def test_tres_dedos(self):
        self.assertEqual(classificar_gesto(*dados(('indicador','medio','anelar'))),TRES_DEDOS)

    def test_polegar_isolado(self):
        self.assertEqual(classificar_gesto(*dados(('polegar',))),POLEGAR)

    def test_pinca_tem_prioridade(self):
        self.assertEqual(classificar_gesto(*dados((),pinça=True)),PINCA)

    def test_pinca_sem_extensao_bem_definida(self):
        self.assertEqual(classificar_gesto(*dados(('medio',),pinça=True)),PINCA)

    def test_punho_fechado_com_pontas_proximas_nao_e_pinca(self):
        mao,c = dados((),pinça=True)
        p=list(mao.pontos)
        p[4]=(0.12,-0.22,0.)
        p[8]=(0.13,-0.23,0.)
        mao=SimpleNamespace(pontos=tuple(p))
        self.assertFalse(eh_pinca(mao,c))
        self.assertEqual(classificar_gesto(mao,c),PUNHO_FECHADO)

    def test_pinca_com_dedos_dobrados_e_contato_perto_da_palma_externa(self):
        mao, c = dados((), pinça=True)
        p = list(mao.pontos)
        # Pinça realista: o contato ocorre antes da ponta totalmente estendida.
        p[5] = (.40, -.43, 0.0)
        p[2] = (.12, -.62, 0.0)
        p[4] = (.38, -.78, 0.0)
        p[8] = (.42, -.76, 0.0)
        mao.pontos = tuple(p)
        c.distancia_polegar_indicador = .045
        self.assertTrue(eh_pinca(mao, c))
        self.assertEqual(classificar_gesto(mao, c), PINCA)

    def test_pinca_pontas_proximas_com_diferenca_de_profundidade(self):
        mao, c = dados((), pinça=True)
        p = list(mao.pontos)
        p[8] = (p[8][0], p[8][1], .70)
        mao.pontos = tuple(p)
        # O z e estimado, por isso nao deve bloquear contato visivel em XY.
        self.assertTrue(eh_pinca(mao, c))

    def test_pinca_limiar_intermediario(self):
        mao, c = dados((), pinça=True)
        c.distancia_polegar_indicador = .37
        self.assertTrue(eh_pinca(mao,c))
        c.distancia_polegar_indicador = .44
        self.assertFalse(eh_pinca(mao,c))

    def test_diagnostico_de_pinca_exibe_motivo_do_bloqueio(self):
        mao, c = dados((), pinça=True)
        aceita, motivo, m = diagnosticar_pinca(mao,c)
        self.assertTrue(aceita)
        self.assertIn('pontas_xy',m)
        c.distancia_polegar_indicador = .9
        aceita, motivo, m = diagnosticar_pinca(mao,c)
        self.assertFalse(aceita)
        self.assertEqual(motivo, 'pontas afastadas')

    def test_polegar_e_mindinho_nao_sao_polegar_isolado(self):
        self.assertEqual(classificar_gesto(*dados(('polegar','mindinho'))),DESCONHECIDO)

    def test_tres_dedos_com_polegar_extra_indefinido(self):
        self.assertEqual(classificar_gesto(*dados(('polegar','indicador','medio','anelar'))),DESCONHECIDO)

    def test_duas_configuracoes_nao_planejadas(self):
        for combo in (('medio',),('anelar','mindinho')):
            with self.subTest(combo=combo):
                self.assertEqual(classificar_gesto(*dados(combo)),DESCONHECIDO)

    def test_sem_mao(self):
        self.assertEqual(classificar_gesto(None,None),SEM_MAO)

    def test_sem_marcadores_nunca_pinca(self):
        _,c = dados((),pinça=True)
        self.assertFalse(eh_pinca(None,c))

    def test_distancia_proxima_mas_fora_da_mao(self):
        m,c = dados((),pinça=True)
        c.distancia_polegar_indicador = .5
        self.assertFalse(eh_pinca(m,c))


class EstabilizacaoD12Test(unittest.TestCase):
    def test_estavel_apos_quadros_e_tempo(self):
        est=EstabilizadorGestos(min_quadros=4,min_milisegundos=300)
        self.assertIsNone(est.atualizar(INDICADOR,0))
        self.assertIsNone(est.atualizar(INDICADOR,100))
        self.assertIsNone(est.atualizar(INDICADOR,200))
        self.assertEqual(est.atualizar(INDICADOR,350),INDICADOR)

    def test_quadros_insuficientes(self):
        est=EstabilizadorGestos(min_quadros=4,min_milisegundos=200)
        self.assertIsNone(est.atualizar(INDICADOR,0))
        self.assertIsNone(est.atualizar(INDICADOR,250))

    def test_tempo_insuficiente(self):
        est=EstabilizadorGestos(min_quadros=3,min_milisegundos=400)
        for t in (0,20,40,200):
            self.assertIsNone(est.atualizar(INDICADOR,t))

    def test_troca_rapida_nao_confirma(self):
        est=EstabilizadorGestos(min_quadros=2,min_milisegundos=100)
        est.atualizar(INDICADOR,0)
        est.atualizar(DOIS_DEDOS,60)
        self.assertIsNone(est.atualizar(TRES_DEDOS,110))
        self.assertIsNone(est.estavel)

    def test_sem_mao_limpa_estado(self):
        est=EstabilizadorGestos(min_quadros=2,min_milisegundos=100)
        est.atualizar(INDICADOR,0)
        self.assertEqual(est.atualizar(INDICADOR,150),INDICADOR)
        self.assertIsNone(est.atualizar(SEM_MAO,200))
        self.assertIsNone(est.atualizar(INDICADOR,250))

    def test_desconhecido_limpa(self):
        est=EstabilizadorGestos(min_quadros=2,min_milisegundos=100)
        est.atualizar(MAO_ABERTA,0)
        est.atualizar(MAO_ABERTA,130)
        self.assertIsNone(est.atualizar(DESCONHECIDO,170))
        self.assertIsNone(est.estavel)

    def test_timestamp_regressivo_rejeitado(self):
        est=EstabilizadorGestos()
        est.atualizar(INDICADOR,100)
        with self.assertRaises(ValueError):
            est.atualizar(INDICADOR,99)

    def test_parametros_invalidos(self):
        for n,ms in ((0,200),(3,-1)):
            with self.subTest(n=n,ms=ms):
                with self.assertRaises(ValueError):
                    EstabilizadorGestos(n,ms)

    def test_estabilizador_nao_invoca_comandos(self):
        est=EstabilizadorGestos(min_quadros=1,min_milisegundos=0)
        self.assertEqual(est.atualizar(PINCA,0),PINCA)
        self.assertFalse(hasattr(est,'executar_comando'))


if __name__=='__main__':
    unittest.main()
