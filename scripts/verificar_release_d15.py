"""Verificação offline D15 de integridade e privacidade da projeção.

Não testa webcam física, acerto de reconhecimento ou segundo monitor.
"""
import argparse
import json
from datetime import datetime,timezone
from pathlib import Path
import subprocess
import sys

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'src'))

def verificar(com_testes=False):
    from navigation.content import PAGINAS, MANIFESTO
    from navigation.controller import ControleNav
    from navigation.renderer import desenhar_interface, renderizar_projecao
    import numpy as np
    r={
      'gerado_utc':datetime.now(timezone.utc).isoformat(timespec='seconds'),
      'verificacao':'offline (SEM camera real)',
      'manifesto':str(MANIFESTO.relative_to(ROOT)),
      'slides':len(PAGINAS),
      'tempo_estimado_s':sum(p.tempo_segundos for p in PAGINAS),
      'imagens_foco':sum(len(p.imagens_foco) for p in PAGINAS),
      'slide_com_notas':0,
      'slides_renderizados':0,
      'problemas':[],
    }
    if len(PAGINAS)!=16: r['problemas'].append('Quantidade de slides diferente de 16')
    if sum(p.tempo_segundos for p in PAGINAS)!=900: r['problemas'].append('Roteiro nao soma 900 segundos')
    nav=ControleNav();nav.comando_teclado('o')
    for i,p in enumerate(PAGINAS):
        nav.estado.pagina=i
        if not Path(p.imagem).is_file():r['problemas'].append(f'Slide {i+1}: imagem ausente')
        if p.nota and p.lembretes:r['slide_com_notas']+=1
        if len(p.lembretes)!=3:r['problemas'].append(f'Slide {i+1}: sem 3 lembretes')
        for im in p.imagens_foco:
            if not Path(im).is_file():r['problemas'].append(f'Slide {i+1}: foco ausente {im}')
        try:
            im=renderizar_projecao(nav,960,540)
            if im.shape!=(540,960,3):r['problemas'].append(f'Slide {i+1}: projeção com dimensões inválidas')
            else:r['slides_renderizados']+=1
        except (ValueError,FileNotFoundError,OSError) as exc:
            r['problemas'].append(f'Slide {i+1}: erro renderização: {exc}')
    # O painel pode conter notas, mas a projeção não deve mudar com a tecla T.
    nav.estado.pagina=0; nav.estado.notas=False
    a=renderizar_projecao(nav,960,540)
    nav.comando_teclado('t')
    b=renderizar_projecao(nav,960,540)
    r['projecao_sem_notas_privadas']=bool(np.array_equal(a,b))
    if not r['projecao_sem_notas_privadas']:r['problemas'].append('Projeção foi alterada pelas notas')
    if desenhar_interface(nav,demonstracao=True).shape!=(720,1280,3):
        r['problemas'].append('Painel do apresentador fora das dimensões previstas')
    if com_testes:
        teste=subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],
                            cwd=ROOT,text=True,capture_output=True)
        log=ROOT/'evidencias'/'d15_testes_automatizados.log'
        log.parent.mkdir(parents=True,exist_ok=True)
        log.write_text(teste.stdout+'\n'+teste.stderr,encoding='utf-8')
        r['testes_automatizados']={'codigo_saida':teste.returncode,'arquivo':str(log.relative_to(ROOT))}
        if teste.returncode!=0:r['problemas'].append('A suíte automatizada apresentou falhas')
    r['aprovado_offline']=not r['problemas']
    return r

def main():
    p=argparse.ArgumentParser(description='Verifica release D15 (offline)')
    p.add_argument('--com-testes',action='store_true')
    p.add_argument('--saida',type=Path, default=ROOT/'evidencias'/'d15_integridade_release.json')
    args=p.parse_args()
    try:r=verificar(args.com_testes)
    except (ValueError,FileNotFoundError,OSError) as exc:
        print('ERRO:',exc,file=sys.stderr);return 1
    args.saida.parent.mkdir(parents=True,exist_ok=True)
    args.saida.write_text(json.dumps(r,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print('A.R.C. NAV — Verificação OFFLINE da entrega final')
    print('Slides:',r['slides'],'| Tempo sugerido:',r['tempo_estimado_s'],'s')
    print('Slides renderizados:',r['slides_renderizados'],'| Notas:',r['slide_com_notas'])
    print('Projeção independente das notas:',r['projecao_sem_notas_privadas'])
    print('Resultado:', 'APROVADO (offline)' if r['aprovado_offline'] else 'FALHOU')
    print('Relatório:',args.saida)
    if r['problemas']:
        for e in r['problemas']:print(' -',e)
    return 0 if r['aprovado_offline'] else 1

if __name__=='__main__':
    sys.exit(main())
