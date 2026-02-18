#test_client
"""
Test-Client zum Senden von Befehlen an den Chromecast Simulator
"""

import socket
import json
import sys

def send_command(server_ip, command, url=""):
    """Sendet einen Befehl an den Chromecast Simulator"""
    data = {
        'command': command,
        'url': url
    }
    
    try:
        # Socket erstellen
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.connect((server_ip, 8080))
        
        # HTTP POST Request
        request = f"POST / HTTP/1.1\r\n"
        request += f"Host: {server_ip}\r\n"
        request += "Content-Type: application/json\r\n"
        request += f"Content-Length: {len(json.dumps(data))}\r\n"
        request += "\r\n"
        request += json.dumps(data)
        
        sock.send(request.encode('utf-8'))
        
        # Response empfangen
        response = sock.recv(4096).decode('utf-8')
        print(f"Antwort: {response}")
        
        sock.close()
        
    except Exception as e:
        print(f"Fehler: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Verwendung: test_client.py <server_ip> <command> [url]")
        print("Beispiele:")
        print("  test_client.py 192.168.1.100 youtube/v=xyz")
        print("  test_client.py 192.168.1.100 ard/v=123456")
        print("  test_client.py 192.168.1.100 zdf/v=789012")
        print("  test_client.py 192.168.1.100 url https://example.com/video")
        sys.exit(1)
    
    server_ip = sys.argv[1]
    command = sys.argv[2]
    url = sys.argv[3] if len(sys.argv) > 3 else ""
    
    send_command(server_ip, command, url)