# Calcul des interets des comptes : sequentiel ou avec un Pool de processus

import multiprocessing as mp
import time, random

def calculInterets(solde) :
    s = solde
    for jour in range(365) :
        for k in range(100) :
            s = s + s * 0.03 / 36500
    return s - solde

def lancer() :
    comptes = []
    for i in range(2000) :
        comptes.append(random.randint(100, 10000))

    # Sequentiel
    startTime = time.time()
    res = []
    for c in comptes :
        res.append(calculInterets(c))
    endTime = time.time()
    print("Temps sequentiel =", endTime - startTime)

    # Avec un Pool de processus
    startTime = time.time()
    p = mp.Pool(4)
    res = p.map(calculInterets, comptes)
    p.close()
    p.join()
    endTime = time.time()
    print("Temps avec Pool =", endTime - startTime)

if __name__ == '__main__' :
    lancer()