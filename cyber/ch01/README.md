# BTS SIO 1 SISR, cybersécurité, chapitre 1

Sur Serveur-Cyber, dossier cyber/ch01 de la branche sio/1/2026-2028. Conserver les anciens dépôts. Ne jamais déposer les comptes rendus ou des secrets sur GitHub.

1. Lancer sans sudo le diagnostic du sujet en cours, `bash install.sh tp1`, `bash install.sh tp2`, `bash install.sh tp3` ou `bash install.sh renforcement`. Ce diagnostic ne modifie aucun paquet.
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

- TP1. Vérifie la présence de `tp1.py`. Lis séparément les paramètres enregistrés avec `bash lire.sh netplan`, les unités avec `bash lire.sh services`, les écoutes avec `bash lire.sh ports` et le stockage et les traces avec `bash lire.sh journal`. Vérifie les deux pages depuis le client.
- Dans `~/sio1-cyber-tp1/etat.txt`, complète les 18 lignes du modèle après les deux-points. `bash lire.sh reference` refuse les rubriques vides et vérifie la première référence sans la remplacer. `bash lire.sh copie` modifie puis retire une copie temporaire. Le contrôle automatique ne juge ni le sens des réponses ni les preuves du navigateur.
- Si la préparation signale « Ancien modèle ou dossier incomplet », examine le dossier. Pour reprendre sur un modèle vierge, `bash setup.sh tp1 --reprise` déplace l’ancien dossier entier dans une archive privée dont il affiche le chemin. Reporte les observations encore valides. Une référence non vérifiable bloque la reprise. Ne supprime aucune preuve.
- TP2. `bash lire.sh politique etudiant` lit les réglages effectifs. Adapte le nom du compte autorisé. `bash lire.sh avant` conserve le CSV initial.
- TP3. `bash lire.sh flux` et `bash lire.sh protection` affichent les éléments à analyser.

## Renforcement sur Serveur-Cyber

Utilise `bash setup.sh --fichiers` puis `bash lire.sh etat`. Les fichiers fictifs restent dans `~/sio1-cyber-ch01`. Lance `bash check.sh renforcement --details` avant et après ton travail. Sauvegarde avec `bash lire.sh sauvegarde` avant de modifier les fichiers de l’exercice. Utilise `bash lire.sh comparer` pour relever les différences. Aucune directive de l’exercice ne doit être appliquée à un service réel.
