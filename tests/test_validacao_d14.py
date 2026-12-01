"""Desafio 14: regressões e métricas honestas de uma amostra manual."""
import csv
import tempfile
import unittest
from pathlib import Path
import sys

sys.path.insert(0,str(Path(__file__).resolve().parents[1] / 'src'))
from validation.trials import gerar_modelo, avaliar, COLUNAS, GESTOS
from navigation.controller import ControleNav
from recognition.gestures import MAO_ABERTA, INDICADOR, DOIS_DEDOS, SEM_MAO

class PlanilhaD14Test(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.arquivo=Path(self.tmp.name)/'registro.csv'
        gerar_modelo(self.arquivo)

    def ler(self):
        with self.arquivo.open(encoding='utf-8-sig',newline='') as f:
            r=csv.DictReader(f,delimiter=';')
            return list(r),r.fieldnames

    def salvar(self,rows,cols):
        with self.arquivo.open('w',encoding='utf-8-sig',newline='') as f:
            w=csv.DictWriter(f,fieldnames=cols,delimiter=';')
            w.writeheader();w.writerows(rows)

    def test_cria_35_tentativas_e_sete_gestos(self):
        rows,cols=self.ler()
        self.assertEqual(len(rows),35)
        self.assertEqual(cols,list(COLUNAS))
        self.assertEqual({r['gesto_esperado'] for r in rows},{x[0] for x in GESTOS})
        self.assertTrue(all(not r['gesto_observado'] and not r['origem'] for r in rows))

    def test_arquivo_existente_nao_pode_ser_sobrescrito(self):
        with self.assertRaises(FileExistsError):gerar_modelo(self.arquivo)

    def test_sem_tentativas_registradas_nao_calcula_taxa(self):
        d=avaliar(self.arquivo)
        self.assertEqual(d['planejadas'],35)
        self.assertIsNone(d['taxa_acerto_webcam'])
        self.assertEqual(d['webcam_validas'],0)

    def test_acerto_e_erro_em_webcam_separados(self):
        rows,cols=self.ler()
        rows[0]['gesto_observado']='MAO_ABERTA';rows[0]['origem']='webcam'
        rows[1]['gesto_observado']='PUNHO_FECHADO';rows[1]['origem']='WEBCAM'
        self.salvar(rows,cols)
        d=avaliar(self.arquivo)
        self.assertEqual(d['webcam_validas'],2)
        self.assertEqual(d['acertos_reconhecimento'],1)
        self.assertEqual(d['taxa_acerto_webcam'],50.0)
        self.assertEqual(d['confusoes']['MAO_ABERTA -> PUNHO_FECHADO'],1)

    def test_preenchimento_demonstracao_nao_influencia_taxa(self):
        rows,cols=self.ler();rows[0]['gesto_observado']='MAO_ABERTA';rows[0]['origem']='teclado'
        self.salvar(rows,cols)
        d=avaliar(self.arquivo)
        self.assertEqual(d['somente_teclado_ou_demo'],1)
        self.assertIsNone(d['taxa_acerto_webcam'])

    def test_origem_ausente_nao_vira_webcam(self):
        rows,cols=self.ler();rows[0]['gesto_observado']='MAO_ABERTA';self.salvar(rows,cols)
        d=avaliar(self.arquivo)
        self.assertEqual(d['origem_nao_informada_ou_invalida'],1)
        self.assertIsNone(d['taxa_acerto_webcam'])

    def test_acao_apenas_quando_explicitamente_preenchida(self):
        rows,cols=self.ler()
        rows[0].update(gesto_observado='MAO_ABERTA',origem='webcam',acao_observada='ativar')
        rows[1].update(gesto_observado='MAO_ABERTA',origem='webcam',acao_observada='bloquear')
        self.salvar(rows,cols)
        d=avaliar(self.arquivo)
        self.assertEqual(d['acoes_avaliadas_webcam'],2)
        self.assertEqual(d['acoes_corretas_webcam'],1)
        self.assertEqual(d['taxa_acao_webcam'],50.0)

    def test_acao_nao_preenchida_nao_conta_como_falha(self):
        rows,cols=self.ler()
        rows[0].update(gesto_observado='MAO_ABERTA',origem='webcam')
        self.salvar(rows,cols)
        self.assertIsNone(avaliar(self.arquivo)['taxa_acao_webcam'])

    def test_aceita_rotulo_v_da_interface(self):
        rows,cols=self.ler()
        r=next(r for r in rows if r['gesto_esperado']=='DOIS_DEDOS')
        r.update(gesto_observado='DOIS DEDOS (V)',origem='webcam')
        self.salvar(rows,cols)
        self.assertEqual(avaliar(self.arquivo)['acertos_reconhecimento'],1)

    def test_ids_duplicados_sao_rejeitados(self):
        rows,cols=self.ler();rows[1]['tentativa']=rows[0]['tentativa']
        self.salvar(rows,cols)
        with self.assertRaises(ValueError):avaliar(self.arquivo)

    def test_codigo_de_gesto_inexistente_e_rejeitado(self):
        rows,cols=self.ler();rows[0]['gesto_esperado']='SUPER_GESTO'
        self.salvar(rows,cols)
        with self.assertRaises(ValueError):avaliar(self.arquivo)

    def test_acao_esperada_incompativel_e_rejeitada(self):
        rows,cols=self.ler();rows[0]['acao_esperada']='voltar'
        self.salvar(rows,cols)
        with self.assertRaises(ValueError):avaliar(self.arquivo)

    def test_csv_sem_cabecalho_necessario_e_rejeitado(self):
        self.arquivo.write_text('tentativa;gesto_esperado\nT01;MAO_ABERTA\n',encoding='utf-8')
        with self.assertRaises(ValueError):avaliar(self.arquivo)

    def test_intervalo_invalido_gera_erro(self):
        with self.assertRaises(ValueError):gerar_modelo(Path(self.tmp.name)/'x.csv',0)

class EstabilidadeD14Test(unittest.TestCase):
    def test_timestamps_regressivos_nao_geram_acao_indevida(self):
        nav=ControleNav()
        nav.receber(MAO_ABERTA,MAO_ABERTA,100)
        with self.assertRaises(ValueError):nav.receber(INDICADOR,INDICADOR,90)
        self.assertEqual(nav.estado.pagina,0)

    def test_reiniciar_temporal_permite_novo_ciclo(self):
        nav=ControleNav()
        nav.receber(MAO_ABERTA,MAO_ABERTA,0)
        nav.receber(INDICADOR,INDICADOR,900)
        nav.reiniciar_temporal()
        nav.receber(INDICADOR,INDICADOR,10)
        self.assertEqual(nav.estado.pagina,2)

    def test_persistencia_sem_liberacao_nao_gera_multiplos_avancos(self):
        nav=ControleNav(); nav.receber(MAO_ABERTA,MAO_ABERTA,0)
        for instante in range(900,9000,100):nav.receber(INDICADOR,INDICADOR,instante)
        self.assertEqual(nav.estado.pagina,1)

    def test_ausencia_curta_de_mao_nao_rearma(self):
        nav=ControleNav()
        nav.receber(MAO_ABERTA,MAO_ABERTA,0)
        nav.receber(INDICADOR,INDICADOR,1000)
        nav.receber(None,SEM_MAO,1200)
        nav.receber(None,SEM_MAO,1300)
        nav.receber(INDICADOR,INDICADOR,1600)
        self.assertEqual(nav.estado.pagina,1)

    def test_sem_mao_periodo_suficiente_rearma_um_avanco(self):
        nav=ControleNav()
        nav.receber(MAO_ABERTA,MAO_ABERTA,0)
        nav.receber(INDICADOR,INDICADOR,1000)
        nav.receber(None,SEM_MAO,1200)
        nav.receber(None,SEM_MAO,1600)
        nav.receber(INDICADOR,INDICADOR,2100)
        self.assertEqual(nav.estado.pagina,2)

if __name__ == '__main__':unittest.main()
