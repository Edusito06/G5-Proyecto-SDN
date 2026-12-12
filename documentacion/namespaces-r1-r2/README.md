# Uso de namespaces en la VM Alumno para R1 y R2

Esta demo usa dos identidades en la misma VM. **R1** autentica al usuario por 802.1X/EAP-TLS. **R2** decide a qué servicios llega ese usuario. Ejecuta los comandos en la **consola de la VM Alumno**, salvo donde se indica R-SW1, ONOS-1 o el dispositivo que abre el navegador.

| Namespace | Usuario | Rol | Portal G10, `10.100.1.10:443` | Notas G06, `10.100.0.130:443` |
|---|---|---|---|---|
| `u-alu` | `alu01` | Alumno, VLAN 200 | Permitido | Denegado |
| `u-doc` | `doc01` | Docente, VLAN 300 | Permitido | Permitido |

Los dos namespaces tienen su propia interfaz, MAC, dirección IP y rutas. Comparten el puerto 4 de R-SW1. La app AAA del slice admite un *supplicant* 802.1X por puerto: haz la demo de un rol a la vez y cierra la sesión antes de cambiar al otro. [Topología de usuarios](../../politica/topology.yaml) · [Política de acceso](../../politica/policy.yaml)

## 1. Listar los namespaces e iniciar sesión con R1

```bash
ip netns list
sudo ip -n u-alu -br link
```

Busca `u-alu` y `u-doc` en la lista. La forma general es **`sudo g05-r1 login NAMESPACE USUARIO`**. El primer argumento elige desde qué interfaz se autentica el cliente. El segundo elige la identidad y, por defecto, su certificado. Para el rol alumno, la cuenta del proyecto es **`alu01`**. [Código de g05-r1](../../politica/g05-r1.sh)

```bash
sudo g05-r1 login u-alu alu01
```

Espera `u-alu (alu01): EAP-Success (supplicant)`. Después solicita la IP del rol y comprueba la ruta al Portal.

```bash
sudo g05-r1 dhcp u-alu
sudo ip -n u-alu -br -4 addr
sudo ip -n u-alu -4 route get 10.100.1.10
```

Se espera una IP de `10.20.0.0/24` y una ruta por `10.20.0.1` con `dev u-alu`. Si el login indica rechazo o falta la dirección, resuelve R1 antes de interpretar un *timeout* como una decisión de R2.

### Verificar la IP, la MAC y la VLAN 200 en R-SW1

Con `alu01` autenticado y con su concesión DHCP, abre la **consola de R-SW1**. Consulta las reglas instaladas en `br0` para la MAC de `u-alu` y el puerto donde entra su tráfico. En esta topología, `ens7` corresponde al puerto OpenFlow 4. [Inventario de R-SW1 y u-alu](../../politica/topology.yaml)

```bash
MAC=02:05:00:00:00:02
PUERTO=$(sudo ovs-vsctl get Interface ens7 ofport)
echo "ens7 = puerto OpenFlow $PUERTO"

# T1: mostrar la regla IPv4 que admite esta combinación de puerto, MAC e IP.
sudo ovs-ofctl -O OpenFlow13 --no-names dump-flows br0 "table=1,ip,in_port=$PUERTO,dl_src=$MAC" | grep 'nw_src='

# T3: ver qué etiqueta VLAN aplica el switch a las tramas de ese alumno.
sudo ovs-ofctl -O OpenFlow13 --no-names dump-flows br0 "table=3,in_port=$PUERTO,dl_src=$MAC"
```

| Regla esperada en R-SW1 | Qué comprobar |
|---|---|
| T1 · prioridad `50000` | `in_port=4` y `dl_src=02:05:00:00:00:02` identifican al cliente. `nw_src` debe coincidir con la IPv4 que mostró `u-alu` después de DHCP. La acción es `goto_table:2`. |
| T3 · prioridad `35000` | Para el mismo puerto y MAC, `push_vlan:0x8100` añade la etiqueta 802.1Q y `set_field:4296->vlan_vid` asigna **VLAN 200**. OVS también puede mostrar el valor en hexadecimal, `0x10c8`. El bit `0x1000` indica etiqueta presente y los 12 bits inferiores contienen `0x0c8` (200). Luego sigue `goto_table:4`. |

La regla de T3 muestra la asignación instalada. Para demostrar que también se usa, ejecuta el `curl` al Portal del paso 2 y vuelve a consultar T3 en R-SW1. El contador `n_packets` de esa regla debería aumentar. [Código que genera T1 y T3](../../politica/r2ctl.py)

## 2. Alumno: Portal permitido y Notas denegado

**Portal por TCP, por IP y por nombre.** El servidor de Recursos de esta demo sirve **HTTP en el puerto 443**. Escribe `http://` y conserva `:443` tanto con la IP como con el dominio. [Servidor de la demo](../../infraestructura/files/svc.py) · [Puertos de Recursos](../../infraestructura/files/servidores.sh)

```bash
sudo ip netns exec u-alu nc -zv -w2 10.100.1.10 443
sudo ip netns exec u-alu curl --noproxy '*' -i --max-time 5 http://10.100.1.10:443/
sudo ip netns exec u-alu getent ahostsv4 portal.campus.lab
sudo ip netns exec u-alu curl --noproxy '*' -i --max-time 5 http://portal.campus.lab:443/
```

**Resultado esperado:** `nc` indica conexión exitosa, el nombre resuelve a `10.100.1.10` y ambas solicitudes devuelven `HTTP/1.1 200 OK` con el HTML del Portal. Si la prueba por IP funciona y la de nombre falla, revisa el DNS desde `u-alu`: `sudo ip netns exec u-alu cat /etc/resolv.conf`. El DNS del campus es `10.100.1.130`.

**Notas, desde la misma sesión de alumno:**

```bash
sudo ip netns exec u-alu nc -zv -w2 10.100.0.130 443
```

**Resultado esperado:** la conexión expira y `nc` devuelve un código distinto de cero. La prueba de docente del paso 4 permite comprobar que el mismo servicio sí responde a un rol autorizado.

**Qué demuestra cada comando.** `ip netns exec u-alu` ejecuta el programa con la red de ese alumno. `nc -z` empieza con un SYN. Si el servicio acepta la conexión, el sistema completa el intercambio **SYN, SYN-ACK, ACK** y `nc` cierra sin enviar una petición de aplicación. Si el switch descarta el tráfico, pueden verse reintentos del SYN hasta el *timeout*. `curl` completa la conexión y además envía un **GET HTTP**: permite comprobar qué página devolvió el servidor. [Manual de nc](https://man.openbsd.org/nc)

## 3. Abrir el Portal en un navegador a través de u-alu

Mantén autenticado a `alu01`. El proxy del proyecto escucha en el *loopback* de la VM Alumno y abre las conexiones a los servicios **dentro del namespace seleccionado**. SSH transporta el tráfico del navegador hasta ese proxy; R-SW1 recibe las conexiones con la identidad de `u-alu`. [Código y destinos del proxy](../../pruebas/proxy-web.py)

### En la VM Alumno

Si `/usr/local/sbin/g05-proxy-web` ya está instalado, pasa al arranque. Para instalarlo desde una copia del repositorio en la VM, ejecuta desde la raíz del proyecto:

```bash
sudo install -m 0755 pruebas/proxy-web.py /usr/local/sbin/g05-proxy-web
```

Si la copia del repositorio está en tu computadora, desde su raíz usa `scp -P 5813 pruebas/proxy-web.py ubuntu@10.20.12.7:g05-proxy-web.py`. Después ejecuta en la VM Alumno `sudo install -m 0755 ~/g05-proxy-web.py /usr/local/sbin/g05-proxy-web`.

**Caso general:** asigna a `NS` el namespace que ya autenticó R1. Para esta prueba usa `u-alu`.

```bash
NS=u-alu
sudo systemd-run --unit=g05-proxy-web --collect /usr/bin/python3 /usr/local/sbin/g05-proxy-web "$NS"
sudo systemctl status g05-proxy-web --no-pager
```

Se espera `active (running)`. Si el servicio ya está activo, usa `sudo systemctl show -p ExecStart g05-proxy-web` para ver el namespace. Si es el correcto, reutilízalo. Para cambiar de rol, termina primero la demo anterior y detén el proxy con `sudo systemctl stop g05-proxy-web`.

### En el dispositivo que abre el navegador

Conecta ese dispositivo a la VPN del VNRT. El gateway reenvía TCP/5813 al SSH de **Alumno**. Elige **uno** de los siguientes comandos y deja abierto el túnel mientras navegas. Cada `-L` enlaza un puerto de tu dispositivo con el puerto del proxy en la VM.

**Windows, PowerShell:**

```powershell
ssh.exe -N -o ExitOnForwardFailure=yes -p 5813 -L 127.0.0.1:8082:127.0.0.1:8082 -L 127.0.0.1:8083:127.0.0.1:8083 ubuntu@10.20.12.7
```

**Linux o macOS, Bash:**

```bash
ssh -N -o ExitOnForwardFailure=yes -p 5813 \
  -L 127.0.0.1:8082:127.0.0.1:8082 \
  -L 127.0.0.1:8083:127.0.0.1:8083 ubuntu@10.20.12.7
```

**iPhone o iPad:** en Blink Shell ejecuta el siguiente comando. Mantén activa la conexión SSH y abre Safari en el mismo dispositivo. [Reenvío de puertos con Blink Shell](https://docs.blink.sh/advanced/advanced-ssh#tunnels)

```sh
ssh -N -p 5813 -L 127.0.0.1:8082:127.0.0.1:8082 -L 127.0.0.1:8083:127.0.0.1:8083 ubuntu@10.20.12.7
```

Escribe la **URL completa en la barra de direcciones**. Usa una pestaña privada o recarga la página al cambiar de rol para que una página guardada en caché no se confunda con una conexión nueva.

| URL del navegador | Destino que abre el proxy desde el namespace | Resultado con `u-alu` |
|---|---|---|
| `http://127.0.0.1:8082/` | Portal, `10.100.1.10:80` | Muestra el Portal |
| `http://127.0.0.1:8083/` | Notas, `10.100.0.130:443` | La página no carga |

El proxy ya define el Portal en **TCP/80**. Los comandos directos del paso 2 prueban el **TCP/443** que exige la demo. Para ver qué conexión abrió el proxy, consulta en Alumno `sudo journalctl -u g05-proxy-web -n 12 --no-pager`. Al terminar, cierra el túnel con **Ctrl+C** y detén el proxy en Alumno:

```bash
sudo systemctl stop g05-proxy-web
```

## 4. Docente: probar el mismo recurso Notas

En la **VM Alumno**, cierra la sesión de alumno antes de autenticar a `doc01`. Así la comparación cambia el rol y conserva la misma IP de destino y el mismo puerto.

```bash
sudo g05-r1 logout u-alu
sudo g05-r1 login u-doc doc01
```

Tras `EAP-Success`, solicita la IP y repite la prueba:

```bash
sudo g05-r1 dhcp u-doc
sudo ip -n u-doc -br -4 addr
sudo ip netns exec u-doc nc -zv -w2 10.100.0.130 443
sudo ip netns exec u-doc curl --noproxy '*' -i --max-time 5 http://10.100.0.130:443/
sudo ip netns exec u-doc curl --noproxy '*' -i --max-time 5 http://portal.campus.lab:443/
```

Se espera una IP de `10.30.0.0/24`, conexión exitosa a Notas y `200 OK` con la página **Registro de notas**. El Portal también está permitido al docente. Para mostrar Notas en el navegador, repite el paso 3 con `NS=u-doc` y abre `http://127.0.0.1:8083/`. Al finalizar, detén el proxy si lo usaste y ejecuta `sudo g05-r1 logout u-doc`.

El inventario publicado identifica Notas por IP. Si tu slice también tiene el registro `notas.campus.lab`, puedes probarlo **antes del logout**. Confirma que el nombre resuelve a `10.100.0.130`:

```bash
sudo ip netns exec u-doc getent ahostsv4 notas.campus.lab | grep -q '^10\.100\.0\.130 ' &&
  sudo ip netns exec u-doc curl --noproxy '*' -i --max-time 5 http://notas.campus.lab:443/
```

## Si la sesión vence y status aún indica éxito

> **Advertencia sobre `g05-r1 status`.** `sudo g05-r1 status u-alu` consulta al *supplicant* local. Cuando el servicio `identity` cierra la sesión por *timeout*, el estado local puede seguir mostrando `EAP state=SUCCESS` o `suppPortStatus=Authorized`. La IP asignada también puede seguir visible. Para comprobar el acceso vigente, consulta la sesión en ONOS-1 y repite una petición al Portal desde el namespace. [Implementación de status](../../politica/g05-r1.sh) · [Caducidad de sesiones en identity](../../politica/identity.py)

En la **consola de ONOS-1**, este comando muestra únicamente la sesión de `alu01`; para el docente cambia el usuario por `doc01`:

```bash
curl -fsS http://127.0.0.1:5001/identity/sessions |
  python3 -c 'import json,sys; print([s for s in json.load(sys.stdin) if s.get("usuario") == "alu01"])'
```

Con la sesión activa y DHCP completado, busca `VINCULADO`, la IP del rol y la MAC del namespace. Si la consulta funciona y devuelve `[]`, `identity` ya no tiene esa sesión. En Alumno, repite `sudo g05-r1 login u-alu alu01`, espera el éxito de EAP, ejecuta `sudo g05-r1 dhcp u-alu` y vuelve a probar el Portal.
