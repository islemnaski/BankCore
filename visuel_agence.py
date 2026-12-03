# Visualisation de l'agence : sequentiel (1 client a la fois) ou concurrent (3 clients en meme temps)
# Chaque client est un thread. Le semaphore donne le nombre de guichets ouverts.

import threading, time
import tkinter as tk

NB_CLIENTS = 10
DUREE_SERVICE = 4     # chaque client reste 4 secondes au guichet

# Donnees partagees entre les threads et la fenetre (protegees par un verrou)
verrou = threading.Lock()
attente = []
postes = ["ferme", "ferme", "ferme"]
termines = []
journal = []
debut = 0
fin = 0
nbGuichets = 3
guichets = threading.Semaphore(3)

def ecrire(message) :
    # ajoute une ligne au journal avec le temps depuis le debut
    t = round(time.time() - debut, 1)
    journal.append(str(t) + " s : " + message)

class Client(threading.Thread) :
    def __init__(self, nom) :
        threading.Thread.__init__(self)
        self.name = nom

    def run(self) :
        global fin
        with verrou :
            ecrire(self.name + " attend un guichet")
        guichets.acquire()          # attendre un guichet libre
        try :
            with verrou :
                attente.remove(self.name)
                num = postes.index("libre")
                postes[num] = self.name
                ecrire(self.name + " est servi au guichet " + str(num + 1))
            time.sleep(DUREE_SERVICE)   # le client est servi
            with verrou :
                postes[num] = "libre"
                termines.append(self.name)
                ecrire(self.name + " a fini")
                if len(termines) == NB_CLIENTS :
                    fin = time.time()
        finally :
            guichets.release()      # liberer le guichet

def demarrer(n) :
    global debut, fin, nbGuichets, guichets
    if len(attente) > 0 :
        return                      # une simulation est deja en cours
    nbGuichets = n
    guichets = threading.Semaphore(n)
    for i in range(3) :
        if i < n :
            postes[i] = "libre"
        else :
            postes[i] = "ferme"
    termines.clear()
    journal.clear()
    zoneJournal.delete("1.0", tk.END)
    debut = time.time()
    fin = 0
    if n == 1 :
        ecrire("MODE SEQUENTIEL : 1 seul guichet, les clients passent un par un")
    else :
        ecrire("MODE CONCURRENT : 3 guichets, 3 clients sont servis en meme temps")
    clients = []
    for i in range(NB_CLIENTS) :
        c = Client("Client-" + str(i))
        attente.append(c.name)
        clients.append(c)
    for c in clients :
        c.start()

def rafraichir() :
    with verrou :
        labelAttente.config(text="FILE D'ATTENTE\n(threads bloques)\n\n" + "\n".join(attente))
        occupes = 0
        for i in range(3) :
            if postes[i] == "ferme" :
                labelsGuichets[i].config(text="Guichet " + str(i + 1) + "\nferme", bg="grey")
            elif postes[i] == "libre" :
                labelsGuichets[i].config(text="Guichet " + str(i + 1) + "\nlibre", bg="lightgreen")
            else :
                labelsGuichets[i].config(text="Guichet " + str(i + 1) + "\n" + postes[i], bg="orange")
                occupes = occupes + 1
        labelTermines.config(text="TERMINES\n\n" + "\n".join(termines))
        # nouvelles lignes du journal
        while len(journal) > 0 :
            zoneJournal.insert(tk.END, journal.pop(0) + "\n")
            zoneJournal.see(tk.END)
        # chrono
        if debut == 0 :
            chrono = 0
        elif fin == 0 :
            chrono = time.time() - debut
        else :
            chrono = fin - debut
        labelInfo.config(text="Clients servis en meme temps : " + str(occupes) + " / " + str(nbGuichets)
                         + "      Chrono : " + str(round(chrono, 1)) + " s")
    fenetre.after(100, rafraichir)

def lancer() :
    global fenetre, labelAttente, labelsGuichets, labelTermines, labelInfo, zoneJournal
    fenetre = tk.Tk()
    fenetre.title("BankCore - Programmation concurrente")

    explication = ("Chaque client est un THREAD. Le SEMAPHORE donne le nombre de guichets.\n"
                   "Sequentiel = 1 client a la fois.   Concurrent = plusieurs clients en meme temps.")
    tk.Label(fenetre, text=explication, font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=5, pady=10)

    labelAttente = tk.Label(fenetre, width=18, height=15, bg="lightblue", justify="center")
    labelAttente.grid(row=1, column=0, padx=10)

    labelsGuichets = []
    for i in range(3) :
        l = tk.Label(fenetre, width=13, height=5, font=("Arial", 12, "bold"))
        l.grid(row=1, column=i + 1, padx=8)
        labelsGuichets.append(l)

    labelTermines = tk.Label(fenetre, width=18, height=15, bg="lightgrey", justify="center")
    labelTermines.grid(row=1, column=4, padx=10)

    labelInfo = tk.Label(fenetre, font=("Arial", 12, "bold"), fg="darkblue")
    labelInfo.grid(row=2, column=0, columnspan=5, pady=8)

    tk.Button(fenetre, text="1) Mode sequentiel (1 guichet)", width=30,
              command=lambda : demarrer(1)).grid(row=3, column=0, columnspan=2, pady=5)
    tk.Button(fenetre, text="2) Mode concurrent (3 guichets)", width=30,
              command=lambda : demarrer(3)).grid(row=3, column=3, columnspan=2, pady=5)

    zoneJournal = tk.Text(fenetre, width=95, height=10, font=("Courier", 9))
    zoneJournal.grid(row=4, column=0, columnspan=5, padx=10, pady=10)

    rafraichir()
    fenetre.mainloop()

if __name__ == '__main__' :
    lancer()