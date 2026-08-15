# SantaTeresa-Microclima-Lab

Analise de dados do microclima de Santa Teresa (ES) a partir das series historicas do INMET/INCAPER

O projeto junta duas frentes: leitura ambiental e climatologica de um lado, ciencia de dados em
Python do outro. A ideia e sair de arquivos brutos do INMET e chegar em graficos, respostas e um
previsor simples de chuva para a regiao.

## Autores

Projeto feito a quatro maos. Os dois assinam o resultado.

| Quem | Frente | Responsabilidade |
| --- | --- | --- |
| [@barushiva](https://github.com/barushiva) | Meio ambiente e climatologia, IFES Santa Teresa | Criterios ambientais, definicao dos limites, interpretacao dos achados e validação dos resultados |
| [@diegogallina1](https://github.com/diegogallina1) | Ciencia de dados | Leitura e limpeza dos dados, codigo dos notebooks, graficos e modelagem |

A lista completa de tarefas, com o responsavel de cada uma, esta em [TAREFAS.md](TAREFAS.md).

## Perguntas que o projeto responde

1. Qual foi o dia mais frio e o mais quente registrado na estacao nos ultimos anos?
2. Em qual mes a chuva realmente se concentra no vale?
3. O microclima esta ficando mais seco ou mais umido ao longo do tempo?
4. Dada a pressao, a umidade e a temperatura de hoje, qual a chance de chover nas proximas horas?

## Dados

Fonte principal: **INMET, Dados Historicos** (https://portal.inmet.gov.br/dadoshistoricos).
O portal disponibiliza um arquivo `.zip` por ano, com um CSV horario por estacao.

Estacao de interesse: automatica de **Santa Teresa (ES)**. O codigo WMO da estacao deve ser
confirmado no proprio portal e anotado aqui na primeira aula, porque todo o filtro do projeto
depende dele. O notebook `01` lista as estacoes presentes nos arquivos baixados, entao da para
descobrir o codigo rodando o codigo.

Variaveis usadas: temperatura do ar, umidade relativa, precipitacao, pressao atmosferica,
velocidade e rajada de vento, radiacao global.

Detalhes do formato do INMET que o codigo ja trata:

* separador `;`, decimal com virgula, encoding `latin-1`
* bloco de metadados antes da tabela (regiao, UF, estacao, codigo WMO, latitude, longitude, altitude)
* dado faltante marcado como `-9999`
* horario em UTC, convertido para hora local (UTC-3)
* nomes de coluna que mudam de ano para ano, resolvidos por palavra-chave

Dados complementares do Incaper podem entrar depois, para comparar a estacao do INMET com a rede
estadual.

## Estrutura

```
SantaTeresa-Microclima-Lab/
├── README.md
├── TAREFAS.md              <-- checklist por fase, com responsavel
├── requirements.txt
├── data/
│   ├── raw/                <-- CSVs brutos do INMET (nao versionados)
│   └── processed/          <-- serie limpa, horaria e diaria
├── notebooks/
│   ├── 00_python_basico.ipynb
│   ├── 01_coleta_e_limpeza.ipynb
│   ├── 02_analise_exploratoria.ipynb
│   └── 03_modelo_previsao.ipynb
└── src/
    └── clima_utils.py
```

## Como rodar no Google Colab

Um clique em cada notebook:

* [00 - Python basico com dados de clima](https://colab.research.google.com/github/diegogallina1/SantaTeresa-Microclima-Lab/blob/main/notebooks/00_python_basico.ipynb) (comece por aqui, nao precisa de dados)
* [01 - Coleta e limpeza](https://colab.research.google.com/github/diegogallina1/SantaTeresa-Microclima-Lab/blob/main/notebooks/01_coleta_e_limpeza.ipynb)
* [02 - Analise exploratoria](https://colab.research.google.com/github/diegogallina1/SantaTeresa-Microclima-Lab/blob/main/notebooks/02_analise_exploratoria.ipynb)
* [03 - Previsor de microclima](https://colab.research.google.com/github/diegogallina1/SantaTeresa-Microclima-Lab/blob/main/notebooks/03_modelo_previsao.ipynb)

Depois de abrir:

1. Rodar a primeira celula, que clona o repositorio dentro do Colab e deixa `src/` no path
2. Baixar os anos desejados em https://portal.inmet.gov.br/dadoshistoricos e subir os CSVs de
   Santa Teresa para `data/raw` usando o painel de arquivos do Colab

Nada precisa ser instalado no computador. Se quiser rodar local:

```bash
pip install -r requirements.txt
jupyter lab
```

## Roadmap

| Fase | Entrega | Quem puxa |
| --- | --- | --- |
| Fase 0 | Ambiente pronto e notebook `00` de Python rodado ate o fim | @barushiva |
| Semana 1 | Coleta dos ultimos 5 a 10 anos, limpeza e serie diaria salva em `data/processed` | os dois |
| Semana 2 | Analise exploratoria: extremos, climatologia mensal, tendencia de umidade | @diegogallina1 executa, @barushiva interpreta |
| Semana 3 | Previsor de chuva por regra de negocio e por regressao logistica | @barushiva define a regra, @diegogallina1 modela |
| Semana 4 | README final com graficos, conclusoes e leitura ambiental dos resultados | os dois |

Detalhe tarefa a tarefa em [TAREFAS.md](TAREFAS.md).

## Status

Estrutura criada, funcoes de leitura prontas e notebook de Python basico disponivel.
Proximo passo: rodar o notebook `00`, baixar os dados do INMET e seguir para o `01`.
