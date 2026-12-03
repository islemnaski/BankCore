# Une agence avec 3 guichets et 10 clients

import threading, time, random

soldes = [1000, 1000, 1000, 1000, 1000]
verrous = [threading.Lock(), threading.Lock(), threading.Lock(), threading.Lock(), threading.Lock()]
guichets = threading.Semaphore(3)

def virement(source, dest, montant) :
    premier = min(source, dest)
    second = max(source, dest)
    with verrous[premier] :
        with verrous[second] :
            if soldes[source] >= montant :
                soldes[source] = soldes[source] - montant
                soldes[dest] = soldes[dest] + montant

class Client(threading.Thread) :
    def __init__(self, nom) :
        threading.Thread.__init__(self)
        self.name = nom

    def run(self) :
        with guichets :
            print(self.name, "est au guichet")
            source = random.randint(0, 4)
            dest = random.randint(0, 4)
            if source != dest :
                montant = random.randint(10, 300)
                virement(source, dest, montant)
                print(self.name, ": virement de", montant, "DT du compte", source, "vers", dest)
            time.sleep(1)
            print(self.name, "quitte le guichet")

def lancer() :
    clients = []
    for i in range(10) :
        c = Client("Client-" + str(i))
        clients.append(c)
    for c in clients :
        c.start()
    for c in clients :
        c.join()
    print("Soldes :", soldes)
    print("Total =", sum(soldes), "DT")

if __name__ == '__main__' :
    lancer()