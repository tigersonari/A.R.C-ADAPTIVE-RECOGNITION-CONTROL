# Evidências e verificações — A.R.C. (Desafios 5 a 10)

Documento de apoio para registrar apenas as funcionalidades realmente executadas. Os arquivos em `evidencias/` são privados e estão protegidos pelo `.gitignore`; não devem ser enviados automaticamente ao GitHub.

## Desafio 5 — Ambiente e dependências

**O que comprovar:** Python 3.11.9, OpenCV 4.14, MediaPipe 1.2.2 e NumPy 2.4.6; verificação de importações e modelo `hand_landmarker.task` disponível.

**Registros já apresentados:** screenshots do terminal com instalação e execução de `scripts/verificar_ambiente.py` e `scripts/baixar_modelo.py`.

**Título sugerido:** *Figura 1 — Verificação das bibliotecas e download do modelo Hand Landmarker.*

<<<<<<< HEAD
## Desafio 6 — Captura de vídeo
=======
## Observação
Os parágrafos acima são **modelos condicionais**. 
>>>>>>> ae41d85a5f8e4accdb9ed225f2179739a88d915f

**O que comprovar:** abertura de webcam, modo `camera`, imagem atualizada, `CAPTURA OK`, salvamento com **S** e encerramento com **Q**.

**Capturas disponíveis:** `arc_camera_20261108_004518.png` e `arc_camera_20261108_004522.png`; o indicador em uma captura exibiu ~31,5 FPS.

**Título sugerido:** *Figura 2 — Captura de vídeo em tempo real pelo A.R.C.*

## Desafio 7 — Detecção de mãos

**O que comprovar:** reconhecimento de uma mão no vídeo, com `Mãos: 1` e saída do MediaPipe.

<<<<<<< HEAD
**Captura disponível:** `arc_maos_20261108_004749.png`; o registro mostra uma mão e 21 landmarks.

**Título sugerido:** *Figura 3 — Mão detectada pelo MediaPipe Hand Landmarker.*
=======
## Correção D10 — Novo teste de estabilidade
## Observação - já foi corrijido
Registrar 3 ou 4 prints reais de `--modo analise`: palma aberta, dedos recolhidos, só indicador estendido e pinça polegar–indicador. Documentar as estimativas no painel, diferenças observadas e, se houver, classificações incorretas. Não declarar a correção validada antes dos prints/testes na webcam da estudante.
>>>>>>> ae41d85a5f8e4accdb9ed225f2179739a88d915f

## Desafio 8 — Desenho dos 21 landmarks

**O que comprovar:** pontos e conexões sobre as articulações da mão, acompanhando a imagem capturada.

**Captura disponível:** `arc_maos_20261108_004749.png`. O painel exibiu aproximadamente 31,6 FPS na imagem registrada.

**Título sugerido:** *Figura 4 — Visualização dos 21 pontos de referência sobre a mão.*

## Desafio 9 — Tratamento das coordenadas

**O que comprovar:** modo `analise`, normalização relativa à palma, atualização das distâncias entre landmarks ao movimentar a mão. Valores não correspondem a centímetros.

**Capturas disponíveis:** `arc_analise_20261108_012228.png`, `arc_analise_20261108_013943.png` e `arc_analise_20261108_015127.png`.

**Título sugerido:** *Figura 5 — Processamento das coordenadas e atualização das medidas relativas.*

## Desafio 10 — Características geométricas e polegar

**O que comprovar:** estimativa de dedos estendidos/recolhidos, filtro temporal, análise separada do polegar e observação de eventuais erros de classificação geométrica.

**Registros já apresentados:** vídeos de teste das posições aberta e fechada e de combinações como `POL, MIN` e `POL, IND`. Os arquivos PNG em `evidencias/` fornecem evidências parciais do modo `analise`; quadros dos vídeos podem complementar o relatório.

**Título sugerido:** *Figura 6 — Análise da extensão dos dedos e tratamento do polegar.*

## Testes automatizados

Na execução inicial no Windows foram apresentados 13 testes com resultado `OK`. A versão consolidada até o Desafio 10 foi verificada com **47 testes automatizados aprovados** em ambiente de desenvolvimento. Para produzir uma evidência atual no computador da estudante, executar:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Guardar screenshot do resumo `Ran 47 tests ... OK`. Não confundir os testes com câmera simulada com a validação física do equipamento.

> **Observação:** não inserir fotos de outras pessoas nem publicar evidências pessoais sem revisar o conteúdo.
