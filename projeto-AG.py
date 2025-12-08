import math as m
import random as rndm

X_MIN = -1
X_MAX = 2

NUM_BITS = 30
SIZE_POP = 60
MAX_ITERATIONS = 50

TAXA_MUT = 0.1
TAXA_CROSS = 0.8

# limites da funcao: -1, 2

class individuo:
    def __init__ (self):
        self.cromossomo = [rndm.randint(0,1) for _ in range(NUM_BITS)]  # cadeia de bits
        self.x = 0  # valor real
        self.fitness = 0  # valor da funcao de fitness
        self.fitness_roleta = 0 # valor de fitness com um offset pra selecao da roleta nao dar errado, ao que ela nao funciona com valores negativos.

    def convert(self):
        base10 = 0  # valor em base 10

        # converte cadeia binaria em valor decimal 
        for bit in self.cromossomo:
            base10 = (base10 << 1) | bit
        
        # formula de mapeamento pro valor real na funcao
        self.x = X_MIN + (X_MAX - X_MIN) * base10 / (2**NUM_BITS - 1)
    
    def avaliar(self):
        self.convert()  # converte o valor da cadeia binaria do individuo em um valor real

        # aplica a funcao dada no valor real pra definir o fitness. como queremos maximizar a funcao, o fitness tem que ser o maior possivel
        fitness = self.x * m.sin(10 * m.pi * self.x) + 1 
        self.fitness = fitness  # guarda no individuo seu valor de fitness
        self.fitness_roleta = fitness + 2

        return fitness
    
def selecao(populacao): # algoritmo usado: selecao por roleta
    fitness_total = sum(ind.fitness_roleta for ind in populacao)
    rand = rndm.uniform(0, fitness_total)
    total_parcial = 0
    
    for ind in populacao:
        total_parcial += ind.fitness_roleta
        if total_parcial >= rand:
            return ind
            
    # Caso de segurança (se arredondamento de float falhar, retorna o último)
    return populacao[-1]

def crossover(pai1, pai2):
    # crossover de 2 pontos
    # selecao de pontos de corte do crossover de forma aleatoria
    corte1 = rndm.randint(0, NUM_BITS - 1)
    corte2 = rndm.randint(corte1, NUM_BITS - 1)

    # formacao dos dois filhos
    filho1 = pai1.cromossomo[0:corte1] + pai2.cromossomo[corte1:corte2] + pai1.cromossomo[corte2:]
    filho2 = pai2.cromossomo[0:corte1] + pai1.cromossomo[corte1:corte2] + pai2.cromossomo[corte2:]

    # instanciacao de novos individuos com os cromossomos de crossover
    #filho 1
    ind1 = individuo()
    ind1.cromossomo = filho1

    # filho 2
    ind2 = individuo()
    ind2.cromossomo = filho2

    return ind1, ind2

def mutacao(ind):
    mutacao = rndm.randint(0, NUM_BITS - 1)
    ind.cromossomo[mutacao] = 1 - ind.cromossomo[mutacao]

    return ind

def main():
    # inicializacao da populacao
    populacao = [individuo() for _ in range(SIZE_POP)]

    # avaliacao de cada individuo
    for ind in populacao:
        ind.avaliar()

    '''
    ----------------------------------------------------------------------------------------------------------------------------
    ITERACOES
    ----------------------------------------------------------------------------------------------------------------------------
    '''

    # popula a nova geracao de cada iteracao
    for _ in range(MAX_ITERATIONS):
        melhor_ind = max(populacao, key=lambda i: i.fitness)    # individuo com melhor fitness da geracvao
        nova_pop = []   # populacao de filhos que vai ser preenchida 

        # elitismo: mantem inalterado o melhor individuo da populacao na proxima geracao
        elite = individuo()
        elite.cromossomo = melhor_ind.cromossomo[:]
        elite.x = melhor_ind.x
        elite.fitness = melhor_ind.fitness
        elite.fitness_roleta = melhor_ind.fitness_roleta
        nova_pop.append(elite)

        while len(nova_pop) < SIZE_POP:
            # selecao
            pai1 = selecao(populacao)
            pai2 = selecao(populacao)

            # crossover
            if rndm.random() <= TAXA_CROSS:
                filho1, filho2 = crossover(pai1, pai2)
            else:
                filho1, filho2 = individuo(), individuo()
                filho1.cromossomo = pai1.cromossomo[:]
                filho2.cromossomo = pai2.cromossomo[:]

            # mutacao
            if rndm.random() <= TAXA_MUT:
                mutacao(filho1)
            if rndm.random() <= TAXA_MUT:
                mutacao(filho2)
            
            # avaliacao e insercao
            filho1.avaliar()
            filho2.avaliar()

            nova_pop.append(filho1)
            if len(nova_pop) < SIZE_POP:    # garante que a quantidade de individuos em cada geracao fica inalterada (por conta do elitismo, pode ser que o filho2 nao precise ser adicionado)
                nova_pop.append(filho2)
            
        populacao = nova_pop

        media_fitness = 0
        media_xreal = 0

        for ind in populacao:
            fitness = ind.fitness
            media_fitness += fitness
            media_xreal += ind.x

        media_fitness /= SIZE_POP
        media_xreal /= SIZE_POP

        print(f"\nmedia fitness: {media_fitness}")
        print(f"media dos valores: {media_xreal}")
        print(f"melhor individuo (x): {melhor_ind.x}")
        print(f"melhor individuo (y): {melhor_ind.fitness}\n")

main()