#!/bin/bash
set -e

export WG_QUICK_USERSPACE_IMPLEMENTATION=amneziawg-go

# Подменяем iptables-restore на заглушку, так как ядро WSL2 не поддерживает модуль CONNMARK
printf '#!/bin/sh\ncat > /dev/null\nexit 0\n' > /usr/local/bin/iptables-restore
chmod +x /usr/local/bin/iptables-restore

CONFIG_FILE="/configs/${VPN_CONFIG}"

if [ ! -f "$CONFIG_FILE" ]; then
    echo "Ошибка: конфиг $CONFIG_FILE не найден!"
    exit 1
fi

mkdir -p /etc/amnezia/amneziawg
grep -v '^DNS' "$CONFIG_FILE" > /etc/amnezia/amneziawg/awg0.conf
chmod 600 /etc/amnezia/amneziawg/awg0.conf
echo "${VPN_CONFIG}" > /tmp/current_vpn.txt

echo "nameserver 1.1.1.1" > /etc/resolv.conf

awg-quick up awg0

python3 /webui.py &

trap 'awg-quick down awg0; exit 0' SIGTERM SIGINT
sleep infinity &
wait $!
