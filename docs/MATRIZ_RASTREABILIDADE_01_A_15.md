# Matriz de rastreabilidade do estágio A.R.C. (01–15)

| Desafio | Entrega principal | Evidência/arquivo |
|---|---|---|
| 01 | Requisitos e delimitação da POC | Documentos de requisitos e UCs agrupados por contexto |
| 02 | Estudo de visão computacional e interação gestual | Fundamentação bibliográfica e registros de estudo |
| 03 | Análise de Python, OpenCV, MediaPipe e NumPy | Comparação e justificativa técnica |
| 04 | Arquitetura modular | Organização de `src/capture`, `tracking`, `processing`, `ui` |
| 05 | Instalação e ambiente | `requirements.txt`, `scripts/verificar_ambiente.py` |
| 06 | Captura de vídeo | `src/capture/camera.py`, modo `camera` |
| 07 | Detecção inicial de uma mão | `src/tracking/hand_tracker.py`, modo `maos` |
| 08 | Sobreposição dos 21 landmarks | `src/ui/landmarks.py`, capturas reais |
| 09 | Tratamento de coordenadas | `src/processing/coordinates.py`, modo `analise` |
| 10 | Extração de características | `src/processing/features.py`, modo `analise` |
| 11 | Vocabulário de sete gestos | Matriz de gestos e justificativas |
| 12 | Reconhecimento experimental e correção da pinça | `src/recognition/`, modo `gestos` |
| 13 | Associação dos gestos a comandos | `src/navigation/`, modo `nav` |
| 14 | Testes e correções | `tests/test_validacao_d14.py`, planilha e avaliador D14 |
| 15 | Documentação e versão demonstrativa | `README.md`, `assets/apresentacao`, verificador D15 |

**Estado da evidência:** os Desafios 14 e 15 possuem validação automatizada/offline nesta entrega; a comprovação do desempenho real e da apresentação final no notebook deverá ser anexada após os testes físicos.
