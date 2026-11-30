# Aplicação da atualização — Desafio 12

**Base esperada:** projeto A.R.C. limpo até o Desafio 10, já funcionando no seu notebook.

## Antes de substituir arquivos

1. Feche todas as janelas do A.R.C. com **Q**.
2. Faça uma cópia de segurança da pasta `ARC-FIRST` que está aberta no VS Code (não precisa copiar `.venv` para outra máquina).
3. Extraia `ARC_DESAFIO_12_ATUALIZACAO.zip` em uma pasta temporária.
4. **Copie o conteúdo de dentro do ZIP**, incluindo as pastas `src` e `tests`, para a **raiz** do seu projeto `ARC-FIRST`, onde ficam `requirements.txt` e `README.md`.
5. Quando solicitado, escolha **mesclar pastas e substituir arquivos** existentes. Não apague `.git`, `.venv`, `models`, `evidencias` ou qualquer outra pasta do projeto.

Esta atualização **não adiciona a antiga interface A.R.C. NAV**, não altera dependências e não inclui os Desafios 13–15.

## Executar os testes

Abra o terminal PowerShell integrado do VS Code **na raiz do projeto**:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

**Resultado obtido no ambiente de verificação:** `Ran 75 tests` e `OK`, incluindo 47 testes anteriores mais 28 novos testes simulados. A execução no seu notebook ainda precisa ser confirmada.

## Rodar o novo modo na webcam

```powershell
.\.venv\Scripts\python.exe src\main.py --modo gestos
```

O painel exibirá o candidato atual e o gesto confirmado após a estabilidade temporal. **Ele não executará comandos nem mudará slides.** Pressione **S** para salvar prints na pasta `evidencias` e **Q** para sair.

Se quiser verificar que o modo anterior ainda funciona:

```powershell
.\.venv\Scripts\python.exe src\main.py --modo analise
```

## Próximo passo

Faça as sete poses descritas no `GUIA_TESTES_DESAFIO_12.md`. Preencha o arquivo `REGISTRO_TESTES_D12.csv` com cinco tentativas de cada gesto. Se a classe exibida não corresponder à mão, guarde a captura; ajustaremos as regras a partir da evidência da webcam antes de iniciar o Desafio 13.
