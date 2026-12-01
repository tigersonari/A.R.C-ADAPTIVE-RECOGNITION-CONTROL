"""Cria protocolo sem respostas ou avalia CSV preenchido por webcam real."""
import argparse
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))
from validation.trials import gerar_modelo, avaliar

def main():
    p=argparse.ArgumentParser(description='A.R.C. NAV — D14, avaliação de tentativas registradas')
    mx=p.add_mutually_exclusive_group(required=True)
    mx.add_argument('--criar-modelo', type=Path, metavar='REGISTRO.csv')
    mx.add_argument('--avaliar', type=Path, metavar='REGISTRO.csv')
    p.add_argument('--saida', type=Path, help='JSON de evidências (padrão evidencias/avaliacao_d14.json)')
    args=p.parse_args()
    try:
        if args.criar_modelo:
            x=gerar_modelo(args.criar_modelo)
            print(f'Modelo criado: {x}. 35 tentativas ainda NAO realizadas. Preencha com resultados reais.')
            return 0
        res=avaliar(args.avaliar)
        destino=args.saida or ROOT/'evidencias'/'avaliacao_d14.json'
        destino.parent.mkdir(parents=True,exist_ok=True)
        destino.write_text(json.dumps(res,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
        print(f"Tentativas planejadas: {res['planejadas']}")
        print(f"Registradas com reconhecimento pela webcam: {res['webcam_validas']}")
        print(f"Registros de DEMO/teclado (EXCLUIDOS): {res['somente_teclado_ou_demo']}")
        print(f"Sem origem valida (EXCLUIDOS): {res['origem_nao_informada_ou_invalida']}")
        if res['taxa_acerto_webcam'] is None:
            print('Taxa de reconhecimento: NAO CALCULADA — sem tentativas reais preenchidas.')
        else:
            print(f"Reconhecimento nesta amostra: {res['acertos_reconhecimento']}/{res['webcam_validas']} ({res['taxa_acerto_webcam']:.2f}%)")
        if res['taxa_acao_webcam'] is None:
            print('Taxa de acao: NAO CALCULADA — comandos nao registrados.')
        else:
            print(f"Execucao de comandos anotados: {res['acoes_corretas_webcam']}/{res['acoes_avaliadas_webcam']} ({res['taxa_acao_webcam']:.2f}%)")
        print(res['aviso'])
        print('JSON de evidencias:',destino)
        return 0
    except (ValueError,FileExistsError,FileNotFoundError,OSError) as exc:
        print('ERRO:',exc,file=sys.stderr)
        return 1

if __name__=='__main__':
    sys.exit(main())
