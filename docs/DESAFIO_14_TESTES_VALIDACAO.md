# DESAFIO 14 — Testes, correções e validação do A.R.C. NAV

**Objetivo:** verificar o protótipo de ponta a ponta, corrigir falhas e documentar as condições reais de funcionamento. Nesta entrega o protocolo não é tratado como executado antes do preenchimento pela estudante.

## A. O que já foi feito e pode ser demonstrado offline

- Reconstrução da versão com 16 slides, com lembretes privados e projeção separada.
- Execução da suíte unitária/integrada com **156 testes passando neste ambiente de desenvolvimento**, sendo 128 existentes e 28 novos de regressão, registro e release.
- Correção no controlador para rejeitar timestamps regressivos sem executar comandos indevidos.
- Validação antecipada de imagens de destaque: erros de arquivos ausentes são apontados na abertura, não durante a apresentação.
- Verificação do conteúdo final e isolamento das notas na projeção (`scripts/verificar_release_d15.py`).

**Limite da comprovação:** esses resultados são **offline**. O desempenho da webcam, taxa de classificação, iluminação, continuidade de FPS e funcionamento em segundo monitor só podem ser declarados depois de teste físico.

## B. Protocolo prático: 35 tentativas com a webcam

**Preparação:** execute `python src/main.py --modo nav` usando `python.exe` da `.venv`; ajuste a iluminação, deixe a câmera fixa e posicione a mão totalmente no quadro. Inicialmente use a mesma posição e a mesma pessoa (condição controlada). Mantenha cada pose até o painel reconhecer o gesto estável; depois desfaça a pose antes de repetir. Registre tentativas falhas, mesmo se ocorrerem.

Para cada gesto, faça **cinco tentativas distintas**. Os sete gestos e seus efeitos esperados:

| Gesto (`gesto_esperado`) | Ação observável (`acao_esperada`) | Preparação da condição |
|---|---|---|
| `MAO_ABERTA` | `ativar` | Começar com controles bloqueados |
| `PUNHO_FECHADO` | `bloquear` | Ativar controles primeiro |
| `INDICADOR` | `avancar` | Iniciar em página anterior à última |
| `DOIS_DEDOS` | `voltar` | Iniciar após a primeira página |
| `TRES_DEDOS` | `foco` | Registrar alternância no painel, sem mudar página |
| `PINCA` | `imagem` | Estar no slide 12 (ou outro com imagem destacável) |
| `POLEGAR` | `notas` | Verificar visibilidade das notas apenas no painel do apresentador |

**Atenção:** os comandos *ativar* e *bloquear* exigem estados iniciais diferentes. Antes de cada tentativa, prepare o estado para a ação ser observável. Se uma tentativa falhar, mantenha o registro mesmo assim.

A planilha `docs/validacao_d14/REGISTRO_35_TENTATIVAS_PREENCHER.csv` vem com 35 linhas, mas somente `tentativa`, `gesto_esperado` e `acao_esperada` estão preenchidos. Nos demais campos:

- `gesto_observado`: use o nome reconhecido na interface (`MAO_ABERTA`, `PUNHO_FECHADO`, `INDICADOR`, `DOIS_DEDOS`, `TRES_DEDOS`, `PINCA`, `POLEGAR`, ou `DESCONHECIDO`/`SEM_MAO`).
- `origem`: preencha **`webcam`** para tentativa real; `demo`/`teclado` para simulação (será excluída da precisão da webcam).
- `acao_observada`: escreva exatamente `ativar`, `bloquear`, `avancar`, `voltar`, `foco`, `imagem` ou `notas` quando ela de fato ocorreu; use `nao_ocorreu` quando não houve ação.
- `condicao`: por exemplo `luz normal / 40cm / mão direita`.
- `fps_aproximado`: valor mostrado no quadro naquela tentativa, quando disponível; não estime se não souber.
- `observacoes`: registrar atrasos, falso positivo, oclusão, distância, confusão com outras classes ou perda momentânea da mão.

**Exemplo puramente didático (NÃO é dado observado):** `T01;MAO_ABERTA;MAO_ABERTA;ativar;ativar;webcam;luz normal;27;`.

Depois da coleta:

```powershell
.\.venv\Scripts\python.exe scripts\avaliar_validacao_d14.py --avaliar docs\validacao_d14\REGISTRO_35_TENTATIVAS_PREENCHER.csv
```

O script calcula a proporção de acertos **apenas nas tentativas de webcam efetivamente preenchidas**, informa cobertura, confusões e ações. Não cria nem inventa registros.

## C. Roteiro de teste de ponta a ponta com os 16 slides

1. Iniciar NAV com controles bloqueados; tentar indicador e verificar que não avança.
2. Mostrar mão aberta e observar `CONTROLES ATIVOS`.
3. Usar indicador para avançar pelo menos três slides; V para retroceder dois.
4. Alternar três dedos para modo foco; verificar que o número do slide não muda.
5. Em slide com evidência (12), fazer pinça para abrir imagem e repetir após liberação para fechar.
6. Em slide somente textual, testar pinça como ampliação/restauração do slide.
7. Usar polegar para exibir/ocultar notas no painel; abrir projeção com `E` e confirmar que as notas **não** aparecem na segunda janela.
8. Fazer punho fechado e tentar avançar; registrar que os comandos são ignorados.
9. Manter indicador estável por alguns segundos: deve ocorrer somente **um avanço por pose sustentada**.
10. Pressionar `S` para salvar a evidência e `L` para exportar um CSV dos comandos. Fechar com `Q` e verificar liberação da câmera.

**Teste adicional**: experimentar iluminação lateral, gestos próximos às bordas do frame e afastamento maior. Registre falhas, sem alterar os resultados favoravelmente.

## D. Evidências recomendadas para o formulário

- Print de `Ran ... tests / OK` com data e origem (offline).
- Print do painel com os 16 slides em `--demo` (offline).
- Print da janela de projeção sem webcam e sem notas (offline).
- **Print real** de mão aberta ativando, indicador avançando e gesto em V retornando (webcam, a produzir).
- **Print real** da pinça abrindo imagem de evidência, do polegar com notas e dos três dedos no modo foco (webcam, a produzir).
- CSV com as 35 tentativas e arquivo `evidencias/avaliacao_d14.json` (somente após preenchimento real).
- CSV de comandos exportado pela tecla `L`, identificando `origem=webcam` para gestos físicos.

## E. Critérios de aceite

1. Suíte automatizada passa sem falhas no notebook da estudante.
2. As sete classes são reconhecíveis em suas condições controladas, com taxa registrada sem inventar tentativas.
3. O visualizador respeita limites das 16 páginas, bloqueio, intervalo e rearmamento.
4. A pinça executa zoom/contexto correto e não passa de página.
5. Notas aparecem apenas no painel privado; a projeção não as contém.
6. Evidências são separadas entre simulações e testes com câmera real.

**Ainda pendente de validação física:** preencher planilha de 35 tentativas, verificar webcam real no build final, projetor/segundo monitor e anexar resultados ao documento de entrega.
