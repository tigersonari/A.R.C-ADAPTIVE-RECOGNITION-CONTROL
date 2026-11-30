# Atualização pontual — pinça do Desafio 12

Esta atualização não contém os desafios 13–15 nem a interface NAV.

1. Feche o A.R.C. e faça cópia de segurança da pasta ARC-FIRST.
2. Extraia este ZIP e copie `src/`, `tests/`, `README.md` e `GUIA_TESTES_DESAFIO_12.md` para a raiz do projeto, mesclando e substituindo.
3. Preserve `.venv`, `models`, `evidencias` e `.git`. Não reinstale as dependências.
4. Execute no PowerShell do VS Code:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src\main.py --modo gestos
```

5. Na tela, aproxime as pontas do indicador e do polegar, à frente da palma, até encostá-las. Verifique o texto `Diagnóstico`.
6. Pressione `S` para salvar prints. `Q` sai. Depois faça cinco testes de punho fechado para conferir se há falsas pinças.

Mesmo que os testes automatizados passem, o funcionamento real depende de validação na webcam.
