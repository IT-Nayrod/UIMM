#!/usr/bin/env python3
"""Vérification en lecture seule. Exécution sur le serveur GLPI 11 du laboratoire."""
import argparse, re, shutil, subprocess, sys
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler
import json

class Local(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs): return None

def positive(s):
    if not re.fullmatch(r"[1-9][0-9]{0,8}",s): raise argparse.ArgumentTypeError("Numéro GLPI entier positif attendu.")
    return int(s)

def controls(a):
    rows=[]
    def test(name,query,tip): rows.append((name,"SELECT EXISTS(SELECT 1 FROM "+query+")",tip))
    t=a.tp
    if t in ("tp1","renforcement"):
        test("Poste avec inventaire",f"glpi_computers WHERE id={a.poste} AND is_deleted=0 AND is_template=0 AND last_inventory_update IS NOT NULL","Contrôler la fiche du poste et l’envoi de son agent.")
        test("Équipement SNMP avec localisation et interfaces",f"""glpi_networkequipments n
        JOIN glpi_networkports p ON p.itemtype='NetworkEquipment' AND p.items_id=n.id
        WHERE n.id={a.equipement} AND n.is_deleted=0 AND n.is_template=0 AND n.snmpcredentials_id>0
        AND n.locations_id>0 AND p.is_deleted=0""","Vérifier l’ID matériel réseau, l’identifiant SNMP, l’emplacement et le résultat de la tâche d’inventaire.")
    if t=="tp1":
        test("Suivi de l’imprimante",f"""glpi_printers p JOIN glpi_infocoms f ON f.itemtype='Printer' AND f.items_id=p.id
        WHERE p.id={a.imprimante} AND p.is_deleted=0 AND p.states_id>0 AND f.buy_date IS NOT NULL
        AND f.warranty_duration>0 AND f.value>0""","Vérifier le statut, la date d’achat, la valeur et la durée de garantie de la bonne fiche.")
    if t=="tp2":
        base=f"glpi_tickets t WHERE t.id={a.incident} AND t.is_deleted=0 AND t.type=1"
        test("Incident du scénario",base+" AND t.name LIKE 'SIO1-INC-%'","Garder la référence du ticket généré, contrôler son type et son numéro.")
        test("Catégorie, impact, urgence et priorité",base+" AND t.itilcategories_id>0 AND t.impact>0 AND t.urgency>0 AND t.priority>0","Rouvrir le ticket et vérifier sa qualification.")
        test("Lien vers un poste",f"glpi_items_tickets WHERE tickets_id={a.incident} AND itemtype='Computer'","Associer la fiche du poste concerné dans les éléments du ticket.")
        test("Article de connaissances",f"glpi_knowbaseitems WHERE id={a.article} AND COALESCE(name,'')<>'' AND COALESCE(answer,'')<>''","Fournir le numéro de l’article enregistré et vérifier son contenu.")
    if t in ("tp3","renforcement"):
        base=f"glpi_tickets t WHERE t.id={a.demande} AND t.is_deleted=0 AND t.type=2"
        test("Demande issue du formulaire",base+""" AND EXISTS (SELECT 1 FROM glpi_forms_destinations_answerssets_formdestinationitems d
        JOIN glpi_forms_answerssets f ON f.id=d.forms_answerssets_id
        WHERE d.items_id=t.id AND d.itemtype='Ticket')""","Vérifier la destination du formulaire et le numéro du ticket généré.")
        test("Approbation sur cette demande",f"glpi_ticketvalidations WHERE tickets_id={a.demande} AND status=3","Le valideur doit statuer sur cette demande précise.")
        for typ,h in (("sla",8),("ola",2)):
            test(typ.upper()+" de résolution, "+str(h)+" h",base+f""" AND EXISTS (
            SELECT 1 FROM glpi_{typ}s x WHERE x.id=t.{typ}s_id_ttr AND x.type=0 AND
            ((x.definition_time='hour' AND x.number_time={h}) OR (x.definition_time='minute' AND x.number_time={h*60})))""","Vérifier la nature du délai (résolution), la durée et son rattachement au ticket.")
        test("Échéances interne et externe",base+" AND time_to_resolve IS NOT NULL AND internal_time_to_resolve IS NOT NULL","Relever les deux échéances en vérifiant le calendrier.")
    if t!="tp1":
        tid=a.incident if t=="tp2" else a.demande
        test("Affectation à un groupe",f"glpi_groups_tickets WHERE tickets_id={tid} AND type=2 AND groups_id>0","Vérifier le groupe attribué, et non le groupe observateur.")
        test("Suivi documenté",f"glpi_itilfollowups WHERE itemtype='Ticket' AND items_id={tid} AND COALESCE(content,'')<>''","Ajouter une trace utile des observations sur ce ticket.")
        test("Solution enregistrée et ticket résolu",base+""" AND t.status IN (5,6) AND EXISTS (
        SELECT 1 FROM glpi_itilsolutions s WHERE s.itemtype='Ticket' AND s.items_id=t.id AND COALESCE(s.content,'')<>'')""","Vérifier le texte de la solution et le statut du dossier.")
    return rows

def check(a,query,mail):
    errors=0
    for label,q,hint in controls(a):
        try: ok=query(q)
        except (OSError,ValueError,subprocess.SubprocessError):
            print("[NON TESTÉ]",label,"Vérifier l’accès SQL, la base et la version de GLPI.")
            errors+=1
            continue
        print("[OK]" if ok else "[À REVOIR]",label)
        if not ok:
            errors+=1
            if a.details: print("  Indice :",hint)
    if a.tp in ("tp3","renforcement"):
        try: ok=mail()
        except (ValueError,AttributeError,OSError): ok=None
        if ok is None:
            errors+=1
            print("[NON TESTÉ] Mailpit local inaccessible ou réponse illisible.")
            if a.details:
                print("  Sur Serveur-Cyber, dans le dossier du chapitre, vérifier le terminal de bash mailpit.sh et le port 8025. Conserver les preuves du ticket.")
        elif not ok:
            errors+=1
            print("[À REVOIR] Mailpit répond mais sa boîte est vide.")
            if a.details:
                print("  Depuis Client-Cyber, vérifier le destinataire fictif et les paramètres SMTP locaux du labo avant tout test.")
        else:
            print("[OK] Message dans la session Mailpit locale")
            print("Comparer manuellement l’heure et le sujet du message avec le test. Le compteur seul ne suffit pas.")
    print("Contrôles techniques à reprendre : "+str(errors) if errors else "Contrôles techniques réussis. Présenter les preuves et justifier le diagnostic.")
    return int(errors>0)

def main():
    p=argparse.ArgumentParser()
    p.add_argument("tp",choices=("tp1","tp2","tp3","renforcement"))
    p.add_argument("--details",action="store_true")
    for x in ("poste","equipement","imprimante","incident","article","demande"): p.add_argument("--"+x,type=positive)
    p.add_argument("--base",default="glpi")
    a=p.parse_args()
    for x in {"tp1":["poste","equipement","imprimante"],"tp2":["incident","article"],"tp3":["demande"],"renforcement":["poste","equipement","demande"]}[a.tp]:
        if not getattr(a,x):p.error("Préciser --"+x+" avec le numéro de la fiche GLPI.")
    if not re.fullmatch("[a-zA-Z0-9_]{1,64}",a.base):p.error("Nom de base invalide.")
    cli=shutil.which("mariadb",path="/usr/bin:/bin") or shutil.which("mysql",path="/usr/bin:/bin")
    if not cli: sys.exit("Client MariaDB absent. Lancer le contrôle sur Serveur-Cyber.")
    def query(q):
        r=subprocess.run(["sudo",cli,"--protocol=socket","--batch","--skip-column-names","--database="+a.base,"-e","START TRANSACTION READ ONLY; "+q+"; ROLLBACK;"],capture_output=True,check=True,text=True,timeout=12)
        if r.stdout.strip() not in ("0","1"):raise ValueError()
        return r.stdout.strip()=="1"
    def mail():
        op=build_opener(ProxyHandler({}),Local())
        with op.open("http://127.0.0.1:8025/api/v1/messages?limit=1",timeout=3) as r:
            messages=json.load(r).get("messages")
            if not isinstance(messages,list): raise ValueError("Format des messages inattendu.")
            return bool(messages)
    subprocess.run(["sudo","-v"],check=True)
    return check(a,query,mail)
if __name__=="__main__":
    try: sys.exit(main())
    except (OSError,subprocess.SubprocessError):sys.exit("Accès local indisponible. Vérifier la console et les droits sur la VM.")
