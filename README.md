# UIMM, BTS SIO SISR, première année

Promotion 2026-2028. Ressources de laboratoire pour les étudiants uniquement.

- [Support SI, chapitre 1](supportsi/ch01/README.md)
- [Cybersécurité, chapitre 1](cyber/ch01/README.md)

Sur chaque VM qui utilise les scripts, dans le terminal du compte de TP, télécharge une seule fois la branche au premier TP du chapitre 1. Si le dossier existe, vérifie la branche sans le recréer.

```bash
git clone -b sio/1/2026-2028 --depth 1 https://github.com/IT-Nayrod/UIMM.git ~/UIMM-SIO1
```

Au début de chaque TP suivant, dans le terminal de chaque VM concernée, vérifie la branche et l’absence de modifications locales avec `git -C ~/UIMM-SIO1 status -sb`. Sur la branche `sio/1/2026-2028` qui suit la même branche distante, lance `git -C ~/UIMM-SIO1 pull --ff-only`. En cas de doute ou d’erreur, arrête-toi. Conserver les anciens dossiers, en particulier uimm-sio-1. Les scripts ne transportent ni les VM ni leurs données. Les supports de cours et les consignes restent dans Notion.
