# Support SI, chapitre 1

GLPI 11, parc et centre de services. Conserver les VM et les données de la promotion. Les quatre VM communiquent sur LAN-DNS, réseau 192.168.50.0/24.

- Serveur-Cyber .10 héberge GLPI sur 8080 et MariaDB locale. Client-Cyber .50 porte le scanner GLPI. Le poste client2 .51 émet les incidents. L’équipement SNMP client3 .52 conserve son agent GLPI arrêté.
- Depuis ce dossier, utiliser `bash install.sh` pour contrôler les outils. L’option `--install` installe uniquement les outils de base manquants si nécessaire. Sur chaque VM utile, lancer `bash setup.sh serveur`, `bash setup.sh poste`, `bash setup.sh client2` ou `bash setup.sh client3`. Les preuves restent dans le dossier personnel.
- Sur client2, `python3 scenario.py` affiche le cas sans envoi. Seule l’option `--creer` crée un ticket fictif. Elle utilise le fichier historique ~/uimm-sio-1/supportsi/tp2-incidents/glpi.env sans le modifier ou le copier. Option --env pour un autre emplacement. L’API du laboratoire est limitée à son adresse interne. Ne jamais utiliser un secret réel. Relire le numéro dans ~/sio1-support-ch01/tp2/envoi.txt. Après un incident réseau, contrôler la référence dans GLPI avant une nouvelle tentative.
- Sur Serveur-Cyber, Mailpit doit être installé avant la recette. Lancer `bash mailpit.sh` sans sudo. Le SMTP de test écoute sur 127.0.0.1:1025, l’interface sur 127.0.0.1:8025. Éviter les destinataires réels. Ne pas traiter une file de production. Vérifier la notification avant arrêt par Ctrl+C. [Installation officielle](https://mailpit.axllent.org/docs/install/).
- Le contrôle se lance depuis Serveur-Cyber, avec les numéros réels des fiches et sans les symboles #. Il demande sudo pour des requêtes en lecture seule sur MariaDB locale. Option --base pour un nom de base différent de glpi.

Sur client2, lance `bash aide.sh agent` pour le relevé d’inventaire et `bash aide.sh config` pour vérifier la présence du fichier du scénario. Sur Client-Cyber, la commande `bash aide.sh boite etudiant` ouvre le tunnel local de test. Adapte le nom du compte SSH.

Sur Serveur-Cyber, dans `~/UIMM-SIO1/supportsi/ch01`, utilise la commande de ton TP. Saisis les numéros GLPI demandés un par un. Le script appelle le contrôle du chapitre.

| Exercice | Commande |
| --- | --- |
| Premier TP | `bash aide.sh tp1` |
| Deuxième TP | `bash aide.sh tp2` |
| Troisième TP | `bash aide.sh tp3` |
| Renforcement | `bash aide.sh renforcement` |

Ajoute `--details` pour obtenir les indices.

Le contrôle rapproche les informations d’un ticket par son numéro. Il ne mesure pas la qualité du raisonnement ni la pertinence de l’article. Un message capturé doit également être identifié visuellement. Les consignes Notion font foi pour les livrables. Aucun jeton ni preuve personnelle dans le dépôt.
