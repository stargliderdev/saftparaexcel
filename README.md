# Conversor de SAF-t para Excel

Converte o ficheiro SAF-T (PT) exportado pelo programa de faturação numa folha em Excel, com vendas, clientes, artigos e documentos de trabalho, linha a linha. A conversão é feita no próprio computador: o ficheiro não é enviado para nenhum servidor.

Página do projeto: <https://stargliderdev.github.io/saftparaexcel/>

![Janela principal do SAF-T para Excel](docs/img/janela-principal.png)

## O que é convertido para Excel

| Folha | Conteúdo |
|---|---|
| SAF-t para Excel | Dados da empresa e do ficheiro: NIF, período, programa de faturação e certificado |
| Documentos de Venda | Faturas, faturas-recibo e notas de crédito, uma linha por artigo, com IVA, isenções, ATCUD e meio de pagamento |
| Pagamentos | Recibos, com o valor, o meio de pagamento e a fatura de origem |
| Documentos de Trabalho | Consultas de mesa, pró-formas e outros documentos de trabalho, linha a linha |
| Movimentação de Mercadorias | Guias de remessa e de transporte |
| Artigos | Resumo por artigo: quantidades, devoluções e valores com e sem IVA |
| Clientes | Resumo por cliente: faturas, notas de crédito e saldo |
| Fornecedores | Resumo por fornecedor, quando o SAF-T os inclui |
| Contas, Transações, Diários | Plano de contas e lançamentos, no SAF-T de contabilidade |

As notas de crédito aparecem com quantidades e valores negativos. Os documentos anulados ficam na folha, com o estado `A`, para poderem ser filtrados.

## Instalação

### Windows 10/11: executável

Descarregar o [**SAFT-para-Excel.exe**](https://github.com/stargliderdev/saftparaexcel/releases/latest/download/SAFT-para-Excel.exe) da última versão e abri-lo. Não é preciso instalar o Python.

O executável não tem assinatura digital, por isso o Windows pode mostrar “O Windows protegeu o computador”. Para o abrir, clicar em **Mais informações** e depois em **Executar mesmo assim**.

Os ficheiros de trabalho ficam em `%LOCALAPPDATA%\SAF-t para Excel`.

### A partir do código fonte

É preciso o Python 3 com Tkinter.

#### macOS

Utilizar o Python do Homebrew. O Python que vem com o sistema traz uma versão antiga do Tk que não abre a janela no macOS 26.

```bash
brew install python python-tk git
git clone https://github.com/stargliderdev/saftparaexcel.git
cd saftparaexcel
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

#### Windows

Instalar o Python 3 de [python.org](https://www.python.org/downloads/) (inclui o Tkinter) e marcar “Add python.exe to PATH”. Depois, no PowerShell:

```powershell
git clone https://github.com/stargliderdev/saftparaexcel.git
cd saftparaexcel
py -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python main.py
```

Sem o Git, descarregar o [ZIP](https://github.com/stargliderdev/saftparaexcel/archive/refs/heads/main.zip), descomprimir a pasta e executar os comandos a partir de `cd`.

## Como Utilizar

1. **Abrir ficheiro**: escolher o XML do SAF-T. Também aceita ficheiros comprimidos (.zip, .7z, .gz, .bz2, .tgz) e vários ficheiros de uma vez.
2. **Converter o Ficheiro**: o relógio mostra o tempo decorrido e a tabela quantos clientes, artigos e documentos já foram lidos.
3. No fim, uma só janela mostra as estatísticas (tamanho do ficheiro comprimido, do XML e do Excel, linhas do XML, tempo e totais) e pede o nome e a pasta do Excel: **Gravar**, **Gravar e mostrar no Finder** (Explorador no Windows) ou **Gravar e abrir no Excel**.

A aplicação lembra-se da pasta do último SAF-T e da última pasta onde gravou um Excel (em `settings.json`).

## Estrutura do projeto

| Ficheiro | Função |
|---|---|
| `main.py` | Janela principal (Tkinter) |
| `ui_dialogs.py` | Janela “Conversão concluída” (estatísticas e gravar) e os botões |
| `settings.py` | Guarda as últimas pastas usadas |
| `saft.py`, `parse_file.py` | Leitura do XML e deteção do encoding |
| `customers.py`, `suppliers.py`, `products.py`, `sales.py`, `payments.py`, `work_documents.py`, `movements.py`, `accounts.py`, `journals.py` | Leitura de cada parte do SAF-T para a base de dados |
| `sql_lite_init.py`, `sqlite_crud.py`, `crud.py`, `lib_sqlite.py`, `scripts.py` | Base de dados SQLite temporária (`db/`) |
| `excel.py`, `intro_sheet.py`, `stock.py` | Criação do ficheiro Excel |
| `stdio.py` | Caminhos, descompressão e nome do ficheiro Excel |
| `assets/` | Ícone da aplicação |
| `.github/workflows/build-windows.yml` | Cria o executável para Windows no GitHub |
| `docs/` | Página do projeto (GitHub Pages) |

As pastas `tmp/`, `db/` e `excel/` são criadas pela aplicação e não vão para o repositório, porque contêm dados dos ficheiros convertidos.

## Página do projeto (GitHub Pages)

A página está em `docs/`. Para a publicar: no GitHub, em **Settings → Pages → Build and deployment**, escolher **Deploy from a branch**, o ramo `main` e a pasta `/docs`.

As fontes da página (Archivo e JetBrains Mono) estão em `docs/fonts/` e usam a SIL Open Font License.
