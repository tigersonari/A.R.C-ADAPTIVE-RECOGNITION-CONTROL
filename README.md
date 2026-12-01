# A.R.C. NAV — Adaptive Recognition & Control

**Prova de conceito para navegação sem contato em conteúdos digitais por webcam.**
Projeto de Estágio Supervisionado — Sistemas de Informação, UNITINS — 2026.

## 1. O que está implementado

- Captura contínua por câmera com OpenCV.
- Rastreamento de **uma mão**, com **21 landmarks** pelo MediaPipe Hand Landmarker.
- Características geométricas: coordenadas normalizadas, distâncias, posições dos dedos e tratamento temporal.
- **Sete gestos**: mão aberta, punho, indicador, V, três dedos, pinça e polegar.
- Módulo **A.R.C. NAV**, com **16 slides da apresentação final** em visualizador local, sem automatizar o PowerPoint externo.
- **Lembretes e notas** apenas no painel do apresentador. **Projeção separada** sem notas/webcam.
- **Pinça contextual**: destaca a imagem em slides com evidências; caso contrário amplia/restaura o slide.
- Proteção contra repetição de gestos, mapeamento de comandos e registro de sessões em CSV.
- Testes automatizados e instrumentos de validação prática dos Desafios 14 e 15.

## 2. Requisitos (Windows 10/11)

Python **3.11** de 64 bits, webcam funcional, acesso à internet para instalação inicial de pacotes e para baixar o modelo oficial (se ausente), e VS Code opcional. Não instale `opencv-python` em paralelo com `opencv-contrib-python`.

Abra **a pasta raiz** no VS Code, não a pasta `src`.

```powershell
py -3.11 --version
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe scripts\verificar_ambiente.py
```

Se o script indicar modelo pendente:

```powershell
.\.venv\Scripts\python.exe scripts\baixar_modelo.py
```

**Não copie a `.venv` de outro computador.** No GitHub, o modelo `models/hand_landmarker.task` e o arquivo privado da apresentação não devem ser enviados automaticamente.

## 3. Execução

```powershell
# Testes automatizados, sem webcam física
.\.venv\Scripts\python.exe -m unittest discover -s tests -v

# Etapas independentes de captura e reconhecimento
.\.venv\Scripts\python.exe src\main.py --modo camera
.\.venv\Scripts\python.exe src\main.py --modo maos
.\.venv\Scripts\python.exe src\main.py --modo analise
.\.venv\Scripts\python.exe src\main.py --modo gestos

# Apresentação final: 16 slides (primeiro testar sem webcam)
.\.venv\Scripts\python.exe src\main.py --modo nav --demo

# Apresentação com gestos reais
.\.venv\Scripts\python.exe src\main.py --modo nav
```

Para câmera externa, acrescente `--camera 1` (ou o índice correspondente). Para desativar espelhamento, use `--sem-espelho`.

**Atalhos Windows:** `EXECUTAR_TESTES_FINAIS.bat` executa os testes; `INICIAR_APRESENTACAO_FINAL.bat` inicia o NAV com webcam. Ambos exigem a `.venv` configurada.

## 4. Mapa dos comandos

| Configuração | Ação no visualizador | Tecla para simulação |
|---|---|---|
| Mão aberta | Ativa controles gestuais | `O` |
| Punho fechado | Bloqueia controles | `F` |
| Indicador | Próximo slide | `1` |
| Indicador + médio (V) | Slide anterior | `2` |
| Três dedos | Ativa/desativa modo foco | `3` |
| Pinça | Abre/fecha imagem de evidência ou amplia/restaura o slide | `P` |
| Polegar | Mostra/oculta notas do apresentador | `T` |

A aplicação inicia **bloqueada**. Ative com mão aberta (ou tecla `O`). Faça um gesto, espere a estabilidade, solte a pose antes de repetí-la. A ação **não deve disparar várias vezes** enquanto a mesma configuração permanece sustentada.

Outras teclas: `E` abre/fecha a janela de projeção; `G` alterna tela cheia da projeção; `C` alterna entre duas imagens focadas no mesmo slide; `R` reinicia na primeira página; `S` salva print; `L` exporta CSV dos comandos; `Q` ou `Esc` encerra. A janela de projeção é separada das notas. Para projetor, selecione **Win + P → Estender**, mova a janela de projeção para a segunda tela e pressione `G`.

**Importante:** as teclas simulam ações; para medir *reconhecimento real*, use a webcam e identifique a origem nos registros.

## 5. Desafio 14 — Testes, correções e validação

1. Execute os testes automatizados (comando acima) e registre o resultado na pasta `evidencias/`.
2. Faça a verificação dos slides e da privacidade da projeção:

```powershell
.\.venv\Scripts\python.exe scripts\verificar_release_d15.py --com-testes
```

3. Realize **cinco tentativas reais para cada um dos sete gestos** (35 no total). Preencha **`docs/validacao_d14/REGISTRO_35_TENTATIVAS_PREENCHER.csv`**; os campos de resultados começam vazios de propósito.
4. Ao preencher, avalie (NÃO modifique o arquivo original de planejamento):

```powershell
.\.venv\Scripts\python.exe scripts\avaliar_validacao_d14.py --avaliar docs\validacao_d14\REGISTRO_35_TENTATIVAS_PREENCHER.csv
```

O resultado aparecerá em `evidencias/avaliacao_d14.json`. **Sem tentativas preenchidas, nenhuma taxa é calculada.** Registros via teclado/demo são excluídos das medidas reais.

Leia o protocolo completo em [`docs/DESAFIO_14_TESTES_VALIDACAO.md`](docs/DESAFIO_14_TESTES_VALIDACAO.md).

## 6. Desafio 15 — Consolidação e versão demonstrativa

A estrutura final e o checklist estão em [`docs/DESAFIO_15_CONSOLIDACAO.md`](docs/DESAFIO_15_CONSOLIDACAO.md). O verificador offline valida o manifesto, os **16 slides**, **900 segundos** planejados, os arquivos de imagem, as notas e a separação da projeção, mas **não substitui** um ensaio de 15 minutos com a webcam/projetor.

Para anexar os relatórios do estágio, utilize os Word dos Desafios 14 e 15 e acrescente prints reais e resultados preenchidos. **As evidências de execução offline estão identificadas como simulação**, não como acerto de classificação da webcam.

## 7. Publicação no GitHub: atenção aos arquivos privados

O diretório `assets/apresentacao/` contém a apresentação final em design Canva pago e recortes de capturas pessoais. Ele consta do `.gitignore` e **deve permanecer privado**, a menos que você verifique os direitos de redistribuição e deseje publicá-lo. Para executar os 16 slides após clonar um repositório que não contenha `assets/`, copie localmente a pasta `assets/apresentacao/` da sua cópia autorizada. O uso de `--modo nav` sem esses arquivos deve mostrar mensagem de arquivo ausente, sem interromper os outros modos.

`evidencias/` contém registros pessoais e logs, também ignorados. Você pode publicar apenas código, testes, documentação, `requirements.txt` e `scripts/`, sem `.venv`, sem `models/*.task`, sem fotos ou slides licenciados.

## 8. Limitações

A aplicação reconhece uma mão, opera no computador local e não controla diretamente o PowerPoint do Windows. Os sete gestos são reconhecidos por regras experimentais e podem ter sensibilidade a iluminação, ângulo, oclusão e velocidade. **Testes automatizados não comprovam uma taxa de acerto no mundo real**; para isso, utilize os 35 testes propostos e registre os resultados honestamente.
