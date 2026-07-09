#!/bin/bash
set -e

echo "=========================================="
echo " Starting VPS Automation & Odysseus Setup "
echo "=========================================="

echo "--> Updating system..."
sudo apt update && sudo apt upgrade -y
sudo apt install -y curl wget git build-essential ufw

echo "--> Installing Tailscale..."
curl -fsSL https://tailscale.com/install.sh | sh
echo "--> Starting Tailscale mesh..."
sudo tailscale up

echo "--> Installing Docker engine..."
curl -fsSL https://get.docker.com | sh
sudo usermod -aG docker $USER

echo "--> Deploying Odysseus via Docker Compose..."
cd $HOME
if [ -d "odysseus" ]; then
    echo "   Odysseus directory already exists, pulling updates..."
    cd odysseus && git pull
else
    git clone https://github.com/pewdiepie-archdaemon/odysseus.git
    cd odysseus
fi

GITHUB_RAW="https://raw.githubusercontent.com/strawgod/cirrus/main"
echo "--> Appending custom server configs..."
curl -fsSL "$GITHUB_RAW/.env" -o .env

echo "--> Building and starting containers..."
sudo docker compose up -d --build

echo "--> Waiting for Odysseus to generate your admin account..."
sleep 10

ADMIN_PASS_LINE=$(sudo docker compose logs odysseus | grep -i "password" | tail -n 1)

echo "--> Pulling custom terminal layouts..."
sudo add-apt-repository ppa:zhangsongcui3371/fastfetch -y && sudo apt update
sudo apt install -y fastfetch

curl -fsSL "$GITHUB_RAW/.bashrc" -o "$HOME/.bashrc"
mkdir -p "$HOME/.config/fastfetch"
curl -fsSL "$GITHUB_RAW/fastfetch/config.jsonc" -o "$HOME/.config/fastfetch/config.jsonc"

echo "--> Pulling custom animation script..."
mkdir -p "$HOME/.local/bin"

# Download the python animation script
curl -fsSL "$GITHUB_RAW/fastfetch/lake.py" -o "$HOME/.local/bin/lake.py"
chmod +x "$HOME/.local/bin/lake.py"

echo "--> Securing firewall..."
sudo ufw default deny incoming
sudo ufw default allow outgoing
sudo ufw allow in on tailscale0
sudo ufw allow 22/tcp
sudo ufw --force enable

clear
echo "================================================================"
echo " SETUP SUCCESSFUL!"
echo "================================================================"
echo " Your server is isolated behind your Tailscale Net."
echo " Access Odysseus at: http://<YOUR-TAILSCALE-IP>:7000"
echo ""
echo " FIRST-TIME LOGIN CREDENTIALS:"
if [ -n "$ADMIN_PASS_LINE" ]; then
    echo " $ADMIN_PASS_LINE"
else
    echo " Admin account created. If password isn't visible, view it with:"
    echo " 'sudo docker compose logs odysseus | grep password'"
fi
echo "================================================================"
echo " Please log out and log back in to apply shell changes."
