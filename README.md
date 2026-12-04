# Telegram Desktop in Docker over AmneziaWG VPN

A project for running an isolated **Telegram Desktop** client in your browser (via KasmVNC) with all traffic routed through an obfuscated **AmneziaWG** (`amneziawg-go`) VPN tunnel.

Includes a built-in Web UI for switching between different VPN configurations on the fly without restarting containers or dropping your Telegram session.

---

## Features

* **Complete traffic isolation**: the Telegram container shares the network stack of the VPN container (`network_mode: "service:vpn"`).
* **Userspace implementation (`amneziawg-go`)**: requires no kernel module compilation on the host machine (works out of the box on Windows/WSL2, macOS, and Linux).
* **VPN Management Web UI**: view your current external IP and switch servers in one click via a browser or HTTP API.
* **Persistent session**: Telegram login data is stored locally in a mounted directory.

---

## System Requirements

* **Docker Engine**: version `20.10.0` or higher.
* **Docker Compose**: version `v2.0.0` or higher (`docker compose` CLI).
* **OS**: Windows 10/11 (with WSL2 enabled in Docker Desktop), Linux, or macOS.
* Host support for the `/dev/net/tun` device.

---

## Project Structure

```text
.
├── configs/                # Directory for AmneziaWG .conf files (in .gitignore)
├── telegram_data/          # Telegram session and app data (auto-created, in .gitignore)
├── .env                    # Environment variable with the default config name (in .gitignore)
├── Dockerfile.vpn          # Builds the image with amneziawg-go, amneziawg-tools, and Web UI
├── docker-compose.yml      # Defines the VPN + Telegram container stack
├── entrypoint.sh           # Initializes the tunnel and starts the Web UI
├── webui.py                # Web interface and API for switching VPN servers
└── README.md
```

---

## Installation and Setup

### 1. Clone the repository
```bash
git clone https://github.com/flipsyde59/dockerTelegramUnreached
cd dockerTelegramUnreached
```

### 2. Add VPN configurations (`configs/`)
The `configs/` directory is excluded from Git for security reasons. Create it in the project root and place your `.conf` files inside (e.g., downloaded from your VPN provider with AmneziaWG support):

```bash
mkdir configs
```
Place one or more configuration files inside, for example:
* `configs/NetherlandsAmsterdam.conf`
* `configs/GermanyFrankfurt.conf`

### 3. Create the `.env` file
The `.env` file is also listed in `.gitignore`. Create it in the project root and specify the configuration file name to be used on startup:

```env
VPN_CONFIG=NetherlandsAmsterdam.conf
```

### 4. Build and start the containers
```bash
docker compose up -d --build
```
*Note: on the first run, Docker will pull the `lscr.io/linuxserver/telegram` image (~1.7 GB) and compile `amneziawg-go`.*

---

## Usage

Once running, two local web interfaces will be available:

1. **Telegram Desktop**: **[http://localhost:3000](http://localhost:3000)**  
   Open in your browser to log in via QR code or phone number.
2. **VPN Control Panel**: **[http://localhost:8080](http://localhost:8080)**  
   Displays the active configuration file, current external IP address, and buttons to instantly switch to any `.conf` file from the `configs/` directory.

### Switching servers via API
You can switch servers programmatically using a POST request:
```bash
curl -X POST -d "config=GermanyFrankfurt.conf" http://localhost:8080/switch
```

---

## Useful Commands

* **Check the external IP of the Telegram container**:
  ```bash
  docker exec -it telegram-client curl -s ifconfig.me
  ```
* **Inspect tunnel status and handshake**:
  ```bash
  docker exec -it amnezia-vpn awg show
  ```
* **View VPN container logs**:
  ```bash
  docker logs amnezia-vpn
  ```
* **Stop the project**:
  ```bash
  docker compose down
  ```

## License

This project is licensed under the [MIT License](LICENSE).
