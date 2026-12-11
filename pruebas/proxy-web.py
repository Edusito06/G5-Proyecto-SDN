#!/usr/bin/env python3
"""Proxy web de la demo (G05): ver en un navegador lo que ve un usuario simulado.

Corre en la VM Alumno (con sudo). Escucha en 127.0.0.1 (red de la VM) y abre cada
conexión hacia el servidor DESDE el namespace del usuario (por defecto u-alu = alu01),
así que el tráfico sale por R-SW1 con la MAC e IP de ese usuario y pasa por las mismas
reglas de R1/R2/R3/R4 que cualquier otro tráfico suyo: si su rol no puede llegar a un
recurso, el navegador tampoco.

  127.0.0.1:8081 -> Mesa de ayuda 10.100.1.150:80
  127.0.0.1:8082 -> Portal        10.100.1.10:80
  127.0.0.1:8083 -> Notas         10.100.0.130:443 (HTTP plano; solo docente/admin)

Uso en Alumno:  sudo systemd-run --unit g05-proxy-web --collect \\
                     /usr/bin/python3 /usr/local/sbin/g05-proxy-web u-alu
Desde el Mac:   ssh -S ~/.ssh/ctl-5813 -O forward -L 8081:127.0.0.1:8081 \\
                     -L 8082:127.0.0.1:8082 -L 8083:127.0.0.1:8083 x@10.20.12.7
                y abrir http://localhost:8081 (8082, 8083).
Detener:        sudo systemctl stop g05-proxy-web   (en Alumno)
"""
import os
import socket
import sys
import threading

NS = sys.argv[1] if len(sys.argv) > 1 else 'u-alu'
DESTINOS = {8081: ('10.100.1.150', 80), 8082: ('10.100.1.10', 80), 8083: ('10.100.0.130', 443)}


def copiar(src, dst):
    try:
        while True:
            data = src.recv(65536)
            if not data:
                break
            dst.sendall(data)
    except OSError:
        pass
    finally:
        try:
            dst.shutdown(socket.SHUT_WR)
        except OSError:
            pass


def atender(cli, destino):
    try:
        srv = socket.create_connection(destino, timeout=5)   # se crea dentro del namespace
    except OSError as e:
        print(f'{NS} -> {destino[0]}:{destino[1]} sin respuesta ({e})', flush=True)
        cli.close()
        return
    srv.settimeout(None)
    print(f'{NS} -> {destino[0]}:{destino[1]} conectado', flush=True)
    t = threading.Thread(target=copiar, args=(srv, cli), daemon=True)
    t.start()
    copiar(cli, srv)
    t.join()
    cli.close()
    srv.close()


def escuchar(lst, destino):
    while True:
        cli, _ = lst.accept()
        threading.Thread(target=atender, args=(cli, destino), daemon=True).start()


# Los sockets de escucha se crean en la red de la VM (los alcanza el túnel SSH)...
escuchas = []
for puerto, destino in DESTINOS.items():
    s = socket.socket()
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    s.bind(('127.0.0.1', puerto))
    s.listen(64)
    escuchas.append((s, destino))
# ...y después el proceso entra al namespace del usuario: los hilos que se crean desde
# aquí lo heredan, así que toda conexión hacia los servidores sale como ese usuario.
fd = os.open(f'/run/netns/{NS}', os.O_RDONLY)
os.setns(fd, os.CLONE_NEWNET)
os.close(fd)
print(f'proxy web listo: {", ".join(f"127.0.0.1:{p} -> {d[0]}:{d[1]}" for p, d in DESTINOS.items())} '
      f'(sale desde {NS})', flush=True)
hilos = [threading.Thread(target=escuchar, args=e, daemon=True) for e in escuchas]
for h in hilos:
    h.start()
for h in hilos:
    h.join()
