#!/bin/bash
# Puertos de acceso de R-SW1 (G05): los levanta al arrancar la VM.
#
# Por qué: tras un reinicio del VNRT, Linux deja abajo las interfaces que no están en
# Netplan. g05-redundancia solo levanta los enlaces del fabric (ens4/ens5), así que el
# puerto de usuarios (ens7, OpenFlow 4) y el del IDS (ens6, OpenFlow 3) quedaban DOWN:
# ningún EAPOL llegaba a la tabla 0 y nadie podía autenticarse (11/12/2026).
#
# Uso (en R-SW1, con sudo):  g05-puertos-acceso [puerto ...]   (por defecto: ens6 ens7)
# Instalación (en R-SW1, con el script y la unidad copiados en /tmp):
#   sudo install -m 755 /tmp/g05-puertos-acceso.sh /usr/local/sbin/g05-puertos-acceso
#   sudo install -m 644 /tmp/g05-puertos-acceso.service /etc/systemd/system/
#   sudo systemctl daemon-reload && sudo systemctl enable --now g05-puertos-acceso
set -euo pipefail
BR=br0
if [ $# -gt 0 ]; then PUERTOS=("$@"); else PUERTOS=(ens6 ens7); fi

# ovs-vswitchd puede tardar en tener br0 listo después del arranque.
for _ in $(seq 1 30); do
  ovs-ofctl -O OpenFlow13 show "$BR" >/dev/null 2>&1 && break
  sleep 2
done

for nic in "${PUERTOS[@]}"; do
  ip link set dev "$nic" up
  # Quita PORT_DOWN en OpenFlow por si el puerto quedó deshabilitado en OVS.
  ovs-ofctl -O OpenFlow13 mod-port "$BR" "$nic" up
  echo "$(hostname): $nic $(cat "/sys/class/net/$nic/operstate")"
done
