import depots, virements, agence, reseau_agences, interets, visuel_agence, visuel_banque

if __name__ == '__main__' :
    choix = ""
    while choix != "0" :
        print("")
        print("1. Depots")
        print("2. Virements")
        print("3. Agence")
        print("4. Reseau d'agences")
        print("5. Interets")
        print("6. Visualisation de l'agence")
        print("7. Visualisation de la banque complete")
        print("0. Quitter")
        choix = input("Votre choix : ")
        if choix == "1" :
            depots.lancer()
        elif choix == "2" :
            virements.lancer()
        elif choix == "3" :
            agence.lancer()
        elif choix == "4" :
            reseau_agences.lancer()
        elif choix == "5" :
            interets.lancer()
        elif choix == "6" :
            visuel_agence.lancer()
        elif choix == "7" :
            visuel_banque.lancer()