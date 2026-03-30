# Otimização de Microrede com Algoritmos Genéticos

Este projeto implementa um Algoritmo Genético (AG) para otimizar o despacho de energia em uma microrede composta por painéis solares, um banco de baterias e um gerador a diesel. O objetivo é atender à demanda de carga diária minimizando o custo operacional e respeitando as restrições técnicas de cada componente.

## Estrutura do Repositório

* **src/**: Contém o código-fonte da implementação em Python (`ep2_ia.py`).
* **docs/**: Contém a documentação técnica detalhada, incluindo a modelagem do problema (`modelagem.md`) e o estudo de hiperparâmetros (`hiperparametros.md`).
* **README.md**: Descrição geral e instruções de execução.

## Requisitos do Sistema

O sistema foi desenvolvido em Python e utiliza a biblioteca **NumPy** para cálculos matriciais e manipulação de genes.

### Dependências
* Python 3.x
* NumPy

Para instalar a dependência necessária, execute:
```bash
pip install numpy
```

## Instruções de Execução
Para executar o algoritmo, utilize o terminal e navegue até o diretório onde o código está localizado. Recomenda-se o seguinte procedimento:

### 1. Navegar até a pasta de origem
```
cd src
```
### 2. Executar o Algoritmo Genético
O programa aceita parâmetros de configuração via linha de comando para facilitar a realização de testes e estudos de convergência:

```
python ep2_ia.py --pop 100 --gen 300 --mut 0.1
```
### Parâmetros disponíveis:

* ```--pop```: Tamanho da população inicial (padrão: 100).

* ```--gen```: Quantidade máxima de gerações para evolução (padrão: 300).

* ```--mut```: Taxa de probabilidade de mutação (padrão: 0.1 ou 10%).

## Detalhes da Implementação
A solução foi modelada seguindo os princípios de Algoritmos Genéticos:

* Cromossomo: Representado por uma matriz 24x2, onde cada linha é uma hora do dia e as colunas representam as decisões de uso de energia solar e bateria.

* Seleção: Realizada por meio de Torneio entre 3 indivíduos.

* Crossover: Cruzamento de ponto único para geração de descendentes.

* Elitismo: Os 2 melhores indivíduos de cada geração são preservados integralmente para a próxima.

* Função de Aptidão (Fitness): Calculada com base no inverso do custo total somado às penalidades (multas) por violação de restrições.

## Saída do Programa

O programa gera um relatório detalhado no terminal que inclui:

* Tabela de Evolução: Acompanhamento do fitness (melhor e médio) e do número de violações por geração.

* Tabela de Despacho: Relatório final do melhor dia encontrado, detalhando o uso de Solar, Bateria, Diesel e o estado de carga (SoC) da bateria para cada hora.

* Resumo de Performance: Exibição do custo total em Reais (R$), valor final da aptidão e confirmação do número de violações (o objetivo é zero).

Desenvolvedores: Isaias Maia de Oliveira e Daniel Santos Baptista.