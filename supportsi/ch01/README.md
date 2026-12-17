# Support SI, chapitre 1

GLPI 11, parc et centre de services. Conserver les VM et les données de la promotion. Dans VirtualBox, NAT en DHCP et LAN-DNS sans passerelle en 192.168.50.0/24. Aucun pont. Les références saisies ci-dessous sont des exemples.

- Serveur-Cyber .10 héberge GLPI sur 8080 et MariaDB locale. Client-Cyber .50 porte le scanner GLPI. Le poste client2 .51 émet les incidents. L’équipement SNMP client3 .52 conserve son agent GLPI arrêté.
- Depuis ce dossier, utiliser `bash install.sh` pour contrôler les outils. L’option `--install` installe uniquement les outils de base manquants si nécessaire. Sur chaque VM utile, lancer `bash setup.sh serveur`, `bash setup.sh poste`, `bash setup.sh client2` ou `bash setup.sh client3`. Les preuves restent dans le dossier personnel.
- Sur client2, `python3 scenario.py` affiche le cas sans envoi. Seule l’option `--creer` crée un ticket fictif. Elle utilise le fichier historique ~/uimm-sio-1/supportsi/tp2-incidents/glpi.env sans le modifier ou le copier. Option --env pour un autre emplacement. L’API du laboratoire est limitée à son adresse interne. Ne jamais utiliser un secret réel. Relire le numéro dans ~/sio1-support-ch01/tp2/envoi.txt. Après un incident réseau, contrôler la référence dans GLPI avant une nouvelle tentative.
- Sur le serveur, Mailpit doit être installé avant la recette. Lancer `bash mailpit.sh` sans sudo. Le SMTP de test écoute sur 127.0.0.1:1025, l’interface sur 127.0.0.1:8025. Éviter les destinataires réels. Ne pas traiter une file de production. Vérifier la notification avant arrêt par Ctrl+C. [Installation officielle](https://mailpit.axllent.org/docs/install/).
- Le contrôle se lance depuis Serveur-Cyber, avec les numéros réels des fiches et sans les symboles #. Il demande sudo pour des requêtes en lecture seule sur MariaDB locale. Option --base pour un nom de base différent de glpi.

```bash
bash check.sh tp1 --poste 4 --equipement 2 --imprimante 1 --details
bash check.sh tp2 --incident 31 --article 6 --details
bash check.sh tp3 --demande 32 --details
bash check.sh renforcement --poste 4 --equipement 2 --demande 33 --details
```

Le contrôle rapproche les informations d’un ticket par son numéro. Il ne mesure pas la qualité du raisonnement ni la pertinence de l’article. Un message capturé doit également être identifié visuellement. Les consignes Notion font foi pour les livrables. Aucun jeton ni preuve personnelle dans le dépôt.
