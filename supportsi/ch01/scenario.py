#!/usr/bin/env python3
"""Atelier fictif. L'envoi explicite crée un seul ticket dans le GLPI du labo."""
import argparse, json, os, re, secrets, shlex, sys
from pathlib import Path
from urllib.request import build_opener, ProxyHandler, HTTPRedirectHandler, Request
from urllib.error import HTTPError

URL="http://192.168.50.10:8080/apirest.php"
class Direct(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def config(path):
    data={}
    for line in path.read_text().splitlines():
        bits=shlex.split(line, comments=True)
        if bits[:1]==["export"]: bits=bits[1:]
        if len(bits)==1 and "=" in bits[0]:
            k,v=bits[0].split("=",1)
            data[k]=v
    if data.get("GLPI_URL","").rstrip("/")!=URL:
        raise ValueError("Vérifier l’URL interne de GLPI dans le fichier existant.")
    for key in ["APP_TOKEN","USER_TOKEN"]:
        if not re.fullmatch(r"[a-zA-Z0-9._~+/=-]{8,256}",data.get(key,"")) or data[key].startswith("colle_"):
            raise ValueError("Vérifier les deux jetons de laboratoire sans les afficher.")
    return data

def run(tag, cfg, op):
    def send(route,headers,payload=None):
        data=None if payload is None else json.dumps(payload).encode()
        h={"App-Token":cfg["APP_TOKEN"],"Content-Type":"application/json",**headers}
        with op.open(Request(URL+route,data=data,headers=h),timeout=7) as res:
            return json.loads(res.read() or b"{}")
    session=send("/initSession",{"Authorization":"user_token "+cfg["USER_TOKEN"]})
    h={"Session-Token":session["session_token"]}
    try:
        posted=send("/Ticket",h,{"input":{"type":1,"name":tag+" Impression de l’atelier interrompue sur client2",
        "content":"Exercice fictif. Client2 ne sort plus les bons de préparation. Une livraison part dans une heure. Avant toute intervention, vérifier si le défaut concerne un poste ou tout l’atelier."}})
        return int(posted["id"])
    finally:
        try: send("/killSession",h)
        except Exception: print("Fermeture de session à confirmer. Vérifier le ticket avant tout nouvel envoi.")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--env",type=Path,default=Path.home()/"uimm-sio-1/supportsi/tp2-incidents/glpi.env")
    parser.add_argument("--creer",action="store_true")
    args=parser.parse_args()
    if not args.creer:
        print("Simulation locale, aucun envoi. Incident : client2 ne peut plus imprimer. Départ dans une heure.")
        return
    if os.geteuid()==0: sys.exit("Lancer sans sudo sur client2.")
    folder=Path.home()/"sio1-support-ch01/tp2"
    folder.mkdir(parents=True,exist_ok=True,mode=0o700)
    lock=folder/"envoi.txt"
    if lock.exists(): sys.exit("Envoi déjà tenté. Vérifier le numéro ou la référence dans "+str(lock))
    cfg=config(args.env)
    tag="SIO1-INC-"+secrets.token_hex(4).upper()
    with lock.open("x") as f: f.write(tag+"\n")
    print("Référence :",tag,flush=True)
    number=run(tag,cfg,build_opener(ProxyHandler({}),Direct()))
    with lock.open("a") as f: f.write(str(number)+"\n")
    print("Ticket créé, numéro",number)
if __name__=="__main__":
    try: main()
    except HTTPError as err: sys.exit(f"HTTP {err.code}. Contrôler les droits de l’API et rechercher la référence dans GLPI avant tout nouvel essai.")
    except (ValueError,TypeError,KeyError,OSError) as err: sys.exit("Envoi interrompu ("+type(err).__name__+"). Vérifier le fichier local, le serveur et la présence du ticket. Aucun nouvel essai automatique.")
