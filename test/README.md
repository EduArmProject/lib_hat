# Tests EduArm

Outils pour tester les differentes fonctions de Eduarm

## Test CAN protocol

### Mode virtuel (PC, sans matériel)

Le bus `vcan0` simule le CAN. Aucun moteur n'est nécessaire.

```bash
sudo modprobe vcan
sudo ip link add dev vcan0 type vcan
sudo ip link set vcan0 mtu 72
sudo ip link set vcan0 up
```

Le message `RTNETLINK answers: File exists` signifie que `vcan0` existe déjà. Changer la valeur `CHANNEL = vcan0` dans `src/can_protocol/canbus.py` puis : 

```bash
python3 test/can_protocol/server.py 
```

Dans un second terminal, affiche les trames envoyées :

```bash
candump vcan0
```

Dans un troisième, simule les réponses des moteurs :

```bash
cansend vcan0 031##04100
cansend vcan0 043##00B
cansend vcan0 022##0
cansend vcan0 7F1##0
```

| Trame | Signification |
|---|---|
| `031##04100` | ACK du moteur 1 : homing OK |
| `043##00B` | État du moteur 3 : défaut DIP |
| `022##0` | Alerte du moteur 2 |
| `7F1##0` | Heartbeat du moteur 1 |

### Mode Raspberry Pi (matériel réel)

- Suivre la configuration [CAN](../src/can_protocol/README.md) pour passer à la suite : 

```bash
python3 test/can_protocol/server.py
```

Ouvre `http://<IP_de_la_Pi>:8000`.

Vérification de l'état du bus :

```bash
ip -details -statistics link show can0
```