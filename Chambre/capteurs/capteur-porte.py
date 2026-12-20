# Simule les ouvertures et fermetures d’une porte.
import json
import os
import random
import time
from datetime import datetime, timezone
from threading import Event

import paho.mqtt.client as mqtt


PIECE = "chambre"
BASE = f"maison/{PIECE}/porte"


def publier_etat(client, etat):
    message = {
        "id": f"porte_{PIECE}",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": etat,
    }
    # Le broker conserve le dernier état publié.
    client.publish(f"{BASE}/etat", json.dumps(message), qos=1, retain=True)


def on_connect(client, connexion, flags, reason_code, properties):
    if reason_code == 0:
        client.publish(f"{BASE}/statut", "online", qos=1, retain=True)
        # La simulation attend que le broker accepte la connexion.
        connexion.set()


def simuler_porte(client):
    # La porte démarre fermée.
    publier_etat(client, "OFF")
    # La porte reste fermée de 30 à 60 secondes, puis s’ouvre pendant 5 secondes.
    while True:
        time.sleep(random.randint(30, 60))
        publier_etat(client, "ON")
        time.sleep(5)
        publier_etat(client, "OFF")


def main():
    connexion = Event()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, userdata=connexion)
    client.on_connect = on_connect
    # En cas de coupure, le broker publie le statut offline.
    client.will_set(f"{BASE}/statut", "offline", qos=1, retain=True)
    # Connexion au broker avec les identifiants du projet et le certificat TLS.
    client.username_pw_set(os.environ["MQTT_USERNAME"], os.environ["MQTT_PASSWORD"])
    client.tls_set(ca_certs="/app/ca.crt")
    client.connect_async("broker", 8883, 60)
    client.loop_start()

    try:
        connexion.wait()
        simuler_porte(client)
    finally:
        # Ferme la connexion à la fin de la simulation.
        client.disconnect()
        client.loop_stop()


if __name__ == "__main__":
    main()
