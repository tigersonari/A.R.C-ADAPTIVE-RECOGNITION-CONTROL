# Instalação incremental — A.R.C. NAV / Desafio 13

Este ZIP atualiza **somente o Desafio 13**, partindo do A.R.C. com os Desafios 5 a 12 e a **última correção da pinça**.

## Como aplicar no projeto já existente

1. Feche todas as janelas do A.R.C. e salve uma cópia de segurança de `ARC-FIRST`.
2. Extraia o ZIP em uma pasta temporária.
3. Copie **`src/`, `tests/`, `docs/`, `requirements.txt`, `README.md` e `APLICAR_ATUALIZACAO_D13.md`** para a raiz do projeto original, aceitando mesclar pastas e substituir os arquivos modificados.
4. **Não apague** `.git`, `.venv`, `models`, `evidencias` nem outros arquivos pessoais.
5. No VS Code, abra o terminal PowerShell na pasta que contém `requirements.txt`.

## Comandos no PowerShell

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
.\.venv\Scripts\python.exe src\main.py --modo nav --demo
```

Se os testes passarem e a interface abrir, teste `O`, `1`, `2`, `3`, `P`, `T`, `F`, `S` e `L`; finalize com `Q`.

**Somente depois**, abra a webcam:

```powershell
.\.venv\Scripts\python.exe src\main.py --modo nav
```

As legendas de cada tecla e o roteiro de evidências estão em `docs/GUIA_TESTES_E_EVIDENCIAS_D13.md`.

## Observações

- Para repetir o mesmo gesto, libere a pose por um breve intervalo. Sustentar um gesto não deve passar várias páginas.
- O D13 não controla o PowerPoint, programas externos ou o sistema operacional. O visualizador local contém oito páginas de demonstração editáveis em `src/navigation/content.py`.
- `--modo camera`, `--modo maos`, `--modo analise` e `--modo gestos` continuam disponíveis.
- `S` salva a tela do NAV em `evidencias/`; `L` exporta o CSV das ações com distinção entre teclado e webcam.
- Os testes automatizados não equivalem à validação com sua webcam.
