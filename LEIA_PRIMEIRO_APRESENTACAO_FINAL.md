# A.R.C. NAV — Atualização da apresentação final (16 slides)

## O que esta atualização modifica

Substitui as 8 páginas fictícias do visualizador OpenCV do Desafio 13 pelos **16 slides reais** de `ARC_NAV_ApresentacaoFinal.pptx`, incluindo um painel de lembretes extraídos das notas de cada slide. O conteúdo da apresentação é renderizado localmente; **não é necessário abrir o PowerPoint para executar o A.R.C.**

A classificação de gestos e a captura de webcam NÃO foram alteradas. Modificações: `src/navigation/content.py`, `controller.py`, `renderer.py`, `runner.py`; novo conteúdo em `assets/apresentacao/`; e um arquivo de testes.

O `.pptx` original foi preservado como material editável em `assets/apresentacao/ARC_NAV_ApresentacaoFinal.pptx`. Os arquivos JPEG dos 16 slides são a versão exibida no programa e precisam permanecer na pasta `assets/`.

## Instalar sobre seu ARC-FIRST no Windows

1. **Feche o A.R.C.**, incluindo todas as janelas de câmera.
2. Faça uma cópia de segurança da pasta `ARC-FIRST` (ou salve um commit no Git).
3. Extraia o ZIP desta atualização.
4. Copie `src/`, `assets/` e `tests/` da atualização para a **raiz** da sua pasta `ARC-FIRST`, permitindo mesclar pastas e substituir os arquivos correspondentes.
5. **Não remova** `.venv`, `.git`, `models`, `evidencias`, nem substitua o restante de seu projeto.

> **Compatibilidade:** esta atualização foi construída e testada com a versão OpenCV/Pillow do A.R.C. NAV entregue no Desafio 13, que usa `src/navigation/runner.py`. Se o seu programa estiver usando a versão Tkinter antiga (`src/ui/nav_app.py`), mantenha o backup: será necessário adaptar o ponto de entrada para esta atualização.

Abra o terminal PowerShell no VS Code, na raiz do A.R.C.:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src\main.py --modo nav --demo
```

Resultado obtido no ambiente de desenvolvimento utilizado para preparar esta atualização: **128 testes automatizados aprovados**, sendo 118 anteriores e 10 testes próprios da apresentação. A webcam e a projeção em dois monitores ainda precisam ser verificadas no seu notebook.

Se a prévia estiver correta, rode com a webcam:

```powershell
.\.venv\Scripts\python.exe src\main.py --modo nav
```

## Controles gestuais e teclas de contingência

| Gesto | Função na apresentação final | Atalho |
|---|---|---|
| Mão aberta | Ativar comandos gestuais | `O` |
| Punho fechado | Bloquear comandos | `F` |
| Indicador | Slide seguinte | `1` |
| Dois dedos em V | Slide anterior | `2` |
| Três dedos | Alternar modo foco dentro do visualizador | `3` |
| Pinça | Quando o slide contém evidência visual: abrir/fechar imagem em destaque. Nos demais: ampliar/restaurar o slide | `P` |
| Polegar | Alternar entre lembretes curtos e notas do apresentador | `T` |

### Teclas auxiliares

- `E`: abrir/fechar uma **segunda janela de projeção** que mostra SOMENTE o slide ou a imagem destacada, sem lembretes, painel de webcam ou dados de gesto.
- `G`: com a projeção aberta, alternar tela cheia da janela de projeção.
- `C`: se o slide tiver mais de uma imagem e a pinça estiver em destaque, trocar para a próxima imagem (slide 8 possui duas imagens).
- `R`: reiniciar a apresentação no slide 1.
- `S`: salvar captura do painel do apresentador em `evidencias/`.
- `L`: exportar CSV do histórico de comandos.
- `Q` / `Esc`: encerrar.

Para realizar novamente o **mesmo gesto**, relaxe/recolha a mão brevemente antes de repetir. A barreira temporal do Desafio 13 continua ativa.

## Como apresentar ao professor com lembretes privados

**Recomendação: usar notebook + projetor/segunda tela no modo Estender.**

1. Conecte o projetor/TV e use `Win + P` → **Estender**. **Não use Duplicar**, pois esse modo pode expor os lembretes.
2. Inicie o A.R.C. NAV com webcam.
3. Pressione `E` para abrir a janela `A.R.C. NAV | PROJECAO (sem notas)`.
4. Arraste essa segunda janela para a tela do projetor e pressione `G` nela para tela cheia.
5. Mantenha o painel principal no notebook. Nele, seus **três lembretes curtos por slide** estarão visíveis; use o polegar para ver o comentário completo extraído/adaptado do PowerPoint.
6. Faça a apresentação por gestos. A imagem projetada acompanhará o avanço/retorno e, ao detectar pinça, poderá entrar em foco.

Se você transmitir a tela do notebook em vez da janela de projeção (por Meet, Discord etc.), **os lembretes poderão aparecer para o público**. Compartilhe somente a segunda janela de projeção.

## Pinça em slides com evidência visual

- Slide 7: diagrama de arquitetura
- Slide 8: duas capturas do rastreamento (após abrir a pinça, pressione `C` para alternar)
- Slide 9: captura de análise geométrica
- Slide 11: captura do reconhecimento experimental
- Slide 12: captura da pinça corrigida
- Slide 14: captura da interface A.R.C. NAV

Nos outros slides, a pinça faz zoom do slide inteiro. A navegação sempre mantém a posição da apresentação, e passar para outra página fecha o destaque anterior.

## Organização dos arquivos

```text
ARC-FIRST/
├── src/navigation/
│   ├── content.py        # carregamento dos 16 slides
│   ├── controller.py     # mapa gesto→ação e foco da imagem
│   ├── renderer.py       # painel do apresentador + projeção limpa
│   └── runner.py         # webcam, janelas, atalhos e logs
├── assets/apresentacao/
│   ├── manifesto.json    # títulos, notas e lembretes
│   ├── ARC_NAV_ApresentacaoFinal.pptx  # apresentação original
│   ├── slides/            # 16 JPEGs para exibição
│   └── foco/              # imagens em destaque para a pinça
└── tests/test_apresentacao_final_nav.py
```

Para **modificar os lembretes**, edite os campos `lembretes` e `nota` do respectivo slide no arquivo `assets/apresentacao/manifesto.json` (JSON UTF-8). Para substituir a arte dos slides depois de alterar o PowerPoint, exporte novamente cada slide como imagem e substitua os JPEGs de `assets/apresentacao/slides/`, mantendo a numeração de `slide_01.jpg` a `slide_16.jpg` e o formato 16:9.

## Integração direta com Microsoft PowerPoint

É **tecnicamente possível** controlar uma apresentação aberta no PowerPoint de Windows pelo mecanismo COM (por exemplo, com `pywin32` e os métodos SlideShowView.Next/Previous), mas esta atualização **não usa essa integração**. Para a defesa do projeto, o visualizador local é mais previsível: não depende de versão do Office, mantém os lembretes do próprio A.R.C. e permite abrir as imagens de evidência com a pinça. O controle do PowerPoint externo poderia ser acrescentado futuramente como módulo opcional, sem substituir o modo atual.

## Limitações importantes

- A versão dos slides importada é uma **imagem estática** de cada página. Elementos editáveis e animações do PowerPoint não são executados no visualizador; o `.pptx` original está incluído para edição.
- Os resultados dos testes automatizados não substituem o teste com a sua webcam, iluminação, monitor externo e gestos reais.
- As notas no painel do apresentador não são secretas se você projetar a janela errada.
- A importação não altera ou elimina o repositório Git existente nem substitui as evidências já coletadas.
