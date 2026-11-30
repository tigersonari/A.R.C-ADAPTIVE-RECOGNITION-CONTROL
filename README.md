# A.R.C. — Adaptive Recognition & Control

**Protótipo de interface gestual baseada em visão computacional**  
Projeto acadêmico de Estágio Supervisionado — Sistemas de Informação | UNITINS | 2026

> **Estado do desenvolvimento:** Desafios 5 a 12 implementados e reconhecimento experimental dos sete gestos observado na webcam real; **Desafio 13 acrescenta a associação dos gestos a comandos do A.R.C. NAV**, com interface local de apresentação. A integração de comandos passou em testes simulados, mas aguarda a validação com webcam no computador da estudante.

## Sumário

1. [Visão geral e recursos](#1-visão-geral-e-recursos)
2. [Requisitos](#2-requisitos)
3. [Instalação completa no Windows](#3-instalação-completa-no-windows)
4. [Como executar a aplicação](#4-como-executar-a-aplicação)
5. [Testes automatizados](#5-testes-automatizados)
6. [Estrutura dos arquivos](#6-estrutura-dos-arquivos)
7. [Evidências e resultados](#7-evidências-e-resultados)
8. [Solução de problemas](#8-solução-de-problemas)
9. [Limitações e próximos passos](#9-limitações-e-próximos-passos)
10. [Referências](#10-referências)

## 1. Visão geral e recursos

O A.R.C. utiliza **OpenCV** para capturar frames da webcam e apresentar a interface; **MediaPipe Hand Landmarker** para detectar/rastrear uma mão e produzir **21 pontos de referência**; e rotinas próprias em **Python** para validar, normalizar e analisar coordenadas.

| Desafio | Módulo / funcionalidade | Situação observada |
|:--|:--|:--|
| **05** — Ambiente | Python 3.11, ambiente virtual, instalação e verificação de dependências | Verificado no Windows da desenvolvedora |
| **06** — Captura | Webcam em tempo real com OpenCV, modo `camera` | Validado com captura real |
| **07** — Detecção | Hand Landmarker no modo de vídeo, uma mão | Validado com uma mão detectada |
| **08** — Landmarks | Desenho dos 21 pontos e suas conexões, modo `maos` | Validado com sobreposição real |
| **09** — Coordenadas | Verificação e normalização de `x`, `y` e `z` relativas à palma | Implementado e observado em execução |
| **10** — Características | Distâncias relativas, ângulos, estimativa de dedos estendidos (inclusive polegar), filtro temporal | Testado com várias poses; sujeito a erros de perspectiva |
| **11** — Definição | Vocabulário experimental de sete gestos e seus papéis no A.R.C. NAV | Especificado em documento de planejamento |
| **12** — Reconhecimento | Classificador geométrico, estabilidade temporal e correção da pinça | As sete classes observadas em capturas da webcam; sem taxa quantitativa ainda |
| **13** — Comandos | Controlador do visualizador, modo foco, leitura ampliada, notas, feedback e proteção contra repetição | Implementado; integração de comandos testada por simulação; webcam pendente |

**Tecnologias:** Python 3.11, `opencv-contrib-python`, `mediapipe==1.2.2`, NumPy, Pillow (interface D13) e `unittest` (biblioteca padrão). O arquivo `requirements.txt` contém as restrições de versões.

O processamento das imagens da câmera ocorre localmente. O modelo `.task` é obtido pelo script na primeira configuração. Nesta cópia privada, o arquivo pode já estar incluído em `models/`.

## 2. Requisitos

- Computador **Windows 10 ou 11 (64 bits)** com **webcam** e permissão de acesso à câmera.
- **Python 3.11 (64 bits)** e Python Launcher (`py`). A versão **3.11.9** foi utilizada na validação inicial.
- Terminal PowerShell do VS Code, PowerShell do Windows ou CMD (os comandos abaixo são de **PowerShell**).
- Acesso à internet **na primeira instalação** para instalar bibliotecas e baixar o modelo oficial.
- Espaço suficiente para instalar as bibliotecas e o modelo.

**Importante:** não instale o programa dentro da pasta `.venv` e não execute os comandos a partir de `src`. Abra no VS Code **a pasta raiz**, que contém `README.md`, `requirements.txt`, `scripts/` e `src/`.

## 3. Instalação completa no Windows

### 3.1. Baixe e abra o projeto

1. No GitHub, selecione **Code → Download ZIP** e extraia o arquivo; alternativamente, clone o repositório com Git.
2. No VS Code, clique em **Arquivo → Abrir Pasta** e selecione a pasta extraída, onde aparece `requirements.txt`.
3. Clique em **Terminal → Novo Terminal** e use o PowerShell. Os comandos a seguir devem ser executados **nessa pasta**.

### 3.2. Verifique o Python

```powershell
py --list
py -3.11 --version
```

O segundo comando deve responder `Python 3.11.x`.

Se aparecer `No suitable Python runtime found`, instale o Python 3.11 sem remover outras versões:

```powershell
winget install --id Python.Python.3.11 -e
```

Feche e reabra o terminal antes de repetir `py -3.11 --version`.

### 3.3. Crie o ambiente virtual

```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe --version
```

O diretório `.venv` será criado localmente. **Não é necessário ativá-lo**, porque os comandos usam diretamente seu executável Python. Isso evita bloqueios de execução de scripts do PowerShell.

### 3.4. Instale as dependências

```powershell
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
```

A instalação deve terminar sem erros; o `requirements.txt` instala as bibliotecas de processamento e rastreamento. Não instale `opencv-python` em paralelo com `opencv-contrib-python` sem necessidade, pois ambos fornecem `cv2`.

### 3.5. Verifique as bibliotecas

```powershell
.\.venv\Scripts\python.exe scripts\verificar_ambiente.py
```

Espere linhas `[OK]` para OpenCV, MediaPipe, NumPy e importação das APIs principais. **Antes do download do modelo**, a indicação `[PENDENTE] Modelo de mao` é normal e não significa que as bibliotecas falharam.

### 3.6. Baixe o modelo Hand Landmarker

```powershell
.\.venv\Scripts\python.exe scripts\baixar_modelo.py
```

O script baixa o modelo oficial do Google AI Edge e o grava em `models/hand_landmarker.task`. Se a cópia local já contiver esse arquivo, não é necessário baixá-lo novamente. Para publicar o código no GitHub, o arquivo `.task` está ignorado pelo Git.

**Verifique novamente:**

```powershell
.\.venv\Scripts\python.exe scripts\verificar_ambiente.py
```

Desta vez, deve aparecer `[OK] Modelo localizado: hand_landmarker.task (...)`.

> **Por que o modelo não está no GitHub?** É um arquivo externo de inferência que pode ser obtido novamente pelo script, por isso `models/*.task` consta no `.gitignore`.

## 4. Como executar a aplicação

Abra o terminal na raiz do projeto. Os modos anteriores continuam independentes, e o NAV foi acrescentado:

| Modo | Comando | O que aparece |
|:--|:--|:--|
| **Captura** (D6) | `.\.venv\Scripts\python.exe src\main.py --modo camera` | Vídeo da webcam, FPS e indicação de captura. Não executa detecção; `Mãos: 0` é esperado. |
| **Mãos** (D7–D8) | `.\.venv\Scripts\python.exe src\main.py --modo maos` | Mão detectada, 21 landmarks e conexões sobre os frames. |
| **Análise** (D9–D10) | `.\.venv\Scripts\python.exe src\main.py --modo analise` | Landmarks, escala relativa da palma, distâncias e estimativa dos cinco dedos (`POL`, `IND`, `MED`, `ANE`, `MIN`). |
| **Gestos** (D12) | `.\.venv\Scripts\python.exe src\main.py --modo gestos` | Classificação das sete poses, sem comandos. |
| **NAV demo** (D13) | `.\.venv\Scripts\python.exe src\main.py --modo nav --demo` | Visualizador controlado por teclado, sem câmera. |
| **NAV webcam** (D13) | `.\.venv\Scripts\python.exe src\main.py --modo nav` | Reconhecimento das poses e execução dos comandos no visualizador. |

**Teste por etapas:**

**Etapa A — Webcam:**

```powershell
.\.venv\Scripts\python.exe src\main.py --modo camera
```

**Etapa B — Detecção e 21 pontos:**

```powershell
.\.venv\Scripts\python.exe src\main.py --modo maos
```

**Etapa C — Coordenadas e características:**

```powershell
.\.venv\Scripts\python.exe src\main.py --modo analise
```

**Etapa D — Desafio 12: classificar gestos (SEM executar comandos):**

```powershell
.\.venv\Scripts\python.exe src\main.py --modo gestos
```

O painel do modo `gestos` exibe `Candidato`, `Estavel` e a distância da pinça. Uma classe só se torna estável após pelo menos 6 quadros e 350 ms sem mudar. A classificação pode falhar por oclusão, ângulo ou iluminação: confira as sete poses de acordo com `GUIA_TESTES_DESAFIO_12.md`. A tecla `S` salva a imagem com o painel e `Q` encerra. Esta etapa **NÃO altera apresentações nem executa comandos do NAV**.

### Etapa E — Desafio 13: comandos no visualizador local

```powershell
# Primeiro valide a interface sem webcam
.\.venv\Scripts\python.exe src\main.py --modo nav --demo

# Depois execute o reconhecimento real + comandos
.\.venv\Scripts\python.exe src\main.py --modo nav
```

O A.R.C. NAV possui oito páginas de conteúdo de demonstração e **não opera o PowerPoint nem aplicativos externos**. As funções são:

| Gesto | Tecla equivalente em `--demo` | Resultado local |
|---|---|---|
| Mão aberta | `O` | Ativa controles |
| Punho fechado | `F` | Bloqueia controles |
| Indicador | `1` | Próxima página |
| Dois dedos (V) | `2` | Página anterior |
| Três dedos | `3` | Alterna modo foco, sem mudar a página |
| Pinça | `P` | Amplia/restaura leitura, sem mudar a página |
| Polegar | `T` | Exibe/oculta notas, sem mudar a página |

**No NAV:** `S` salva uma captura da interface; `L` exporta log CSV distinguindo eventos da webcam dos eventos simulados por teclado; `Q` encerra. Comandos de conteúdo exigem controles ativados. Um gesto sustentado não deve repetir ações continuamente; para repetir a mesma pose, é necessária liberação temporária da mão.

Leia `docs/GUIA_TESTES_E_EVIDENCIAS_D13.md` antes de registrar resultados, especialmente sobre a diferença entre teste simulado e teste na webcam real.

Na janela do aplicativo:

- **S:** salva o frame anotado como `evidencias/arc_<modo>_AAAAMMDD_HHMMSS.png`.
- **Q** ou **Esc:** encerra a aplicação e libera a câmera.
- **Movimente a mão** diante da webcam para verificar o acompanhamento dos pontos e a atualização das medidas.

Opções adicionais:

```powershell
# Quando a câmera padrão (índice 0) não abre
.\.venv\Scripts\python.exe src\main.py --modo analise --camera 1

# Exibir a imagem sem espelhamento horizontal
.\.venv\Scripts\python.exe src\main.py --modo analise --sem-espelho
```

**Atalhos do Windows:** `INICIAR_CAMERA.bat` e `INICIAR_LANDMARKS.bat` executam os modos respectivos após a instalação. O modo `analise` é iniciado pelo terminal, como acima.

### Como interpretar o modo `analise`

- **`Mãos: 1 | Pontos: 21`:** uma mão detectada e o esqueleto desenhado.
- **`Escala palma`:** largura relativa usada para normalizar as coordenadas; não é uma medida em centímetros.
- **`Dist. polegar-indicador`:** distância relativa entre os landmarks 4 e 8; em geral, diminui quando as pontas se aproximam.
- **`Dist. indicador-mindinho`:** distância relativa entre os landmarks 8 e 20.
- **`Polegar: ESTENDIDO/RECOLHIDO`:** estimativa geométrica baseada em suas articulações.
- **`POL, IND, MED, ANE, MIN`:** dedos estimados como estendidos, **não** nomes de gestos reconhecidos.

As medidas e as estimativas podem sofrer variações por perspectiva, oclusão, iluminação e posição da mão. Um filtro temporal usa uma janela de cinco quadros para estabilizar a indicação de extensão.

## 5. Testes automatizados

O projeto usa testes `unittest` para verificar câmera simulada, integração, desenho dos landmarks, validação/normalização, características, extensão do polegar e a **classificação experimental do Desafio 12**.

Execute na raiz:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Resultado da versão atual do código na verificação de desenvolvimento (incluindo o D13):**

```text
Ran 118 tests in ...s

OK
```

O número de segundos pode variar. Caso altere o código, teste novamente e verifique se continua com `OK`.

**Registro de validação:** uma versão inicial de 13 testes foi executada no Windows da desenvolvedora, com `OK`; os conjuntos de 47, 79 e 118 testes foram verificados em ambiente de desenvolvimento. As sete classes do D12 foram observadas em capturas reais enviadas pela estudante, mas os testes de integração dos comandos do D13 são simulados e ainda não comprovam seu funcionamento pela webcam física. A aprovação dos testes automatizados não elimina a necessidade de verificar a webcam real.

## 6. Estrutura dos arquivos

```text
ARC/
├── README.md                        # Instruções gerais (este documento)
├── requirements.txt                 # Dependências
├── .gitignore                       # Proteção de arquivos locais/pessoais
├── INICIAR_CAMERA.bat               # Atalho para o modo camera
├── INICIAR_LANDMARKS.bat            # Atalho para o modo maos
├── scripts/
│   ├── verificar_ambiente.py        # Diagnóstico do ambiente
│   └── baixar_modelo.py             # Download do modelo externo
├── src/
│   ├── main.py                      # Aplicação e argumentos da linha de comando
│   ├── config.py                    # Configurações e caminhos
│   ├── capture/camera.py            # Webcam
│   ├── tracking/hand_tracker.py     # MediaPipe Hand Landmarker
│   ├── ui/landmarks.py              # Esqueleto e indicadores do frame
│   ├── ui/analysis.py               # Painel de análise geométrica
│   ├── ui/gestures.py               # Painel de classificação D12
│   ├── recognition/
│   │   ├── gestures.py              # Regras das sete classes
│   │   └── stability.py             # Confirmação após estabilidade
│   ├── navigation/                 # D13: comandos e interface própria
│   │   ├── controller.py            # Estado da navegação e proteção contra repetição
│   │   ├── content.py               # Oito páginas com notas editáveis
│   │   ├── renderer.py              # Interface visual OpenCV/Pillow
│   │   └── runner.py                # Integração da webcam com comandos
│   └── processing/
│       ├── coordinates.py           # Normalização de landmarks
│       ├── features.py              # Medidas e estimativas de dedos
│       └── temporal.py              # Suavização da estimativa
├── models/
│   └── LEIA-ME.txt                  # O .task é baixado localmente
├── evidencias/                      # Fotos da validação local (ignoradas no Git)
├── GUIA_EVIDENCIAS.md              # Registro e orientações para evidências
├── GUIA_TESTES_DESAFIO_12.md       # Procedimento de 35 tentativas reais
├── REGISTRO_TESTES_D12.csv          # Tabela em branco para resultados reais
├── docs/                            # Matriz e guia de evidências do D13
└── tests/                           # 118 testes automatizados
```

## 7. Evidências e resultados

Nas verificações realizadas até agora:

- **D5:** Python 3.11.9; OpenCV 4.14.0.94; MediaPipe 1.2.2; NumPy 2.4.6; APIs verificadas e modelo oficial baixado.
- **D6:** webcam exibiu `CAPTURA OK`, com FPS em torno de 31,5 no registro apresentado; imagens foram salvas com `S`.
- **D7 e D8:** detecção de uma mão e sobreposição de **21 landmarks**, aproximadamente 31,6 FPS no registro apresentado.
- **D9 e D10:** vídeos de execução mostraram atualização de medidas geométricas e da estimativa de extensão dos dedos. Após ajustes, foram observados casos de mão aberta (`POL, IND, MED, ANE, MIN`), mão fechada (`nenhum`) e outras combinações. Isso valida os exemplos testados, **não todas as possíveis poses**.
- **Testes automatizados:** 13 testes aprovados no Windows em uma versão anterior; **47 testes anteriores**, **79 testes após a correção da pinça** e **118 testes totais** aprovados na verificação de desenvolvimento (incluindo 28 simulados do D12).
- **D12:** o classificador e o estabilizador temporal foram verificados com a webcam real; há capturas de cada um dos sete gestos em estado estável, incluindo a pinça após uma correção. Ainda não há taxa quantitativa de acerto.
- **D13:** controlador de comandos e visualizador local com foco, ampliação e notas testados em simulação; resta confirmar gesto→ação na webcam da estudante.

**Privacidade:** os prints originais podem mostrar o rosto e o ambiente da desenvolvedora. Para evitar a publicação acidental dessas imagens em repositórios públicos, o `.gitignore` impede o envio automático de imagens e vídeos em `evidencias/`. Não publique imagens de outras pessoas sem permissão; se desejar disponibilizar evidências, selecione e edite previamente versões apropriadas.

## 8. Solução de problemas

| Problema | Como resolver |
|:--|:--|
| `No suitable Python runtime found` | Use `py --list`; instale o Python 3.11 e abra novo terminal. |
| `python` errado ou bibliotecas ausentes | Use **sempre** `.\.venv\Scripts\python.exe` e reinstale com `-m pip install -r requirements.txt`. |
| `ModuleNotFoundError` | Verifique se a instalação terminou e se o ambiente virtual foi criado na pasta correta. |
| `Modelo nao encontrado` | Execute `scripts\baixar_modelo.py` ou salve manualmente `hand_landmarker.task` em `models/`. |
| Webcam não abre | Feche Meet/Zoom/Teams, permita o uso da câmera no Windows e tente `--camera 1`. |
| Janela não aparece ou fecha logo | Execute pelo terminal do VS Code para visualizar o erro; use o Windows com ambiente gráfico. |
| `Mãos: 0` em `camera` | Normal: este modo **não executa** a detecção. |
| `Mãos: 0` em `maos` / `analise` | Mostre a palma inteira, aumente a iluminação e diminua movimentos bruscos. |
| Estimativa dos dedos incorreta | Verifique se os 21 pontos acompanham a mão; teste outra orientação e evite oclusões; critérios ainda experimentais. |
| Avisos `W0000` do MediaPipe | Podem ser avisos internos; se a câmera funciona e há landmarks, não indicam necessariamente falha. |
| PowerShell bloqueia `Activate.ps1` | Não precisa ativar: use o caminho direto `.\.venv\Scripts\python.exe`. |

## 9. Limitações e próximos passos

**Limitações atuais:** rastreamento inicialmente de **uma mão**, análise heurística de extensão, medições relativas sem escala física e dependência da qualidade dos landmarks. Não há treinamento de modelo próprio, banco de dados, backend, controle de aplicações externas nem recursos 3D de interação espacial.

**Marco de desenvolvimento:** o Desafio 13 associa sete gestos reconhecidos a operações do visualizador local, sem interface 3D. Os comandos são demonstráveis em modo simulado, e sua confiabilidade na webcam real deve ser testada antes de declarar o desafio totalmente validado. O Desafio 14 será dedicado às medições e correções.

## 10. Referências

- [Google AI Edge — Hand Landmarker para Python](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker/python)
- [MediaPipe — Modelos Hand Landmarker](https://developers.google.com/edge/mediapipe/solutions/vision/hand_landmarker)
- [OpenCV — VideoCapture](https://docs.opencv.org/4.x/d8/dfe/classcv_1_1VideoCapture.html)
- [Python 3.11 — Ambientes virtuais (`venv`)](https://docs.python.org/3.11/library/venv.html)

---

**A.R.C. — Adaptive Recognition & Control** · Desenvolvimento incremental de uma prova de conceito acadêmica em visão computacional.


## Ajuste experimental da pinça — Desafio 12

Na avaliação com a webcam da estudante, seis classes foram reconhecidas, mas a pinça não foi confirmada. A regra original impunha condições geométricas simultâneas rígidas. Esta revisão flexibiliza os limites e passa a mostrar no modo `gestos` um **diagnóstico da pinça**.

O painel agora exibe `Dist. pinça`, `Pinça geométrica: SIM/NÃO` e o motivo (`pontas afastadas`, `contato perto da palma`, `indicador perto da base` ou `polegar perto da base`). Os valores são **relativos à palma**, não centímetros.

Teste com as pontas do polegar e do indicador encostadas, mantendo o contato à frente da palma e a mão inteira enquadrada. Se aparecer `Pinça geométrica: SIM`, mas `Estável: AGUARDANDO`, mantenha a posição por pelo menos 350 ms / 6 quadros. Se aparecer `NÃO`, salve um frame com **S** e registre o motivo.

**Importante:** após o ajuste, uma captura real da estudante mostrou `PINCA` tanto como candidato quanto como gesto estável. Essa observação pontual não representa uma taxa de acerto em ensaios repetidos. Os comandos só foram acrescentados no Desafio 13.
