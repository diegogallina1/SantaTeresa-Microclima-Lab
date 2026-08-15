# Tarefas do projeto

Checklist por fase. Marque com `x` dentro dos colchetes conforme for concluindo, direto pelo
GitHub (botao do lapis no canto do arquivo) ou no editor.

Legenda de responsavel:

* **F** = [@barushiva](https://github.com/barushiva), leitura ambiental e climatologica
* **D** = [@diegogallina1](https://github.com/diegogallina1), dados e codigo
* **F+D** = os dois juntos, normalmente na call de sabado

---

## Fase 0 - Preparacao

- [x] **D** Criar a estrutura do repositorio
- [x] **D** Escrever as funcoes de leitura dos arquivos do INMET (`src/clima_utils.py`)
- [x] **D** Publicar o repositorio no GitHub e convidar o colaborador
- [ ] **F** Aceitar o convite de colaborador que chegou por e-mail
- [ ] **F** Rodar o notebook `00_python_basico.ipynb` inteiro no Google Colab
- [ ] **F** Fazer os quatro exercicios do notebook `00` e conseguir o "tudo certo" do verificador
- [ ] **F+D** Primeiro commit feito pelo Felipe, mesmo que seja so uma linha no README

## Fase 1 - Coleta e limpeza (semana 1)

- [ ] **F+D** Baixar os pacotes anuais em https://portal.inmet.gov.br/dadoshistoricos (comecar com 5 anos)
- [ ] **D** Colocar os CSVs de Santa Teresa em `data/raw`
- [ ] **F+D** Descobrir o codigo WMO da estacao de Santa Teresa rodando o Passo 2 do notebook `01`
- [ ] **D** Anotar o codigo da estacao no README, na secao Dados
- [ ] **F** Ler a tabela de dados faltantes por ano e decidir quais anos entram na analise
- [ ] **F** Conferir os limites fisicos de cada variavel (a temperatura pode mesmo chegar a 50 C aqui?)
- [ ] **D** Gerar e versionar `data/processed/serie_diaria.csv`
- [ ] **F+D** Verificar se a serie bate com a memoria de quem mora la (aquele ano de seca aparece nos numeros?)

## Fase 2 - Analise exploratoria (semana 2)

- [ ] **D** Rodar o notebook `02` com os dados limpos
- [ ] **F** Responder: qual foi o dia mais frio e o mais quente, e o que estava acontecendo naqueles dias
- [ ] **F** Responder: em que mes a chuva se concentra, e se isso bate com o calendario agricola da regiao
- [ ] **F** Responder: a tendencia de umidade esta subindo ou caindo, e com que ressalvas
- [ ] **F** Preencher o bloco "Anotacoes de leitura ambiental" no fim do notebook `02`
- [ ] **D** Ajustar os graficos com base nos comentarios dele
- [ ] **F+D** Escolher os tres graficos que vao para o README final

## Fase 3 - Previsor de microclima (semana 3)

- [ ] **F** Escrever, em portugues mesmo, a regra que um observador do vale usaria para prever chuva
- [ ] **D** Traduzir essa regra para a funcao `prever_chuva_regra` do notebook `03`
- [ ] **F+D** Olhar a tabela de pressao contra umidade e ajustar os cortes da regra
- [ ] **D** Treinar a regressao logistica e medir AUC e Brier score
- [ ] **F+D** Comparar regra e modelo: onde a intuicao acerta e onde ela erra
- [ ] **F** Escrever a secao "Limites do previsor" com honestidade
- [ ] **F+D** Testar a funcao `previsao_santa_teresa` com o tempo de hoje e ver se bate com a realidade

## Fase 4 - Portfolio (semana 4)

- [ ] **D** Colocar os graficos escolhidos no README, como imagens
- [ ] **F** Escrever a secao de conclusoes, com a leitura ambiental de cada achado
- [ ] **F+D** Revisar o README inteiro lendo em voz alta
- [ ] **F** Mostrar o repositorio para um professor do IFES e anotar o que perguntarem
- [ ] **F+D** Decidir o proximo passo: comparar com dados do Incaper, incluir outra estacao, ou virar projeto de extensao

---

## Ideias para depois

Nada aqui e obrigatorio, e so lugar para nao perder a ideia.

- [ ] Comparar a estacao do INMET com uma estacao da rede do Incaper
- [ ] Verificar se a altitude explica a diferenca de temperatura entre Santa Teresa e Vitoria
- [ ] Contar quantas noites por ano tem condicao de orvalho pesado (deficit de orvalho perto de zero)
- [ ] Cruzar os meses de chuva com o calendario de floracao do cafe na regiao
