# BTS SIO 1 SISR, cybersécurité, chapitre 1

Sur Serveur-Cyber, dossier cyber/ch01 de la branche sio/1/2026-2028. Conserver les anciens dépôts. Ne jamais déposer les comptes rendus ou des secrets sur GitHub.

1. Lancer `bash install.sh serveur` sans sudo. Ce diagnostic ne modifie aucun paquet.
2. Préparer le dossier de la séance avec `bash setup.sh tp1`, `bash setup.sh tp2` ou `bash setup.sh tp3`. Un dossier existant est conservé. Les fichiers d’exercice sont sous ~/sio1-cyber-tp1, ~/sio1-cyber-tp2 ou ~/sio1-cyber-tp3.
3. Suivre le sujet de la classe. Les comptes du CSV et les journaux fournis sont fictifs. Ne modifier aucun accès réel.
4. Lancer le contrôle correspondant depuis ce dossier. Le mot de passe sudo local peut être demandé pour lire les réglages. La validation SSH considère la source .50 et le port 22 du laboratoire.

```bash
bash check.sh tp1 --details
bash check.sh tp2 --compte etudiant --details
bash check.sh tp3 --details
```

Le contrôle couvre des points observables. Les variantes comme un socket Unix, des règles UFW par profil ou des restrictions conditionnelles demandent une vérification complémentaire. Les tests de continuité et la justification des choix restent manuels. Les contrôles sont relançables. Une valeur de sortie non nulle signale des points à vérifier.

## Relevés sur Serveur-Cyber

Dans `~/UIMM-SIO1/cyber/ch01`, lance uniquement la commande de l’étape en cours avec ton compte habituel.

- TP1. `bash lire.sh netplan` et `bash lire.sh services` regroupent les relevés. Après rédaction du rapport, `bash lire.sh reference` conserve sa première empreinte et `bash lire.sh copie` travaille sur une copie.
- TP2. `bash lire.sh politique etudiant` lit les réglages effectifs. Adapte le nom du compte autorisé. `bash lire.sh avant` conserve le CSV initial.
- TP3. `bash lire.sh flux` et `bash lire.sh protection` affichent les éléments à analyser.

## Renforcement sur Serveur-Cyber

Utilise `bash setup.sh --fichiers` puis `bash lire.sh etat`. Les fichiers fictifs restent dans `~/sio1-cyber-ch01`. Lance `bash check.sh renforcement --details` avant et après ton travail. Sauvegarde avec `bash lire.sh sauvegarde` avant de modifier les fichiers de l’exercice. Utilise `bash lire.sh comparer` pour relever les différences. Aucune directive de l’exercice ne doit être appliquée à un service réel.
