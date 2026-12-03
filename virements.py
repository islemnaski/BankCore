# Deux clients font des virements croises entre le compte A et le compte B

import threading, time

soldes = {"A" : 1000, "B" : 1000}
verrous = {"A" : threading.Lock(), "B" : threading.Lock()}

def virement(source, dest, montant) :
    # on prend toujours le verrou de A avant celui de B
    premier = min(source, dest)
    second = max(source, dest)
    with verrous[premier] :
        time.sleep(0.5)
        with verrous[second] :
            soldes[source] = soldes[source] - montant
            soldes[dest] = soldes[dest] + montant
            print(threading.current_thread().name, ": virement de", montant, "DT de", source, "vers", dest)

def lancer() :
    soldes["A"] = 1000
    soldes["B"] = 1000
    t1 = threading.Thread(target=virement, args=("A", "B", 100), name="Client-1")
    t2 = threading.Thread(target=virement, args=("B", "A", 50), name="Client-2")
    t1.start() ; t2.start()
    t1.join() ; t2.join()
    print("Soldes :", soldes)

if __name__ == '__main__' :
    lancer()