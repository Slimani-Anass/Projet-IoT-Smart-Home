import json
import random
import time
from datetime import datetime, timezone

import paho.mqtt.client as mqtt

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2)
client.will_set("maison/salon/mouvement/statut", "offline", retain=True)
client.connect("broker", 1883)
client.loop_start()
client.publish("maison/salon/mouvement/statut", "online", retain=True)

while True:
    # Simule la détection d'un mouvement.
    mouvement = random.choice(["ON", "OFF"])

    # Crée un message avec l'heure de cette mesure.
    message = {
        "id": "mouvement_salon",
        "horodatage": datetime.now(timezone.utc).isoformat(),
        "valeur": mouvement,
    }

    # Convertit le dictionnaire en JSON et le publie sur Mosquitto.
    client.publish("maison/salon/mouvement/etat", json.dumps(message))
    time.sleep(random.choice([30, 60]))