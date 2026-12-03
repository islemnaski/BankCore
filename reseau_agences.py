# Trois agences (processus) qui partagent les memes comptes

import multiprocessing as mp
import threading, random, time

def virement(soldes, verrous, source, dest, montant) :
    premier = min(source, dest)
    second = max(source, dest)
    with verrous[premier] :
        with verrous[second] :
            if soldes[source] >= montant :
                soldes[source] = soldes[source] - montant
                soldes[dest] = soldes[dest] + montant
                return True
    return False

def client(nom, soldes, verrous, guichets, q) :
    with guichets :
        source = random.randint(0, 4)
        dest = random.randint(0, 4)
        if source != dest :
            montant = random.randint(10, 200)
            if virement(soldes, verrous, source, dest, montant) :
                q.put(nom)
        time.sleep(random.uniform(0.5, 1))   # el client y9a3ed chwaya 9oddem el guichet

def agence(nom, soldes, verrous, q) :
    print("Agence", nom, "ouverte")
    guichets = threading.Semaphore(3)
    threads = []
    for i in range(10) :
        t = threading.Thread(target=client, args=(nom, soldes, verrous, guichets, q))
        threads.append(t)
        t.start()
    for t in threads :
        t.join()
    print("Agence", nom, "fermee")

def audit(q) :
    nb = 0
    while True :
        msg = q.get()
        if msg is None :
            break
        nb = nb + 1
    print("Audit :", nb, "virements reussis")

def lancer() :
    soldes = mp.Array('i', [1000, 1000, 1000, 1000, 1000])
    verrous = []
    for i in range(5) :
        verrous.append(mp.Lock())
    q = mp.Queue()

    pAudit = mp.Process(target=audit, args=(q,))
    p1 = mp.Process(target=agence, args=("Tunis", soldes, verrous, q))
    p2 = mp.Process(target=agence, args=("Sfax", soldes, verrous, q))
    p3 = mp.Process(target=agence, args=("Sousse", soldes, verrous, q))

    pAudit.start()
    p1.start() ; p2.start() ; p3.start()
    p1.join() ; p2.join() ; p3.join()
    q.put(None)
    pAudit.join()

    print("Soldes :", soldes[:])
    print("Total =", sum(soldes[:]), "DT")

if __name__ == '__main__' :
    lancer()