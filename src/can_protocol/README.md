# Communication CAN

## Sommaire

1. [Configuration du bus CAN](#configuration-du-bus-can)
2. [Architecture CAN](#Architecture-CAN)
3. [Fonctionnement](#fonctionnement)
4. [Exemple](#exemple)


## Configuration du bus CAN

### 1. Activer le contrôleur (device tree)

Dans `/boot/firmware/config.txt` :

```ini
dtparam=spi=on
dtoverlay=mcp251xfd,spi0-0,oscillator=40000000,interrupt=25
```
- spi0-0 : SPI0, chip select CE0
- oscillator=40000000 : quartz de 40 MHz.
- interrupt=25 : numéro du GPIO relié à la broche INT du MCP2518FD.

Puis il faut redemarer la raspi :

```bash
sudo reboot
```

### 2. Installer les outils

```bash
sudo apt update
sudo apt install can-utils python3-can
```
### 3. Monter l'interface

- CAN classique à 1 Mbit/s :

```bash
sudo ip link set can0 up type can bitrate 1000000
```

- CAN-FD (1 Mbit/s en arbitrage, 5 Mbit/s en données) :

```bash
sudo ip link set can0 down
sudo ip link set can0 up type can bitrate 1000000 dbitrate 5000000 fd on
sudo ip link set can0 up
```
### 4. Test rapide sans Python :

```bash
cansend can0 123#DEADBEEF
candump can0
```

## Architecture CAN

Bibliothèque de communication CAN-FD entre la Raspberry Pi et les 6 drivers moteurs du bras EduArm.


```mermaid
flowchart TD
    P["<b>protocol.py</b><br/>IDs, constantes, format des payloads"]
    E["<b>encode.py</b><br/>Commande → trame CAN"]
    D["<b>decode.py</b><br/>Trame CAN → dictionnaire"]
    C["<b>canbus.py</b><br/>Envoi et réception"]
    H["<b>Drivers STM32</b><br/>Moteurs 1 à 6"]

    P --> E
    P --> D
    E -- "trame à envoyer" --> C
    C -- "trame reçue" --> D
    C <-- "bus CAN-FD" --> H
```

## Fonctionnement

| Fichier | Rôle |
|---|---|
| `protocol.py` | Définit le protocole : identifiants, dictionnaires de valeurs et format binaire des payloads. C'est la référence commune à l'encodage et au décodage. |
| `encode.py` | Construit les trames envoyées aux moteurs (`stop`, `move`, `move_all`, `homing`, `config`, `led`...). |
| `decode.py` | Identifie les trames reçues (`alert`, `ack`, `driver_state`, `heartbeat`) et le moteur émetteur. |
| `canbus.py` | Ouvre l'interface `can0`, envoie les trames et reçoit les réponses, qu'il fait passer par `decode.py`. |

**À l'émission**, `encode.py` construit une trame et `CanBus.send()` l'envoie sur le bus.

**À la réception**, `CanBus.receive()` lit une trame et la transmet à `decode()`, qui renvoie un dictionnaire, ou `None` si rien n'est reçu ou si la trame est inconnue.

L'identifiant CAN (11 bits) contient la fonction et l'adresse : `ID = (fonction << 4) | adresse`. L'adresse vaut 1 à 6 pour un moteur et `0xF` pour le broadcast.

## Exemple

```python
from can_protocol import encode
from can_protocol.canbus import CanBus

bus = CanBus()

# Moteur 1 : 20°, 10 °/s, 800 mA
bus.send(encode.move(1, 20, 10, 800))

response = bus.receive()
print(response)

bus.close()
```