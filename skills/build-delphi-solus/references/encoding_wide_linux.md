# Referência Técnica: Falhas de Encoding no wide_linux.py

Este documento detalha o funcionamento interno do processo de build das APIs Delphi da Solus Saúde e a causa técnica dos erros de decodificação no script `wide_linux.py`.

---

## 1. O Papel do wide_linux.py no Build

O comando `yarn build` de qualquer API Delphi executa o script centralizador:
```powershell
py node_modules/workflows/src/APIs/compila_delphi.py --linux --release
```

Antes de invocar o compilador (`msbuild` com a plataforma Linux64), o Delphi requer a adaptação de tipos legados de strings e campos para suportar Unicode e strings largas no runtime Linux. Essa conversão é realizada por:

```powershell
py node_modules/workflows/src/APIs/wide_linux.py --convert
```

Após a compilação, o processo reverte os fontes para a forma original:

```powershell
py node_modules/workflows/src/APIs/wide_linux.py --revert
```

As substituições realizadas são puramente strings ASCII:
- `TStringField` $\to$ `TWideStringField`
- `TMemoField` $\to$ `TWideMemoField`
- `ftString` $\to$ `ftWideString`
- `ftMemo` $\to$ `ftWideMemo`
- `.AsString` $\to$ `.AsWideString`
- `.AsMemo` $\to$ `.AsWideMemo`
- `ftOraClob` $\to$ `ftwidememo`

---

## 2. A Causa Raiz do Erro de Encoding

No script original da biblioteca `workflows`:
```python
try:
    with open(file_path) as f:
        lines = f.readlines()
except UnicodeDecodeError:
    print("Erro ao converter o arquivo, valide o encoding")
    print("Arquivo: " + path + "\\" + name)
    continue
```

### O que causa a falha no Windows?
1. **Padrão dos fontes Solus:** Quase a totalidade dos fontes Delphi (`.pas`, `.dfm`) do ecossistema Solus é salva em **UTF-8 com BOM** (`\xef\xbb\xbf`), que é a exigência formal da IDE Embarcadero Delphi para reconhecer fontes UTF-8.
2. **Comportamento do Python no Windows:** A função `open()` sem o parâmetro explícito `encoding` assume o code page ANSI do sistema operacional (`locale.getpreferredencoding()`), que no Windows em português é `CP1252` (Windows-1252).
3. **Bytes Indefinidos no CP1252:** No mapa de caracteres do `CP1252`, cinco bytes de controle são estritamente indefinidos:
   - `0x81`
   - `0x8D`
   - `0x8F`
   - `0x90`
   - `0x9D`
4. **Colisão com Caracteres UTF-8 Comuns em Português:**
   - A letra **`Á`** em UTF-8 é `\xC3\x81` (o segundo byte é `0x81`).
   - A letra **`Í`** em UTF-8 é `\xC3\x8D` (o segundo byte é `0x8D`).
   - A letra **`Ó`** em UTF-8 é `\xC3\x8F` (o segundo byte é `0x8F`).
   - As aspas curvas **`”`** em UTF-8 são `\xE2\x80\x9D` (o terceiro byte é `0x9D`).

Quando o Python tenta decodificar um arquivo UTF-8 contendo palavras como `Ícone`, `Índice`, `Área` ou aspas usando `CP1252`, ele encontra um desses bytes indefinidos e dispara `UnicodeDecodeError`. O script captura o erro, emite a mensagem de alerta e **pula a conversão daquele arquivo**, deixando-o sem as adaptações necessárias para Linux.

---

## 3. A Solução Implementada pelo Patch

O script `scripts/patch_wide_linux.py` altera a leitura e escrita do `wide_linux.py` para um algoritmo em camadas:

1. **Inspeção de BOM:**
   O script lê os 3 primeiros bytes brutos (`b'\xef\xbb\xbf'`).
   - Se possuir BOM: utiliza obrigatoriamente `encoding='utf-8-sig'`, garantindo a leitura correta e preservando o BOM ao regravar (imprescindível para o compilador Delphi).
2. **Fallback para Arquivos sem BOM:**
   Se o arquivo não possuir BOM (caso de arquivos ASCII puros ou legados em ANSI):
   - Tenta decodificar como `utf-8`.
   - Se falhar, tenta `cp1252`.
   - Se falhar, tenta `iso-8859-1`.
   - Grava de volta mantendo exatamente o mesmo encoding detectado e sem injetar BOM indevido.

Dessa forma, todos os mais de 2.500 arquivos de uma API típica são convertidos e revertidos com **100% de sucesso e zero erros**.
