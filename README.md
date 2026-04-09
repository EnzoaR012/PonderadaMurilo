# Estacao Meteorologica IoT

Projeto desenvolvido para a Atividade Ponderada do modulo 5 de Engenharia de Computacao, na disciplina de Automacao de Processos e Sistemas.

O sistema implementa uma arquitetura completa de IoT com:

- dispositivo fisico ou simulacao de sensores
- comunicacao serial
- API REST em Flask
- persistencia em SQLite
- interface web responsiva
- grafico de variacao temporal

## 1. Objetivo da Entrega

Construir uma solucao ponta a ponta para coleta, armazenamento, consulta e visualizacao de leituras meteorologicas.

Nesta implementacao, a arquitetura foi adaptada para maximizar confiabilidade e demonstracao da atividade:

- o backend Flask e o banco SQLite foram implementados integralmente
- a interface web foi implementada com dashboard, historico, detalhe e edicao
- o fluxo de leitura serial foi implementado em `serial_reader.py`
- o sketch Arduino foi implementado em `src/arduino/estacao.ino`
- um modo de simulacao foi adotado por padrao para garantir demonstracao mesmo sem hardware fisico

Essa decisao foi tomada para atender tanto o cenario com Arduino quanto o cenario de avaliacao sem sensores conectados.

## 2. Arquitetura do Sistema

O fluxo de dados do projeto e:

`Arduino ou simulador -> Porta serial -> serial_reader.py -> API Flask -> SQLite -> Interface web`

Camadas do sistema:

| Camada | Tecnologia | Responsabilidade |
| --- | --- | --- |
| Hardware | Arduino Uno + DHT11 (ou simulacao) | Gerar leituras meteorologicas |
| Integracao | Python + PySerial + Requests | Ler a serial e enviar dados para a API |
| Backend | Flask | Expor rotas HTML e JSON, validar dados e integrar com o banco |
| Persistencia | SQLite | Armazenar leituras e permitir CRUD |
| Frontend | HTML + CSS + JavaScript | Exibir dashboard, historico, edicao e grafico |

## 3. Estrutura do Projeto

```text
src/
|-- app.py
|-- config.py
|-- database.py
|-- serial_reader.py
|-- schema.sql
|-- dados.db
|-- static/
|   |-- css/
|   |   `-- style.css
|   `-- js/
|       `-- main.js
|-- templates/
|   |-- base.html
|   |-- index.html
|   |-- historico.html
|   |-- detalhe.html
|   |-- editar.html
|   |-- estatisticas.html
|   `-- erro.html
`-- arduino/
    `-- estacao.ino
```

## 4. Funcionalidades Implementadas

### Backend e banco

- criacao automatica do banco via `schema.sql`
- conexao SQLite configurada com `WAL` e `busy_timeout`
- CRUD completo para leituras
- paginacao no historico
- estatisticas agregadas com media, minimo e maximo
- suporte a respostas HTML e JSON

### Interface web

- dashboard com ultimas leituras
- cards com indicadores consolidados
- grafico temporal das ultimas medicoes
- historico com tabela e exclusao
- pagina de detalhe da leitura
- pagina de edicao com envio via metodo `PUT`

### Integracao serial / simulacao

- leitura da porta serial via `pyserial`
- envio automatico para a API via `requests`
- modo simulacao em Python
- modo simulacao no sketch Arduino

## 5. Requisitos

- Python 3.10 ou superior
- `pip`
- navegador moderno
- opcional: Arduino IDE 2.x
- opcional: Arduino Uno + DHT11

## 6. Instalacao

### Windows PowerShell

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### Linux/macOS

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## 7. Como Executar

### 1. Iniciar o servidor Flask

```powershell
python src/app.py
```

Servidor padrao:

- URL: `http://127.0.0.1:5000`

Ao iniciar pela primeira vez, o sistema:

- cria o banco `src/dados.db`
- cria a tabela `leituras`
- popula o banco com 36 leituras de exemplo

### 2. Executar a simulacao em Python

Em outro terminal:

```powershell
python src/serial_reader.py --simulate
```

Isso envia leituras simuladas para o endpoint `POST /leituras` a cada 5 segundos.

### 3. Executar com Arduino real

Se estiver usando hardware:

```powershell
python src/serial_reader.py --porta COM3 --baud 9600
```

Altere `COM3` conforme a porta utilizada no computador.

## 8. Endpoints da API

Todos os endpoints de consulta podem responder em HTML ou JSON. Para JSON, utilize `?formato=json`.

| Metodo | Rota | Descricao |
| --- | --- | --- |
| GET | `/` | Dashboard com as ultimas 10 leituras |
| GET | `/leituras` | Historico paginado |
| POST | `/leituras` | Cria uma nova leitura |
| GET | `/leituras/<id>` | Detalha uma leitura |
| PUT | `/leituras/<id>` | Atualiza uma leitura |
| DELETE | `/leituras/<id>` | Remove uma leitura |
| GET | `/leituras/<id>/editar` | Formulario de edicao |
| GET | `/api/estatisticas` | Estatisticas consolidadas |

### Exemplo de criacao de leitura

```bash
curl -X POST http://127.0.0.1:5000/leituras?formato=json \
  -H "Content-Type: application/json" \
  -d "{\"temperatura\":25.4,\"umidade\":61.2,\"pressao\":1013.6}"
```

### Exemplo de consulta JSON

```bash
curl http://127.0.0.1:5000/leituras?formato=json
```

## 9. Banco de Dados

Tabela principal:

```sql
CREATE TABLE IF NOT EXISTS leituras (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    temperatura REAL NOT NULL,
    umidade REAL NOT NULL,
    pressao REAL,
    localizacao TEXT DEFAULT 'Laboratorio de Automacao',
    fonte TEXT DEFAULT 'simulacao',
    timestamp DATETIME DEFAULT (datetime('now', 'localtime'))
);
```

O arquivo `src/dados.db` ja acompanha a entrega com leituras suficientes para demonstracao.

## 10. Arduino

Arquivo do sketch:

- `src/arduino/estacao.ino`

Configuracao atual:

- `MODO_SIMULACAO 1` por padrao
- envio de JSON pela serial a cada 5 segundos
- campos enviados: `temperatura`, `umidade`, `pressao`, `localizacao`, `fonte`

Se desejar usar o sensor real:

1. instale a biblioteca `DHT`
2. altere `#define MODO_SIMULACAO 1` para `0`
3. conecte o DHT11 ao pino digital 2

## 11. Checklist da Rubrica

| Criterio | Status |
| --- | --- |
| Comunicacao Arduino -> Serial -> API | Implementado |
| API REST completa | Implementado |
| Banco de dados com CRUD | Implementado |
| Interface web com painel, historico e edicao | Implementado |
| Grafico de variacao temporal | Implementado |
| README com instalacao e execucao | Implementado |
| Organizacao do codigo e boas praticas | Implementado |

## 12. Boas Praticas Aplicadas

- separacao clara entre app, banco, integracao serial, templates e arquivos estaticos
- configuracao centralizada em `config.py`
- validacao de payload no backend
- tratamento de erros HTTP
- paginacao no historico
- seed automatica para facilitar avaliacao
- suporte a hardware real e simulacao

## 13. Validacao Local

Fluxos validados localmente:

- compilacao Python dos arquivos em `src/`
- criacao do banco com seed automatica
- teste dos endpoints principais com `Flask test_client`
- operacoes `GET`, `POST`, `PUT` e `DELETE` respondendo corretamente

## 14. Observacao Final

Esta entrega foi pensada para ser demonstravel mesmo sem hardware conectado, sem abrir mao da arquitetura exigida na atividade. Assim, o projeto consegue atender o enunciado, demonstrar dominio tecnico e reduzir risco na apresentacao.
