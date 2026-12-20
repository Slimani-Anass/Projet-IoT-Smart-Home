# Reçoit les commandes MQTT du ventilateur et confirme son état.
import json
from datetime import datetime, timezone
import os

import paho.mqtt.client as mqtt

TOPIC_COMMANDE = "maison/chambre/ventilateur/commande"
TOPIC_ETAT = "maison/chambre/ventilateur/etat"
TOPIC_STATUT = "maison/chambre/ventilateur/statut"

# Le ventilateur démarre éteint.
ventilateur = {"etat": "OFF"}


# Publie l’état du ventilateur avec son identifiant et l’heure UTC.
def publier_etat(client):
    message = {
        "id": "ventilateur_chambre",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": ventilateur["etat"]
    }
    client.publish(TOPIC_ETAT, json.dumps(message), qos=1, retain=True)


# À la connexion, s’abonne aux commandes et envoie le statut et l’état du ventilateur.
def on_connect(client, userdata, flags, reason_code, properties):
    if reason_code == 0:
        client.subscribe(TOPIC_COMMANDE, qos=1)
        publier_etat(client)
        client.publish(TOPIC_STATUT, "online", qos=1, retain=True)
        print("Ventilateur connecté. État actuel :", ventilateur["etat"])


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
        or commande.get("id") != "ventilateur_chambre"
        or not isinstance(commande.get("horodatage"), str)
        or not commande["horodatage"].strip()
        or commande.get("valeur") not in ("ON", "OFF")
    ):
        print("Commande ignorée : id, horodatage et valeur ON/OFF attendus")
        return

    # Applique la commande et renvoie l’état au tableau de bord.
    ventilateur["etat"] = commande["valeur"]
    publier_etat(client)
    print(f"Commande JSON reçue : {json.dumps(commande)}. Ventilateur : {ventilateur['etat']}")


client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.on_connect = on_connect
client.on_message = on_message
# En cas de coupure, le broker publie le statut offline.
client.will_set(TOPIC_STATUT, "offline", qos=1, retain=True)
# Connexion au broker avec les identifiants du projet et le certificat TLS.
client.username_pw_set(os.environ["MQTT_USERNAME"], os.environ["MQTT_PASSWORD"])
client.tls_set(ca_certs="/app/ca.crt")
client.connect("broker", 8883, 60)
client.loop_forever()
