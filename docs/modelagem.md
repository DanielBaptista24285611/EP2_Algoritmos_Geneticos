# Modelagem do Problema: Otimização de Microrede

Este documento detalha a modelagem técnica do Algoritmo Genético (AG) desenvolvido para o gerenciamento de uma microrede composta por geração fotovoltaica, armazenamento por baterias e geração complementar a diesel.

## 1. Cromossomo

O cromossomo representa a estratégia de operação da microrede para um período de 24 horas.

* **Estrutura**: Matriz de dimensões $24 \times 2$.
* **Genes**:
    * **Coluna 0 (Solar)**: Valor real entre $0.0$ e $1.0$. Representa o percentual da capacidade máxima de geração solar disponível em cada hora ($t$).
    * **Coluna 1 (Bateria)**: Valor real entre $0.0$ e $1.0$. Este gene é mapeado para decidir a carga ou descarga:
        * Valores entre $0.0$ e $0.5$: Representam **Carga** da bateria.
        * Valores entre $0.5$ e $1.0$: Representam **Descarga** da bateria.
* **Domínio**: Todos os genes possuem valores contínuos no intervalo $[0, 1]$.

## 2. Função de Aptidão (Fitness)

O objetivo do algoritmo é minimizar o custo operacional total e as violações de restrições técnicas. A fórmula da aptidão foi definida como:

$$Fitness = \frac{1.000.000}{Custo Total + Penalidades + 1}$$

### Componentes do Custo:
* **Geração Diesel**: Custo variável por kW gerado ($1,20/kW$) somado ao custo fixo de partida ($15,00$).
* **Desgaste de Bateria**: Custo de $0,10/kW$ para cada unidade de energia descarregada.

### Penalidades (Pesos Adotados):
As penalidades foram ajustadas para que qualquer violação torne o indivíduo significativamente menos apto que um indivíduo que respeite as regras:
* **Violação de SoC (Estado de Carga)**: R$ 1000,00 (Garante que a bateria opere entre 20kWh e 190kWh).
* **SoC Final < SoC Inicial**: R$ 1000,00 (Garante a sustentabilidade do sistema para o dia seguinte).
* **Tempos Mínimos de Operação/Parada do Diesel**: R$ 500,00 (Evita ligar e desligar o gerador em intervalos menores que 2h).
* **Potência Fora dos Limites (Diesel)**: R$ 300,00 (Garante operação entre 20kW e 150kW).

## 3. Operadores Genéticos

### Seleção
* **Método**: Torneio.
* **Descrição**: Três indivíduos são sorteados aleatoriamente da população. O indivíduo com a maior aptidão (menor custo + multas) vence o torneio e é selecionado para ser um dos pais. Este método foi escolhido por manter uma pressão seletiva constante e evitar a dominância prematura de um único indivíduo "super-apto".

### Crossover (Cruzamento)
* **Método**: Ponto Único.
* **Descrição**: Um ponto de corte aleatório entre as 24 horas é escolhido. O filho recebe a programação horária do Pai 1 até esse ponto e a programação do Pai 2 a partir daí.

### Mutação
* **Método**: Mutação de Valor Aleatório.
* **Descrição**: Dada uma taxa de mutação (ex: 10%), uma hora do dia é selecionada aleatoriamente e seus dois genes (Solar e Bateria) são substituídos por novos valores aleatórios entre 0 e 1.

## 4. Inicialização e Critério de Parada

### Inicialização
* A população inicial é gerada de forma **aleatória pura**. Cada indivíduo começa com uma matriz $24 \times 2$ de valores aleatórios uniformemente distribuídos entre 0 e 1. As restrições não são garantidas na largada, sendo responsabilidade da função de aptidão guiar a evolução para soluções válidas.

### Elitismo
* Os **2 melhores indivíduos** de cada geração são copiados diretamente para a próxima geração sem sofrer crossover ou mutação, garantindo que a melhor solução encontrada nunca seja perdida.

### Critério de Parada
* O algoritmo encerra sua execução após atingir o **número fixo de gerações** definido pelo usuário via argumento `--gen` (padrão: 300 gerações).

## 5. Garantia de Viabilidade
Para garantir que a solução final seja viável (zero violações), o sistema utiliza o conceito de **penalidade externa**. À medida que as gerações passam, o AG descarta estratégias que agridem a vida útil da bateria ou as regras de operação do diesel, priorizando o uso inteligente da energia solar disponível.