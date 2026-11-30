# A.R.C. NAV | Desafio 12 — Guia de validação do reconhecimento

**Objetivo:** verificar, no Windows da estudante e usando webcam, se as sete configurações selecionadas no Desafio 11 são diferenciadas pelo classificador. **Não há ações nem navegação de slides neste desafio**: isso pertence ao Desafio 13.

## 1. Preparação

Abra a **raiz do projeto** no VS Code (pasta contendo `requirements.txt` e `src/`). Use o PowerShell integrado e não reinstale bibliotecas se seu ambiente já estiver funcionando.

Execute os comandos a seguir, um de cada vez:

```powershell
.\.venv\Scripts\python.exe scripts\verificar_ambiente.py
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src\main.py --modo gestos
```

Se o arquivo `models/hand_landmarker.task` estiver ausente, execute o script `scripts\baixar_modelo.py` como no README.

## 2. Como interpretar o painel

- **Candidato:** configuração sugerida no quadro atual, ainda sujeita a erros de transição.
- **Estável:** configuração mantida por pelo menos **6 frames e 350 ms**; isso reduz mudanças rápidas e evita classificar uma pose transitória.
- **Dist. pinça:** distância relativa entre pontas do polegar e do indicador; **não corresponde a centímetros**.
- **SEM MÃO:** a mão não está visível ou o detector não identificou landmarks suficientes.
- **NÃO CLASSIFICADO:** a geometria não coincide suficientemente com uma das sete configurações; esse resultado é esperado em poses não previstas.

Pressione **S** para salvar o frame com a classificação em `evidencias/`. Pressione **Q** para sair.

## 3. Sete configurações a verificar

| Gesto esperado | Como posicionar a mão | Texto esperado no estado estável |
|---|---|---|
| Mão aberta | Cinco dedos estendidos, palma visível | MAO ABERTA |
| Punho fechado | Todos os dedos recolhidos | PUNHO FECHADO |
| Indicador | Indicador levantado, outros recolhidos | INDICADOR |
| Dois dedos | Indicador e médio levantados em V | DOIS DEDOS (V) |
| Três dedos | Indicador, médio e anelar levantados; polegar e mindinho recolhidos | TRES DEDOS |
| Pinça | Pontas de polegar e indicador se encontram **à frente da palma**, mantendo as outras posições neutras | PINCA |
| Polegar | Somente polegar estendido; outros quatro recolhidos | POLEGAR |

**Observação:** a pinça possui tratamento geométrico independente, pois o indicador e o polegar podem aparecer como recolhidos durante o contato das pontas. Não confunda um punho fechado com pinça: o contato deve estar afastado da palma. Os limiares são experimentais; anote os falsos negativos e positivos, em vez de assumir que toda tentativa funcionou.

## 4. Protocolo de 35 tentativas (planejado — não realizado automaticamente)

1. Faça **cinco tentativas independentes por gesto**, uma pose por vez, com boa iluminação e a mão inteira no enquadramento.
2. Em cada tentativa, mostre a pose por cerca de **2 a 3 segundos**, permitindo que o estado `Estável` apareça.
3. Volte a uma posição neutra ou retire a mão brevemente entre tentativas.
4. Anote no arquivo `REGISTRO_TESTES_D12.csv` o **resultado observado**, mesmo quando estiver incorreto.
5. Salve ao menos um print legível para cada gesto e um exemplo de confusão, se existir.
6. Teste o punho fechado e a pinça em sequência para observar possível confusão; teste indicador e três dedos em sequência para identificar falsos reconhecimentos durante a transição.

**Métrica de acerto inicial (somente após preencher resultados reais):** `acertos / 35 × 100`. Também registre erros de classificação e falhas em estabilizar a classe. Não use o sucesso dos testes sintéticos como taxa real de precisão.

## 5. Evidências para a entrega do Desafio 12

**Figura 1 — Classificador experimental das sete configurações:** print de `src/recognition/gestures.py` mostrando as regras distintas e a prioridade da pinça.

**Figura 2 — Confirmação temporal do gesto:** print de `src/recognition/stability.py` com os critérios de quadros e tempo.

**Figura 3 — Reconhecimento do gesto na webcam:** captura real do modo `gestos`, com landmarks e `Estável: [classe]` visíveis.

**Figura 4 — Resultados dos testes automatizados:** terminal após execução de `unittest discover` mostrando número de testes e `OK` (print no SEU notebook).

**Figura 5 — Registro experimental:** tabela de 35 tentativas preenchida com classes esperadas/observadas, acertos e dificuldades.

Use os títulos, fontes e descrições no documento da UNITINS, mas registre apenas **evidências que você realmente produziu**. Se um gesto falhar, esse resultado também faz parte do estudo e fundamenta possíveis ajustes.


## Ajuste da pinça — nova rodada de teste

Após aplicar a correção, realize cinco tentativas adicionais de pinça, em que as pontas do polegar e do indicador se encontrem **à frente da palma**. Mantenha o gesto por 2–3 segundos e afaste a mão por um instante entre tentativas.

Em cada tentativa registre: `Candidato`, `Estável`, distância da pinça e o texto `Diagnóstico`. Salve uma captura com `S` tanto se reconhecer quanto se falhar. Faça ainda cinco tentativas com o **punho fechado** para verificar se o ajuste não provoca confusão (falso positivo).

As alterações continuam experimentais. Não trate os testes automatizados como comprovação de desempenho na webcam.
