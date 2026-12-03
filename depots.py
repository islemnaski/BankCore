# Plusieurs clients font des depots sur le meme compte en meme temps

import threading

solde = 0
verrou = threading.Lock()

def deposer(n) :
    global solde
    for i in range(n) :
        verrou.acquire()
        try :
            solde = solde + 10
        finally :
            verrou.release()

def lancer() :
    global solde
    solde = 0
    threads = []
    # Creer 10 clients
    for i in range(10) :
        t = threading.Thread(target=deposer, args=(100,))
        threads.append(t)
    # Lancer les clients
    for t in threads :
        t.start()
    # Attendre la fin des clients
    for t in threads :
        t.join()
    print("Solde final =", solde, "DT")

if __name__ == '__main__' :
    lancer()