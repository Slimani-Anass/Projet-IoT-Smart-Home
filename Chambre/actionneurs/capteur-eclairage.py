# Reçoit les commandes MQTT de la lampe et confirme son état.
import json
from datetime import datetime, timezone
import os

import paho.mqtt.client as mqtt

BASE = "maison/chambre/eclairage"

# La lampe démarre éteinte.
lampe = {"etat": "OFF"}


# Publie l’état de la lampe avec son identifiant et l’heure UTC.
def publier_etat(client):
    message = {
        "id": "lampe_chambre",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": lampe["etat"],
    }
    client.publish(f"{BASE}/etat", json.dumps(message), qos=1, retain=True)


# À la connexion, s’abonne aux commandes et envoie le statut et l’état de la lampe.
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe(f"{BASE}/commande", qos=1)

        client.publish(f"{BASE}/statut", "online", retain=True)
        publier_etat(client)


def on_message(client, userdata, message):
    # Lit la commande au format JSON.
    try:
        commande = json.loads(message.payload)
    except (ValueError, UnicodeDecodeError):
        print("Commande ignorée : JSON invalide")
        return

    # Vérifie l’identifiant, l’horodatage et la valeur ON ou OFF.
    if (
        not isinstance(commande, dict)
        or commande.get("id") != "lampe_chambre"
        or not isinstance(commande.get("horodatage"), str)
        or not commande["horodatage"].strip()
        or commande.get("valeur") not in ("ON", "OFF")
    ):
        print("Commande ignorée : id, horodatage et valeur ON/OFF attendus")
        return

    # Applique la commande et renvoie l’état au tableau de bord.
    lampe["etat"] = commande["valeur"]
    publier_etat(client)
    print(f"Commande JSON reçue : {json.dumps(commande)}. Lampe : {lampe['etat']}")


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message

# En cas de coupure, le broker publie le statut offline.
client.will_set(f"{BASE}/statut", "offline", retain=True)

# Connexion au broker avec les identifiants du projet et le certificat TLS.
client.username_pw_set(os.environ["MQTT_USERNAME"], os.environ["MQTT_PASSWORD"])
client.tls_set(ca_certs="/app/ca.crt")
client.connect("broker", 8883, 60)
client.loop_forever()
