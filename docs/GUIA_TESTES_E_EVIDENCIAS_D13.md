# A.R.C. NAV — Desafio 13: roteiro de testes e evidências

**Atividade:** associar os gestos reconhecidos no Desafio 12 a comandos simples dentro de um visualizador local. **Não** há controle do PowerPoint, de outros aplicativos ou do sistema operacional.

## O que é resultado confirmado e o que ainda precisa de teste

- **Confirmado em ambiente de desenvolvimento:** testes automatizados dos módulos de navegação e a abertura/renderização da interface em modo de demonstração, sem webcam.
- **A validar no computador da estudante:** execução de cada comando por gesto real, tempo de resposta e ausência de acionamentos involuntários.
- **Não afirmar no relatório antes de testar:** taxa de acerto, percentual de precisão, estabilidade sob diferentes iluminações ou aprovação de usuários externos.

## 1. Preparação

1. Na raiz do A.R.C., instale/atualize dependências com `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` (no PowerShell, na raiz do projeto).
2. Rode os testes automatizados com `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`.
3. Abra `.\.venv\Scripts\python.exe src\main.py --modo nav --demo` e confira a interface sem webcam.
4. Depois execute `.\.venv\Scripts\python.exe src\main.py --modo nav` para testar por gestos reais.
5. Pressione **S** para salvar capturas; **L** para exportar um CSV de comandos; **Q** para sair.

## 2. Matriz de ações e evidências

| Gesto estável | Mudança na interface | Evidência a salvar |
|---|---|---|
| Mão aberta | Estado passa de bloqueado para ativo | Figura 1 — Controles ativados pelo gesto de mão aberta |
| Indicador | Número da página aumenta de N para N+1 | Figura 2 — Avanço de conteúdo por indicador |
| Dois dedos em V | Número da página diminui de N para N-1 | Figura 3 — Retrocesso de conteúdo por dois dedos |
| Três dedos | Área principal cresce, painel lateral é ocultado | Figura 4 — Ativação do modo foco por três dedos |
| Pinça | Conteúdo textual é ampliado; novo gesto restaura | Figura 5 — Alteração da escala de leitura pela pinça |
| Polegar | Caixa de notas de apoio aparece/desaparece | Figura 6 — Exibição de notas com o polegar |
| Punho fechado | Controles mudam para bloqueado | Figura 7 — Bloqueio de comandos pelo punho fechado |

Para cada imagem, registre a fonte: **Fonte: Captura da aplicação A.R.C. NAV realizada pela autora (2026).**

## 3. Sequência mínima de validação no computador

1. **Sem webcam:** use `O → 1 → 1 → 2 → 3 → P → T → F`. Confira as sete transições na tela e a ação registrada no rodapé. Essas teclas simulam o mapeamento, não comprovam reconhecimento gestual.
2. **Com webcam:** comece com a mão aberta, avance com indicador e volte com V. Mantenha a mão enquadrada e estável por cerca de 1 a 2 segundos em cada posição.
3. Faça três dedos: a página deve permanecer a mesma, mas a apresentação deve ocupar mais espaço na janela. Repita para retornar ao layout normal.
4. Faça a pinça: o texto deve crescer, sem alterar o número da página. Repita para restaurar.
5. Faça polegar isolado: uma nota textual vinculada à página deve aparecer; repita para ocultar.
6. Feche o punho: os controles devem ser bloqueados. Teste indicador **ainda bloqueado** — a página não deve mudar. Abra a mão para reativar.
7. Teste um gesto mantido por vários segundos: ele não deve disparar várias vezes consecutivas. Para repetir **o mesmo** gesto, solte/retire a mão por pelo menos 0,3s e retome após o intervalo de proteção de 0,65s.
8. Pressione **L** para salvar CSV em `evidencias/` e faça uma captura de cada função com **S**.

## 4. Registro de resultados

| Caso | Gesto/tecla | Ação esperada | Resultado real | Print/arquivo | Observações |
|---|---|---|---|---|---|
| 01 | Aberta / O | Ativa controles | A preencher | | |
| 02 | Indicador / 1 | Próxima página | A preencher | | |
| 03 | V / 2 | Página anterior | A preencher | | |
| 04 | Três dedos / 3 | Modo foco | A preencher | | |
| 05 | Pinça / P | Leitura ampliada | A preencher | | |
| 06 | Polegar / T | Notas | A preencher | | |
| 07 | Fechada / F | Bloqueia controles | A preencher | | |
| 08 | Indicador bloqueado | Não altera página | A preencher | | |
| 09 | Indicador mantido | Um avanço, não vários | A preencher | | |

**Importante:** os CSVs mostram quais comandos foram executados e a origem (`webcam` ou `teclado`), mas não bastam sozinhos para calcular a taxa de reconhecimento: também é necessário contar as tentativas que não produziram evento.

## 5. O que entregar para o Desafio 13

Texto técnico sobre os novos módulos (`navigation/controller.py`, `navigation/runner.py`, `navigation/renderer.py` e `navigation/content.py`), tabela gesto→comando, seis ou sete prints de mudanças visíveis, print dos testes automatizados e um registro breve das dificuldades observadas na webcam. A interpretação quantitativa de acertos, falsos positivos e ajustes finos pertence ao Desafio 14.

**Privacidade:** as imagens e CSVs de `evidencias/` são ignorados pelo Git. Revise o conteúdo antes de publicar qualquer captura.
