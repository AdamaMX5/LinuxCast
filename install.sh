#!/bin/bash
# Installationsskript für Chromecast Simulator

set -e

echo "Installiere Chromecast Simulator..."

# Abhängigkeiten installieren
sudo apt-get update
sudo apt-get install -y python3-pip python3-netifaces firefox xdotool cec-utils

# Python Pakete installieren
pip3 install netifaces

# Verzeichnisse erstellen
sudo mkdir -p /etc/chromecast-simulator
sudo mkdir -p /usr/local/bin

# Dateien kopieren
sudo cp chromecast_simulator.py /usr/local/bin/
sudo chmod +x /usr/local/bin/chromecast_simulator.py

sudo cp config.ini /etc/chromecast-simulator/

# Log-Datei erstellen
sudo touch /var/log/chromecast-simulator.log
sudo chown $USER:$USER /var/log/chromecast-simulator.log

# Service installieren
sudo cp chromecast-simulator.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable chromecast-simulator.service

echo "Installation abgeschlossen."
echo "Starte Service mit: sudo systemctl start chromecast-simulator"
echo "Status prüfen mit: sudo systemctl status chromecast-simulator"