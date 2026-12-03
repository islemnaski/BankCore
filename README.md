# BankCore 🏦

**Une banque multi-agences qui ne perd jamais un dinar.**

Projet du module *Systèmes parallèles et distribués* (ISAMM, 2026-2027).
BankCore simule une banque avec trois agences (Tunis, Sfax et Sousse) qui travaillent en même temps sur les mêmes comptes. Le projet montre comment la **programmation concurrente** rend le système plus rapide, et comment la **synchronisation** garantit que les comptes restent cohérents.

---

## Problématique

Quand plusieurs clients font des opérations en même temps sur des comptes partagés, trois risques apparaissent :

| Risque | Ce qui se passe |
|---|---|
| **Situation de compétition** | Deux dépôts lisent le même solde en même temps, et l'un écrase l'autre : de l'argent disparaît. |
| **Interblocage** | Un virement de A vers B et un virement de B vers A s'attendent mutuellement, pour toujours. |
| **Surcharge** | Trop de clients arrivent pour un nombre limité de guichets. |

**Question :** comment servir beaucoup de clients en même temps, sans perdre d'argent et sans bloquer le système ?

## Solution

- Chaque **client** est un **thread**.
- Chaque **agence** est un **processus**.
- Les **comptes** sont en **mémoire partagée**, avec **un verrou par compte**.
- Un **sémaphore** limite le nombre de clients servis aux guichets.
- Un processus **audit** reçoit les virements réussis par une **Queue** et vérifie le total.

```
Processus principal
 ├── Processus « Tunis »   ── threads clients (Semaphore = guichets)
 ├── Processus « Sfax »    ── threads clients
 ├── Processus « Sousse »  ── threads clients
 └── Processus « Audit »   <── Queue (un message par virement réussi)

Mémoire partagée : soldes (mp.Array) + un mp.Lock par compte
```

---

## Structure du projet

| Fichier | Rôle | Notions utilisées |
|---|---|---|
| `main.py` | Menu qui lance chaque partie | — |
| `depots.py` | 10 clients déposent en même temps sur un même compte | Threads, `Lock`, section critique |
| `virements.py` | 2 clients font des virements croisés (A → B et B → A) | Plusieurs `Lock`, ordre des verrous contre l'interblocage |
| `agence.py` | Une agence avec des guichets et 10 clients | Threads par héritage (`class Client(threading.Thread)`), `Semaphore` |
| `reseau_agences.py` | 3 agences en parallèle sur les mêmes comptes, plus un audit | `mp.Process`, `mp.Array`, `mp.Lock`, `mp.Queue`, signal de fin `None` |
| `interets.py` | Calcul des intérêts de 2 000 comptes, en séquentiel puis en parallèle | `mp.Pool`, `map`, GIL |
| `visuel_agence.py` | Fenêtre qui compare 1 guichet et 3 guichets, avec un chrono | Threads, `Semaphore`, `Lock`, `tkinter` |
| `visuel_banque.py` | Fenêtre avec les 3 agences, les comptes, l'audit et des opérations manuelles | Processus, threads, `Semaphore`, mémoire partagée, `Queue`, `tkinter` |

## Mécanismes de synchronisation

| Mécanisme | Où | Utilité |
|---|---|---|
| `threading.Lock` / `mp.Lock` | Un verrou par compte | Un seul client à la fois modifie un solde |
| Ordre des verrous (`min` puis `max`) | Fonction `virement()` | Empêche l'attente circulaire, donc l'interblocage |
| `threading.Semaphore` | Les guichets | Limite le nombre de clients servis en même temps |
| `mp.Array` | Les soldes | Partage les comptes entre les processus |
| `mp.Queue` | Entre les agences et l'audit | Communication entre processus (producteur / consommateur) |
| `mp.Pool` | Le calcul des intérêts | Répartit un calcul lourd sur plusieurs cœurs |

---

## Installation et lancement

**Prérequis :** Python 3.8 ou plus. Aucune bibliothèque externe à installer : le projet utilise uniquement la bibliothèque standard (`threading`, `multiprocessing`, `time`, `random`, `tkinter`).

```bash
git clone https://github.com/<votre-nom>/BankCore.git
cd BankCore
python main.py
```

On peut aussi lancer chaque partie séparément :

```bash
python depots.py
python virements.py
python agence.py
python reseau_agences.py
python interets.py
python visuel_agence.py
```

> Sous Windows, si `python` n'est pas reconnu, utilisez `py` à la place.

## Résultats

| Démonstration | Résultat observé |
|---|---|
| `depots.py` | Solde final = **10 000 DT** (10 clients × 100 dépôts × 10 DT) |
| `virements.py` | A = **950 DT**, B = **1 050 DT**, aucun blocage |
| `reseau_agences.py` | Les 3 agences s'ouvrent en même temps, total = **5 000 DT** |
| `visuel_agence.py` | **10 s** avec 1 guichet, **4 s** avec 3 guichets |
| `interets.py` | Le Pool est plus rapide que le calcul séquentiel (le gain dépend du nombre de cœurs) |

Le total de **5 000 DT** (5 comptes de 1 000 DT) ne change jamais, parce qu'un virement déplace l'argent sans en créer : c'est la preuve que les verrous protègent correctement les comptes.

**Auteure :** Islem Naski — Cycle ingénieur, ISAMM