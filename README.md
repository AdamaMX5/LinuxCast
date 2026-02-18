# LinuxCast

LinuxCast is a Python application that simulates a Chromecast device on your Linux machine. It receives streaming commands from mobile devices and opens them in Firefox on a secondary screen (like a TV connected via HDMI) in fullscreen mode with ad-blocking support.

## How It Works

1. **Network Discovery**: LinuxCast announces itself on the local network as a streaming device
2. **Command Reception**: Listens for HTTP POST commands from mobile devices
3. **Browser Integration**: Launches Firefox with the requested content
4. **Multi-Monitor Support**: Automatically moves Firefox to your secondary display (TV)
5. **HDMI-CEC**: Can send power-on signals to your TV via HDMI

### Supported Commands

- **YouTube**: `youtube/v=VIDEO_ID` or full URL
- **ARD Mediathek**: `ard/v=VIDEO_ID`
- **ZDF Mediathek**: `zdf/v=VIDEO_ID`
- **Any URL**: Send any video URL directly

## Installation

### Prerequisites

- Linux system with X11
- Firefox browser installed
- Python 3.6 or higher
- Two displays (e.g., monitor + TV via HDMI)

### Automatic Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/linuxcast.git
cd linuxcast

2. Make the installation script executable:

chmod +x install.sh

3. Run the installation script:

sudo ./install.sh

Manual Installation
1. Install dependencies:

sudo apt-get update
sudo apt-get install -y python3-pip firefox xdotool cec-utils
pip3 install netifaces

2. Create necessary directories:

sudo mkdir -p /etc/linuxcast
sudo mkdir -p /usr/local/bin

3. Copy files:

sudo cp linuxcast.py /usr/local/bin/
sudo chmod +x /usr/local/bin/linuxcast.py
sudo cp config.ini /etc/linuxcast/

4. Create log file:

sudo touch /var/log/linuxcast.log
sudo chown $USER:$USER /var/log/linuxcast.log

5. Install systemd service:

sudo cp linuxcast.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl enable linuxcast.service


Configuration
Edit /etc/linuxcast/config.ini to customize:

[NETWORK]
port = 8080                    # HTTP server port

[DISPLAY]
main = :0                      # Main display
secondary = HDMI-1             # Your TV/output name
use_xrandr = true              # Use xrandr for window management

[BROWSER]
command = firefox               # Browser command
fullscreen = true               # Start in fullscreen
adblock_enabled = true          # AdBlock support

[DEVICE]
name = Linux Cast               # Device name in network
model = Custom Streaming Device
manufacturer = Python App


Usage

Start the Service

# Start the service
sudo systemctl start linuxcast

# Check status
sudo systemctl status linuxcast

# View logs
tail -f /var/log/linuxcast.log

# Stop the service
sudo systemctl stop linuxcast


Send Commands from Mobile/Client
You can send HTTP POST requests to LinuxCast:

import requests
import json

def send_command(server_ip, command, url=""):
    data = {
        'command': command,
        'url': url
    }
    response = requests.post(f"http://{server_ip}:8080", json=data)
    return response.text

# Examples
send_command('192.168.1.100', 'youtube/v=dQw4w9WgXcQ')
send_command('192.168.1.100', 'ard/v=123456789')
send_command('192.168.1.100', 'zdf/v=987654321')
send_command('192.168.1.100', 'url', 'https://example.com/video.mp4')


Or use the included test client:

./test_client.py 192.168.1.100 youtube/v=dQw4w9WgXcQ
./test_client.py 192.168.1.100 url "https://example.com/video"


Troubleshooting
Firefox doesn't move to second screen

Check your display names with xrandr

Update secondary in config.ini with the correct output name

Ensure xdotool is installed

HDMI-CEC not working
Install cec-utils: sudo apt-get install cec-utils

Check if your TV supports CEC

Verify HDMI cable supports CEC

Service won't start
Check logs: journalctl -u linuxcast -f

Verify Python dependencies are installed

Ensure Firefox is installed

License
MIT License - feel free to use and modify


