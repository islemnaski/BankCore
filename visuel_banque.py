# Visualisation complete de la banque
# - 3 agences (Tunis, Sfax, Sousse) = 3 PROCESSUS
# - dans chaque agence : 2 guichets (Semaphore) et des clients (THREADS)
# - les soldes sont dans une memoire partagee (Array), un verrou par compte (Lock)
# - les agences envoient ce qu'elles font a la fenetre par une Queue
# - on peut aussi faire un depot ou un virement a la main

import multiprocessing as mp
import threading, time, random
import tkinter as tk

NB_COMPTES = 5
SOLDE_INITIAL = 1000
AGENCES = ["Tunis", "Sfax", "Sousse"]
NB_GUICHETS = 2
NB_CLIENTS = 8          # clients par agence


# ---------- Operations bancaires (avec verrous) ----------

def depot(soldes, verrous, compte, montant) :
    with verrous[compte] :
        soldes[compte] = soldes[compte] + montant

def virement(soldes, verrous, source, dest, montant) :
    # toujours le plus petit compte en premier pour eviter l'interblocage
    premier = min(source, dest)
    second = max(source, dest)
    with verrous[premier] :
        with verrous[second] :
            if soldes[source] < montant :
                return False
            soldes[source] = soldes[source] - montant
            soldes[dest] = soldes[dest] + montant
            return True


# ---------- Ce qui se passe dans une agence (processus) ----------

def client(nomAgence, nomClient, soldes, verrous, guichets, postes, verrouPostes, q) :
    guichets.acquire()                    # attendre un guichet libre
    try :
        with verrouPostes :
            num = postes.index("libre")
            postes[num] = nomClient
        time.sleep(random.uniform(0.3, 0.8))
        if random.randint(1, 3) == 1 :
            compte = random.randint(0, NB_COMPTES - 1)
            montant = random.randint(10, 100)
            q.put(("guichet", nomAgence, num, nomClient + "\nDepot " + str(montant) + " DT\ncompte " + str(compte + 1)))
            depot(soldes, verrous, compte, montant)
            q.put(("depot", nomAgence, nomClient + " depose " + str(montant) + " DT sur le compte " + str(compte + 1), montant))
        else :
            source = random.randint(0, NB_COMPTES - 1)
            dest = (source + random.randint(1, NB_COMPTES - 1)) % NB_COMPTES
            montant = random.randint(50, 400)
            q.put(("guichet", nomAgence, num, nomClient + "\nVirement " + str(montant) + " DT\n" + str(source + 1) + " -> " + str(dest + 1)))
            if virement(soldes, verrous, source, dest, montant) :
                q.put(("virement", nomAgence, nomClient + " vire " + str(montant) + " DT du compte " + str(source + 1) + " vers " + str(dest + 1), 0))
            else :
                q.put(("refus", nomAgence, nomClient + " : virement de " + str(montant) + " DT REFUSE (solde insuffisant)", 0))
        time.sleep(random.uniform(1, 2))  # temps au guichet
        with verrouPostes :
            postes[num] = "libre"
        q.put(("libre", nomAgence, num, ""))
    finally :
        guichets.release()                # liberer le guichet

def agence(nomAgence, soldes, verrous, q) :
    q.put(("journal", nomAgence, "Agence " + nomAgence + " ouverte (processus " + str(mp.current_process().pid) + ")", 0))
    guichets = threading.Semaphore(NB_GUICHETS)
    postes = ["libre"] * NB_GUICHETS
    verrouPostes = threading.Lock()
    threads = []
    for i in range(NB_CLIENTS) :
        nomClient = nomAgence[0:2] + "-Client" + str(i + 1)
        t = threading.Thread(target=client, args=(nomAgence, nomClient, soldes, verrous, guichets, postes, verrouPostes, q))
        threads.append(t)
    for t in threads :
        t.start()
    for t in threads :
        t.join()
    q.put(("fermee", nomAgence, "Agence " + nomAgence + " fermee", 0))


# ---------- La fenetre ----------

def ecrireJournal(texte) :
    t = round(time.time() - debut, 1) if debut > 0 else 0
    zoneJournal.insert(tk.END, str(t) + " s  " + texte + "\n")
    zoneJournal.see(tk.END)

def lancerJournee() :
    global processus, debut, agencesOuvertes
    if agencesOuvertes > 0 :
        return
    debut = time.time()
    agencesOuvertes = len(AGENCES)
    processus = []
    for nom in AGENCES :
        p = mp.Process(target=agence, args=(nom, soldes, verrous, q))
        processus.append(p)
        p.start()
    ecrireJournal("===== Debut de la journee : 3 agences = 3 processus =====")

def depotManuel() :
    global totalAttendu, nbDepots
    try :
        compte = int(entreeCompte.get()) - 1
        montant = int(entreeMontant.get())
    except ValueError :
        ecrireJournal("Erreur : entrez des nombres")
        return
    if compte < 0 or compte >= NB_COMPTES or montant <= 0 :
        ecrireJournal("Erreur : compte de 1 a 5 et montant positif")
        return
    depot(soldes, verrous, compte, montant)
    totalAttendu = totalAttendu + montant
    nbDepots = nbDepots + 1
    ecrireJournal("[Manuel] depot de " + str(montant) + " DT sur le compte " + str(compte + 1))

def virementManuel() :
    global nbVirements, nbRefus
    try :
        source = int(entreeSource.get()) - 1
        dest = int(entreeDest.get()) - 1
        montant = int(entreeMontantV.get())
    except ValueError :
        ecrireJournal("Erreur : entrez des nombres")
        return
    if source < 0 or source >= NB_COMPTES or dest < 0 or dest >= NB_COMPTES or source == dest or montant <= 0 :
        ecrireJournal("Erreur : deux comptes differents de 1 a 5 et montant positif")
        return
    if virement(soldes, verrous, source, dest, montant) :
        nbVirements = nbVirements + 1
        ecrireJournal("[Manuel] virement de " + str(montant) + " DT du compte " + str(source + 1) + " vers " + str(dest + 1))
    else :
        nbRefus = nbRefus + 1
        ecrireJournal("[Manuel] virement REFUSE : solde insuffisant")

def rafraichir() :
    global totalAttendu, nbDepots, nbVirements, nbRefus, agencesOuvertes
    # lire les messages envoyes par les agences
    while not q.empty() :
        msg = q.get()
        typeMsg = msg[0]
        nomAgence = msg[1]
        if typeMsg == "guichet" :
            num = msg[2]
            labelsGuichets[nomAgence][num].config(text=msg[3], bg="orange")
        elif typeMsg == "libre" :
            num = msg[2]
            labelsGuichets[nomAgence][num].config(text="Guichet " + str(num + 1) + "\nlibre", bg="lightgreen")
        else :
            ecrireJournal("[" + nomAgence + "] " + msg[2])
            if typeMsg == "depot" :
                totalAttendu = totalAttendu + msg[3]
                nbDepots = nbDepots + 1
            elif typeMsg == "virement" :
                nbVirements = nbVirements + 1
            elif typeMsg == "refus" :
                nbRefus = nbRefus + 1
            elif typeMsg == "fermee" :
                agencesOuvertes = agencesOuvertes - 1
                labelsEtat[nomAgence].config(text=nomAgence + " (fermee)", bg="grey")
                if agencesOuvertes == 0 :
                    ecrireJournal("===== Fin de la journee =====")
            elif typeMsg == "journal" :
                labelsEtat[nomAgence].config(text=nomAgence + " (ouverte)", bg="lightblue")

    # afficher les comptes
    for i in range(NB_COMPTES) :
        labelsComptes[i].config(text="Compte " + str(i + 1) + " : " + str(soldes[i]) + " DT")
    totalReel = sum(soldes[:])
    labelTotal.config(text="Total reel = " + str(totalReel) + " DT\nTotal attendu (audit) = " + str(totalAttendu) + " DT")
    if totalReel == totalAttendu :
        labelTotal.config(bg="lightgreen")
    else :
        labelTotal.config(bg="red")
    labelStats.config(text="Depots : " + str(nbDepots) + "   Virements : " + str(nbVirements) + "   Refuses : " + str(nbRefus))
    fenetre.after(100, rafraichir)

def lancer() :
    global fenetre, soldes, verrous, q, debut, agencesOuvertes
    global totalAttendu, nbDepots, nbVirements, nbRefus
    global labelsGuichets, labelsEtat, labelsComptes, labelTotal, labelStats, zoneJournal
    global entreeCompte, entreeMontant, entreeSource, entreeDest, entreeMontantV

    # memoire partagee entre les processus
    soldes = mp.Array('i', [SOLDE_INITIAL] * NB_COMPTES, lock=False)
    verrous = []
    for i in range(NB_COMPTES) :
        verrous.append(mp.Lock())
    q = mp.Queue()

    debut = 0
    agencesOuvertes = 0
    totalAttendu = SOLDE_INITIAL * NB_COMPTES
    nbDepots = 0
    nbVirements = 0
    nbRefus = 0

    fenetre = tk.Tk()
    fenetre.title("BankCore - Banque multi-agences")

    tk.Label(fenetre, text="Chaque agence est un PROCESSUS, chaque client est un THREAD.\n"
                           "Les guichets sont limites par un SEMAPHORE, chaque compte est protege par un VERROU.",
             font=("Arial", 11, "bold")).grid(row=0, column=0, columnspan=4, pady=8)

    # les 3 agences
    labelsGuichets = {}
    labelsEtat = {}
    for j in range(len(AGENCES)) :
        nom = AGENCES[j]
        cadre = tk.Frame(fenetre, bd=2, relief="groove")
        cadre.grid(row=1, column=j, padx=8, pady=5)
        labelsEtat[nom] = tk.Label(cadre, text=nom + " (fermee)", font=("Arial", 12, "bold"), bg="grey", width=22)
        labelsEtat[nom].pack(pady=3)
        labelsGuichets[nom] = []
        for k in range(NB_GUICHETS) :
            l = tk.Label(cadre, text="Guichet " + str(k + 1) + "\nlibre", bg="lightgreen", width=22, height=4)
            l.pack(pady=3)
            labelsGuichets[nom].append(l)

    # les comptes
    cadreComptes = tk.Frame(fenetre, bd=2, relief="groove")
    cadreComptes.grid(row=1, column=3, padx=8, pady=5, sticky="n")
    tk.Label(cadreComptes, text="Comptes (memoire partagee)", font=("Arial", 11, "bold")).pack(pady=3)
    labelsComptes = []
    for i in range(NB_COMPTES) :
        l = tk.Label(cadreComptes, font=("Arial", 11))
        l.pack()
        labelsComptes.append(l)
    labelTotal = tk.Label(cadreComptes, font=("Arial", 10, "bold"), width=28)
    labelTotal.pack(pady=5)

    labelStats = tk.Label(fenetre, font=("Arial", 11, "bold"), fg="darkblue")
    labelStats.grid(row=2, column=0, columnspan=4, pady=5)

    # boutons et formulaires
    cadreActions = tk.Frame(fenetre)
    cadreActions.grid(row=3, column=0, columnspan=4, pady=5)

    tk.Button(cadreActions, text="Lancer la journee (3 agences)", bg="lightblue",
              command=lancerJournee).grid(row=0, column=0, padx=10, rowspan=2)

    tk.Label(cadreActions, text="Depot : compte").grid(row=0, column=1)
    entreeCompte = tk.Entry(cadreActions, width=4)
    entreeCompte.grid(row=0, column=2)
    tk.Label(cadreActions, text="montant").grid(row=0, column=3)
    entreeMontant = tk.Entry(cadreActions, width=6)
    entreeMontant.grid(row=0, column=4)
    tk.Button(cadreActions, text="Deposer", command=depotManuel).grid(row=0, column=5, padx=5)

    tk.Label(cadreActions, text="Virement : de").grid(row=1, column=1)
    entreeSource = tk.Entry(cadreActions, width=4)
    entreeSource.grid(row=1, column=2)
    tk.Label(cadreActions, text="vers").grid(row=1, column=3)
    entreeDest = tk.Entry(cadreActions, width=6)
    entreeDest.grid(row=1, column=4)
    tk.Label(cadreActions, text="montant").grid(row=1, column=5)
    entreeMontantV = tk.Entry(cadreActions, width=6)
    entreeMontantV.grid(row=1, column=6)
    tk.Button(cadreActions, text="Virer", command=virementManuel).grid(row=1, column=7, padx=5)

    zoneJournal = tk.Text(fenetre, width=110, height=12, font=("Courier", 9))
    zoneJournal.grid(row=4, column=0, columnspan=4, padx=10, pady=8)

    rafraichir()
    fenetre.mainloop()

if __name__ == '__main__' :
    lancer()