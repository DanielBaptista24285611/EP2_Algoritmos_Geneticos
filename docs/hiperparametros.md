# Estudo de Hiperparâmetros: Algoritmo Genético

Este documento apresenta a análise experimental baseada nos testes executados no terminal, comparando duas configurações de parâmetros para a otimização da microrede.

## 1. Metodologia

Foram realizados dois testes principais variando a população e a taxa de mutação. O critério de parada em ambos foi de 300 gerações.

---

## 2. Experimentos:

### Experimento 1: Configuração Padrão

Neste teste, utilizou-se a configuração padrão sugerida, mas o algoritmo não conseguiu converter para uma solução totalmente viável dentro do limite de gerações.

* **Tamanho da População**: 100
* **Taxa de Mutação**: 0.10 (10%)
* **Gerações**: 300

### Resultados Alcançados
| Métrica | Valor Final |
| :--- | :--- |
| Melhor Fitness | 578.46 |
| Custo Operacional | R$ 1.227,73 |
| Geração de Convergência | Estagnou em ~250 |
| Número de Violações | 1 |

### Gráfico de Convergência (Cenário 1)
```mermaid
xychart-beta
    title "Evolução do Fitness — pop=100, mut=0.1"
    x-axis "Geração" [0, 50, 100, 150, 200, 250, 299]
    y-axis "Fitness" 300 --> 600
    line [337.79, 501.70, 547.62, 556.15, 569.47, 577.57, 578.46]
```

### Experimento 2: Configuração Estável (Melhor Resultado)

Neste teste, com uma população menor mas mutação ajustada, o algoritmo encontrou uma solução viável com zero violações muito rapidamente.

* Tamanho da População: 50
* Taxa de Mutação: 0.05 (5%)
* Gerações: 300

### Resultados Alcançados

| Métrica | Valor Final |
| :--- | :--- |
| Melhor Fitness | 720.46 |
| Custo Operacional | R$ 1.387,00 |
| Geração de Convergência | ~ 200 |
| Número de Violações | 0|

### Gráfico de Convergência (Cenário 2)

```mermaid
xychart-beta
    title "Evolução do Fitness — pop=50, mut=0.05"
    x-axis "Geração" [0, 50, 100, 150, 200, 250, 299]
    y-axis "Fitness" 300 --> 800
    line [323.78, 672.52, 697.22, 713.43, 720.46, 720.46, 720.46]
```