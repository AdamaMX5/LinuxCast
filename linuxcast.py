#pccast.py
"""
LinuxCast
Recives Streaming-Commands and open in Firefox at secound screen in fullscreen
"""

import socket
import json
import subprocess
import re
import logging
import configparser
from typing import Optional, Tuple
import netifaces
import time
import os
import sys

# Logging konfigurieren
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('/var/log/linuxcast.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger('LinuxCast')


class LinuxCast:
    def __init__(self, config_file='/etc/linuxcast/config.ini'):
        self.config = self.load_config(config_file)
        self.running = True
        self.server_socket = None
        self.display = self.config.get('DISPLAY', 'main', fallback=':0')
        
    def load_config(self, config_file):
        """Loads the Config"""
        config = configparser.ConfigParser()
        
        # Standard-Konfiguration
        config['NETWORK'] = {
            'port': '8080',
            'multicast_group': '239.255.255.250',
            'multicast_port': '1900'
        }
        
        config['DISPLAY'] = {
            'main': ':0',
            'secondary': 'HDMI-1',
            'use_xrandr': 'true'
        }
        
        config['BROWSER'] = {
            'command': 'firefox',
            'fullscreen': 'true',
            'adblock_enabled': 'true'
        }
        
        config['DEVICE'] = {
            'name': 'Linux Chromecast',
            'model': 'Custom Streaming Device',
            'manufacturer': 'Python App'
        }
        
        # Konfiguration laden, falls vorhanden
        if os.path.exists(config_file):
            config.read(config_file)
            logger.info(f"Konfiguration geladen von {config_file}")
        else:
            logger.warning(f"Keine Konfiguration gefunden unter {config_file}, verwende Standardwerte")
            
        return config
    
    def start(self):
        """Startet den LinuxCast"""
        logger.info("Starte LinuxCast...")
        
        # Prüfe ob Firefox installiert ist
        if not self.check_firefox():
            logger.error("Firefox ist nicht installiert. Bitte installieren Sie Firefox.")
            sys.exit(1)
        
        # Setze Display-Umgebung
        os.environ['DISPLAY'] = self.display
        
        # Starte UPnP Discovery Service
        self.start_discovery_service()
        
        # Starte HTTP Server für Befehle
        self.start_command_server()
    
    def check_firefox(self):
        """Prüft ob Firefox installiert ist"""
        try:
            subprocess.run(['which', 'firefox'], check=True, capture_output=True)
            return True
        except subprocess.CalledProcessError:
            return False
    
    def start_discovery_service(self):
        """Startet UPnP Discovery für Chromecast-Erkennung"""
        try:
            # Multicast Socket für UPnP Discovery
            self.discovery_socket = socket.socket(socket.AF_INET, socket.SOCK_DGRAM, socket.IPPROTO_UDP)
            self.discovery_socket.setsockopt(socket.IPPROTO_IP, socket.IP_MULTICAST_TTL, 2)
            
            # Netzwerk-Interface ermitteln
            gateways = netifaces.gateways()
            default_interface = gateways['default'][netifaces.AF_INET][1]
            
            # Lokale IP ermitteln
            self.local_ip = netifaces.ifaddresses(default_interface)[netifaces.AF_INET][0]['addr']
            
            logger.info(f"Discovery Service gestartet auf IP {self.local_ip}")
            
        except Exception as e:
            logger.error(f"Fehler beim Starten des Discovery Service: {e}")
    
    def start_command_server(self):
        """Startet HTTP Server für eingehende Befehle"""
        port = int(self.config.get('NETWORK', 'port'))
        
        self.server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        self.server_socket.bind(('0.0.0.0', port))
        self.server_socket.listen(5)
        
        logger.info(f"Command Server gestartet auf Port {port}")
        
        while self.running:
            try:
                client_socket, address = self.server_socket.accept()
                logger.info(f"Verbindung von {address}")
                
                request = client_socket.recv(1024).decode('utf-8')
                
                # Parse HTTP Request
                if request.startswith('POST'):
                    self.handle_command(request, client_socket)
                else:
                    self.send_response(client_socket, 404, "Nicht gefunden")
                    
                client_socket.close()
                
            except Exception as e:
                logger.error(f"Fehler im Command Server: {e}")
    
    def handle_command(self, request, client_socket):
        """Verarbeitet eingehende Befehle"""
        try:
            # Extrahiere den Body aus dem HTTP Request
            parts = request.split('\r\n\r\n')
            if len(parts) < 2:
                self.send_response(client_socket, 400, "Ungültige Anfrage")
                return
            
            body = parts[1]
            data = json.loads(body)
            
            command = data.get('command', '')
            url = data.get('url', '')
            
            logger.info(f"Befehl empfangen: {command}, URL: {url}")
            
            if command.startswith('youtube'):
                # Extrahiere YouTube Video ID
                video_id = command.split('/v=')[-1] if '/v=' in command else url
                self.play_youtube(video_id)
                self.send_response(client_socket, 200, "YouTube wird gestartet")
                
            elif command.startswith('ard'):
                # Extrahiere ARD Mediathek Video ID
                video_id = command.split('/v=')[-1] if '/v=' in command else url
                self.play_ard(video_id)
                self.send_response(client_socket, 200, "ARD Mediathek wird gestartet")
                
            elif command.startswith('zdf'):
                # Extrahiere ZDF Mediathek Video ID
                video_id = command.split('/v=')[-1] if '/v=' in command else url
                self.play_zdf(video_id)
                self.send_response(client_socket, 200, "ZDF Mediathek wird gestartet")
                
            elif url:
                # Allgemeine URL
                self.play_url(url)
                self.send_response(client_socket, 200, "URL wird geöffnet")
                
            else:
                self.send_response(client_socket, 400, "Unbekannter Befehl")
                
        except Exception as e:
            logger.error(f"Fehler beim Verarbeiten des Befehls: {e}")
            self.send_response(client_socket, 500, f"Interner Fehler: {e}")
    
    def send_response(self, client_socket, code, message):
        """Sendet HTTP Response"""
        response = f"HTTP/1.1 {code} {message}\r\n"
        response += "Content-Type: text/plain\r\n"
        response += f"Content-Length: {len(message)}\r\n"
        response += "\r\n"
        response += message
        client_socket.send(response.encode('utf-8'))
    
    def move_to_secondary_display(self):
        """Bewegt Firefox zum zweiten Bildschirm"""
        try:
            if self.config.getboolean('DISPLAY', 'use_xrandr'):
                # Liste aller Fenster
                windows = subprocess.check_output(['xdotool', 'search', '--onlyvisible', '--name', 'Firefox']).decode().split()
                
                for window_id in windows:
                    window_id = window_id.strip()
                    if window_id:
                        # Fenster auf zweiten Bildschirm verschieben
                        secondary = self.config.get('DISPLAY', 'secondary')
                        subprocess.run(['xdotool', 'windowmove', window_id, '1920', '0'])  # Annahme: 1920px Breite für ersten Monitor
                        
                        if self.config.getboolean('BROWSER', 'fullscreen'):
                            # Vollbildmodus (F11)
                            subprocess.run(['xdotool', 'windowactivate', window_id])
                            subprocess.run(['xdotool', 'key', 'F11'])
                            
                        logger.info(f"Fenster {window_id} auf zweiten Bildschirm verschoben")
                        
        except Exception as e:
            logger.error(f"Fehler beim Verschieben zum zweiten Bildschirm: {e}")
    
    def send_hdmi_cec_signal(self, power_on=True):
        """Sendet HDMI-CEC Signal zum Einschalten des Fernsehers"""
        try:
            if power_on:
                # HDMI-CEC Befehl zum Einschalten
                subprocess.run(['cec-client', '-s', 'on 0'], timeout=5, capture_output=True)
                logger.info("HDMI-CEC Einschaltsignal gesendet")
            else:
                subprocess.run(['cec-client', '-s', 'standby 0'], timeout=5, capture_output=True)
                
        except FileNotFoundError:
            logger.warning("cec-client nicht installiert. HDMI-CEC Signale nicht verfügbar.")
        except Exception as e:
            logger.error(f"Fehler beim Senden des HDMI-CEC Signals: {e}")
    
    def play_youtube(self, video_id):
        """Spielt YouTube Video ab"""
        url = f"https://www.youtube.com/watch?v={video_id}"
        
        # HDMI-CEC Signal zum Einschalten
        self.send_hdmi_cec_signal(True)
        
        # Firefox mit URL starten
        try:
            subprocess.Popen(['firefox', '--new-window', url])
            
            # Kurz warten bis Firefox geladen ist
            time.sleep(2)
            
            # Zum zweiten Bildschirm verschieben
            self.move_to_secondary_display()
            
            logger.info(f"YouTube Video gestartet: {video_id}")
            
        except Exception as e:
            logger.error(f"Fehler beim Starten von YouTube: {e}")
    
    def play_ard(self, video_id):
        """Spielt ARD Mediathek Video ab"""
        url = f"https://www.ardmediathek.de/video/{video_id}"
        self.play_url(url)
    
    def play_zdf(self, video_id):
        """Spielt ZDF Mediathek Video ab"""
        url = f"https://www.zdf.de/video/{video_id}"
        self.play_url(url)
    
    def play_url(self, url):
        """Öffnet eine beliebige URL"""
        # HDMI-CEC Signal zum Einschalten
        self.send_hdmi_cec_signal(True)
        
        try:
            subprocess.Popen(['firefox', '--new-window', url])
            
            # Kurz warten bis Firefox geladen ist
            time.sleep(2)
            
            # Zum zweiten Bildschirm verschieben
            self.move_to_secondary_display()
            
            logger.info(f"URL geöffnet: {url}")
            
        except Exception as e:
            logger.error(f"Fehler beim Öffnen der URL: {e}")
    
    def stop(self):
        """Stoppt den Service"""
        self.running = False
        if self.server_socket:
            self.server_socket.close()
        logger.info("LinuxCast gestoppt")

def main():
    """Hauptfunktion"""
    cast = LinuxCast()
    
    try:
        cast.start()
    except KeyboardInterrupt:
        logger.info("Service wird beendet...")
        cast.stop()
    except Exception as e:
        logger.error(f"Schwerwiegender Fehler: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()