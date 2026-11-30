# Desafio 13 — Especificação dos comandos do A.R.C. NAV

## Objetivo

Integrar o classificador experimental (Desafio 12) a um visualizador local de conteúdos digitais, comprovando que **um gesto estável pode provocar uma mudança funcional e observável**. Os gestos e suas ações seguem a definição do Desafio 11; não existe teclado/mouse global nem automação de aplicativos externos.

| Classe do D12 | Papel de interação | Efeito no D13 | Estado necessário |
|---|---|---|---|
| `MAO_ABERTA` | Autorizar interação | Habilita comandos | Qualquer |
| `PUNHO_FECHADO` | Interromper interação | Bloqueia comandos | Qualquer |
| `INDICADOR` | Navegação linear | Próxima página | Ativo e não última página |
| `DOIS_DEDOS` | Navegação reversa | Página anterior | Ativo e não primeira página |
| `TRES_DEDOS` | Foco visual | Oculta/mostra o painel lateral | Ativo |
| `PINCA` | Detalhamento do conteúdo | Amplia/restaura texto | Ativo |
| `POLEGAR` | Informação contextual | Mostra/oculta notas do apresentador | Ativo |

## Fluxo técnico

1. **Webcam / OpenCV** recebe o frame e disponibiliza uma única imagem da mão.
2. **Hand Landmarker** devolve os 21 pontos de referência.
3. **Processamento D9/D10** normaliza as coordenadas e extrai características geométricas.
4. **Reconhecimento D12** classifica a pose e confirma sua estabilidade temporal (pelo menos seis quadros e 350 ms).
5. **Controle D13** recebe apenas o identificador do gesto estável, sem depender da API do MediaPipe.
6. A lógica impede repetições por manutenção da mesma pose e aplica intervalo mínimo de 650 ms; repetição do mesmo gesto exige liberação neutra por ao menos 300 ms.
7. A interface reflete imediatamente a alteração, sem controlar programas externos.

## Decisões de usabilidade

- **Sem índice obrigatório:** os sete gestos têm funções que produzem efeitos distintos em qualquer página, respeitando os estados de ativação.
- **Estado bloqueado:** reconhecimentos podem continuar sendo observados, mas ações de conteúdo não são executadas.
- **Limites de navegação:** não é possível avançar da última página ou voltar da primeira.
- **Feedback:** mensagem da última ação, controles ativos/bloqueados, gesto confirmado e indicador de página.
- **Acessibilidade e transparência:** notas de apoio e leitura ampliada são recursos experimentais de usabilidade; não demonstram por si só acessibilidade validada.
- **Separação de responsabilidades:** classificação permanece em `recognition/`, comandos em `navigation/controller.py` e desenho em `navigation/renderer.py`.

## Situação de verificação

A lógica e a interface foram verificadas com testes automatizados e simulação por teclado. **A associação gesto→comando precisa ser confirmada na webcam física da estudante** antes da entrega definitiva. O cálculo de métricas de precisão é atividade do Desafio 14.
