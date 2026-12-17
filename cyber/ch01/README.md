# Cybersécurité, chapitre 1

Renforcement sur un clone Ubuntu sans aucune carte connectée. Utiliser le compte ordinaire après avoir téléchargé les fichiers. Le scénario crée des exemples dans un dossier privé. Il ne touche jamais aux configurations de SSH, UFW, Fail2ban, du noyau ou de GLPI.

1. Vérifier dans VirtualBox que les cartes du clone sont déconnectées.
2. Depuis le répertoire cyber/ch01, lancer `bash setup.sh --lab`.
3. Lire `~/sio1-cyber-ch01/exigences.txt`, relever les écarts et conserver une preuve avant intervention.
4. Exécuter `bash check.sh renforcement --details`, puis vérifier à nouveau après vos changements.

Pour recommencer, renommer le répertoire d’exercice depuis le compte étudiant. Les contrôles portent sur les fichiers fictifs. Ils ne certifient pas le durcissement du système réel.
