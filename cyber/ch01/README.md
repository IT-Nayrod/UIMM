# BTS SIO 1 SISR, cybersécurité, chapitre 1

Depuis le serveur Ubuntu existant, dossier cyber/ch01 de la branche sio/1/2026-2028. Conserver les anciens dépôts. Ne jamais déposer les comptes rendus ou des secrets sur GitHub.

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

## Renforcement sur clone

Copier les scripts avant d'éteindre la VM source. Sur un clone distinct, toutes les cartes désactivées dans VirtualBox, lancer `bash setup.sh --lab` puis `bash check.sh renforcement --details`. Les fichiers sont dans ~/sio1-cyber-ch01. Aucune directive de cet exercice n’est appliquée à un service réel. Pour recommencer, renommer le dossier existant avant la préparation et conserver les preuves.

Pour actualiser une copie propre, vérifier le dépôt, la branche et `git status --short`, puis lancer `git pull --ff-only` à la racine du dépôt. Ne pas supprimer de modifications locales.
