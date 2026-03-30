from dataclasses import dataclass, field
from enum import Enum
import numpy as np
import random
import argparse 

# --- DEFINIÇÕES DO PROBLEMA (SUAS CLASSES ORIGINAIS) ---

class FonteEnergia(str, Enum):
    P_solar_T= "SOLAR"
    P_bat_T= "BATERIA"
    P_diesel_T= "DIESEL"

Demanda_diaria={
  "H_00": 40,  "H_01": 35,   "H_02": 30,  "H_03": 28,  "H_04": 28,  "H_05": 32,  "H_06": 50,  "H_07": 75,  "H_08": 95,  "H_09": 110,  "H_10": 120,  "H_11": 125,  "H_12": 120,  "H_13": 115,  "H_14": 110,
  "H_15": 105,  "H_16": 95,  "H_17": 90, "H_18": 100,  "H_19": 110,  "H_20": 105,  "H_21": 90,  "H_22": 70,  "H_23": 55
}

Solar_Max= {
    "Solar_Max_H_00": 0, "Solar_Max_H_01": 0, "Solar_Max_H_02": 0, "Solar_Max_H_03": 0, "Solar_Max_H_04": 0, "Solar_Max_H_05": 0, "Solar_Max_H_06": 10, "Solar_Max_H_07": 30, "Solar_Max_H_08": 60, "Solar_Max_H_09": 90,
    "Solar_Max_H_10": 115, "Solar_Max_H_11": 128, "Solar_Max_H_12": 130, "Solar_Max_H_13": 125, "Solar_Max_H_14": 115, "Solar_Max_H_15": 100, "Solar_Max_H_16": 75, "Solar_Max_H_17": 45, "Solar_Max_H_18": 0, "Solar_Max_H_19": 0,
    "Solar_Max_H_20": 0, "Solar_Max_H_21": 0, "Solar_Max_H_22": 0, "Solar_Max_H_23": 0
}

@dataclass
class BancoBateria:
  capacidade_total: float= 200.0
  soc_inicial: float= 100.0
  soc_min: float= 20.0
  soc_max: float= 190.0
  p_max_descarga: float= 60.0
  p_max_carga: float= 40.0
  eficiencia: float= 0.90
  c_desgaste: float = 0.10

@dataclass
class GeradorDiesel:
   p_min_operacao: float= 20.0
   p_max: float= 150.0
   c_v_geracao: float= 1.20
   c_fx_partida: float= 15.00
   t_min_operacao: int= 2
   t_min_parada: int= 2

# Criando os objetos para usar no código
bat = BancoBateria()
dsl = GeradorDiesel()
lista_demanda = list(Demanda_diaria.values())
lista_solar = list(Solar_Max.values())

# --- IMPLEMENTAÇÃO DO ALGORITMO GENÉTICO ---

# 1. INDIVÍDUO E CROMOSSOMO
class Individuo:
    def __init__(self, genes=None):
        # O cromossomo é uma matriz 24x2 (Hora x Fontes)
       self.genes = genes if genes is not None else np.random.rand(24, 2)
       self.fitness = 0
       self.violacoes = 0
       self.dados = {}

    # 2. FUNÇÃO DE FITNESS
    def calcular_nota(self):
        soc_atual = bat.soc_inicial
        custo_total = 0
        multas = 0
        self.violacoes = 0 # Contador de erros para o relatório
        historico = []

        # Variáveis para regras do diesel (R6)
        tempo_estado = 0
        diesel_ligado = False
        cont_partidas = 0

        for t in range(24):
            # Lógica do Gene (Domínio: 0 a 1)
            solar_gerado = self.genes[t, 0] * lista_solar[t]

            # Decisão da bateria (Gene > 0.5 descarrega, < 0.5 carrega)
            if self.genes[t, 1] > 0.5:
                p_bateria = (self.genes[t, 1] - 0.5) * 2 * bat.p_max_descarga
            else:
                p_bateria = (self.genes[t, 1] - 0.5) * 2 * bat.p_max_carga

            # O Diesel é o que falta para pagar a conta (R1)
            p_diesel = lista_demanda[t] - solar_gerado - p_bateria

            # Verificando se o diesel ligou ou desligou
            ligou = p_diesel > 0.1
            if ligou != diesel_ligado:
                if ligou: # Acionou o gerador
                    cont_partidas += 1
                    if tempo_estado < dsl.t_min_parada: multas += 500; self.violacoes +=1
                else: # Desligou o gerador
                    if tempo_estado < dsl.t_min_operacao: multas += 500; self.violacoes +=1
                tempo_estado = 0

            tempo_estado += 1
            diesel_ligado = ligou

            # Somando custos do diesel (R5)
            if ligou:
                custo_total += p_diesel * dsl.c_v_geracao
                if p_diesel < dsl.p_min_operacao or p_diesel > dsl.p_max:
                    multas += 300; self.violacoes +=1

            # Atualizando a bateria (R4)
            novo_soc = soc_atual - (p_bateria * bat.eficiencia)
            if novo_soc < bat.soc_min or novo_soc > bat.soc_max:
                multas += 1000 ; self.violacoes +=1 # Penalidade por estourar a bateria

            soc_atual = np.clip(novo_soc, bat.soc_min, bat.soc_max)

            # Custo de desgaste da bateria
            if p_bateria > 0:
                custo_total += p_bateria * bat.c_desgaste

            historico.append((solar_gerado, p_bateria, max(0, p_diesel), soc_atual))

        # Regra final: bateria não pode terminar vazia (R7)
        if soc_atual < bat.soc_inicial:
            multas += 1000; self.violacoes +=1

        custo_final = custo_total + (cont_partidas * dsl.c_fx_partida)
        # A fitness é o inverso do custo (queremos o menor custo)
        self.fitness = 1000000 / (custo_final + multas + 1)
        self.dados = {'hist': historico, 'custo': custo_final, 'multas': multas, 'partidas': cont_partidas}

# 3. FUNÇÃO DE SELEÇÃO (TORNEIO)
def selecao(populacao):
   competidores = random.sample(populacao, 3)
   return max(competidores, key=lambda x: x.fitness)

# 4. FUNÇÃO DE CROSSOVER (CRUZAMENTO)
def cruzamento(pai1, pai2):
    ponto = random.randint(1, 22)
    # Junta a primeira parte de um com a segunda do outro
    genes_filho = np.concatenate((pai1.genes[:ponto], pai2.genes[ponto:]), axis=0)
    return Individuo(genes_filho)

# 5. FUNÇÃO DE MUTAÇÃO
def realizar_mutacao(ind,taxa):
    # Chance de mudar uma hora do dia aleatoriamente
    if random.random() < taxa:
        hora_sorteada = random.randint(0, 23)
        ind.genes[hora_sorteada] = np.random.rand(2)

# --- LOOP PRINCIPAL DO AG ---

if __name__ == "__main__":
    # Configuração de argumentos (O que o professor pediu)
    parser = argparse.ArgumentParser()
    parser.add_argument('--pop', type=int, default=100)
    parser.add_argument('--gen', type=int, default=300)
    parser.add_argument('--mut', type=float, default=0.1)
    args = parser.parse_args()

    pop = [Individuo() for _ in range(args.pop)]
    
    print("| Geração | Melhor Fitness | Média Fitness | Custo Melhor | Violações |")
    print("|---------|----------------|---------------|--------------|-----------|")

    for g in range(args.gen):
        for i in pop: i.calcular_nota()
        pop.sort(key=lambda x: x.fitness, reverse=True)
        
        if g % 50 == 0 or g == args.gen - 1:
            fits = [ind.fitness for ind in pop]
            melhor = pop[0]
            print(f"| {g:7d} | {melhor.fitness:14.2f} | {np.mean(fits):13.2f} | R${melhor.dados['custo']:10.2f} | {melhor.violacoes:9d} |")

        nova_geracao = pop[:2] # Elitismo
        while len(nova_geracao) < args.pop:
            p1, p2 = selecao(pop), selecao(pop)
            filho = cruzamento(p1, p2)
            realizar_mutacao(filho, args.mut)
            nova_geracao.append(filho)
        pop = nova_geracao

    vencedor = pop[0]
    vencedor.calcular_nota()
    
    print("\n### Tabela da Melhor Solução Encontrada")
    print("| Hora | Solar (kW) | Bateria (kW) | Diesel (kW) | SoC (%) |")
    print("|------|------------|--------------|-------------|---------|")
    for t, h in enumerate(vencedor.dados['hist']):
        print(f"| {t:02d}h  | {h[0]:10.1f} | {h[1]:12.1f} | {h[2]:11.1f} | {h[3]:7.1f} |")
    
    print(f"\n**Valor da Aptidão:** {vencedor.fitness:.4f}")
    print(f"**Número de Violações:** {vencedor.violacoes}")