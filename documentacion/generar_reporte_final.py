#!/usr/bin/env python3
"""Genera G05_Reporte_Final_TEL354.pdf (Examen 2, TEL354, G05).

Reutiliza los diagramas, tablas y fichas de generar_informe.py (Lab 7) y agrega el HLD de
todos los módulos, el LLSD con APIs y análisis cuantitativo, el plan de pruebas con sus
resultados y la guía de evidencias para la rúbrica.

Uso (desde la raíz del repo, con reportlab y pyyaml):
    python3 documentacion/generar_reporte_final.py
"""
import subprocess
import sys
from datetime import date
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import cm
from reportlab.platypus import KeepTogether, PageBreak, Paragraph, SimpleDocTemplate, Spacer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generar_informe as gi  # noqa: E402

RAIZ = gi.RAIZ
SALIDA = RAIZ / 'documentacion' / 'G05_Reporte_Final_TEL354.pdf'
REPO = gi.REPO
S = gi.S
tabla, lista, codigo = gi.tabla, gi.lista, gi.codigo
AZUL, AZUL_C, VERDE, ROJO, AMBAR = gi.AZUL, gi.AZUL_C, gi.VERDE, gi.ROJO, gi.AMBAR

# Las secciones del Lab 7 se reutilizan con la numeración de este reporte.
RENUM = {
    '1. Arquitectura del sistema': ('1. Arquitectura final', 'h1'),
    'Módulos y despliegue': ('1.1 Módulos y despliegue', 'h2'),
    'API REST de identity (expuesta e implementada)': ('1.2 Comunicación entre módulos: API REST de identity', 'h2'),
    '2. Diagrama de red de la topología implementada': ('1.4 Topología implementada en el slice', 'h2'),
    '3. Definición de roles y recursos': ('2.2 Roles, usuarios y recursos', 'h2'),
    '4. Políticas de acceso a recursos': ('2.3 Política de acceso por rol (matriz)', 'h2'),
    'Precedencia y multirol': ('Precedencia, multirol y pipeline', 'h3'),
    '6. Plan de pruebas validado': ('4.2 Pruebas unitarias por módulo (fichas)', 'h2'),
    'Pruebas adicionales': ('Suites adicionales', 'h3'),
    '7. Métricas del requerimiento específico (R3) y de R4': ('4.5 Resultados de R3 y R4 en el slice', 'h2'),
    'R3: ataques desde un usuario autenticado (prueba-r3.sh, corrida del 24/11/2026)':
        ('R3: ataques desde un usuario autenticado (prueba-r3.sh, corrida del 24/11/2026)', 'h3'),
    'R4: DDoS (prueba-r4.sh)': ('R4: DDoS por consumo de ancho de banda (prueba-r4.sh, corrida del 24/11/2026)', 'h3'),
    'Recursos de los switches y del controlador (prueba-r2-escala.sh)':
        ('Recursos de los switches y del controlador (prueba-r2-escala.sh)', 'h3'),
    '8. Conclusiones': ('6. Conclusiones', 'h1'),
    '9. Repositorio': ('Repositorio', 'h2'),
}
_P_original = gi.P


def P(t, st='p'):
    if st in ('h1', 'h2', 'h3') and t in RENUM:
        t, st = RENUM[t]
    return _P_original(t, st)


gi.P = P


def sin_salto(story):
    if story and isinstance(story[-1], PageBreak):
        story.pop()


def commit():
    try:
        return subprocess.check_output(['git', '-C', str(RAIZ), 'rev-parse', '--short', 'HEAD'], text=True).strip()
    except Exception:
        return '—'


# ------------------------------------------------------------------ portada e índice
def portada(story):
    story += [Spacer(1, 2.6 * cm), P('TEL354 · Redes Definidas por Software · 2026-2', 'sub'), Spacer(1, 6),
              P('Reporte final del proyecto', 'tit'),
              P('Examen 2: arquitectura final, HLD, LLSD, plan de pruebas y código', 'sub'), Spacer(1, 1.0 * cm),
              P('Red de campus SDN con control in-band y alta disponibilidad', 'sub'),
              P('R1 · R2 · R3 (requerimiento específico) · R4 (adicional)', 'sub'), Spacer(1, 1.3 * cm)]
    filas = [['Grupo', 'G05'], ['Integrantes', '<br/>'.join(gi.INTEGRANTES)],
             ['Profesor', 'Christian Quispe Ordoñez'], ['Jefe de práctica', 'William D. Lavado Gonzales'],
             ['Fecha', date.today().strftime('%d/%m/%Y')],
             ['Repositorio', f'<link href="{REPO}">{REPO}</link> (commit {commit()})']]
    story.append(tabla(filas, [3.6 * cm, 11.4 * cm], cab=False,
                       estilo_extra=[('BACKGROUND', (0, 0), (0, -1), AZUL_C), ('FONTNAME', (0, 0), (0, -1), 'Arial-B')]))
    story.append(PageBreak())
    story.append(P('Contenido', 'h1'))
    story.append(tabla([
        ['Sección', 'Contenido'],
        ['0', 'Guía de evidencias para la rúbrica (dónde se justifica cada criterio)'],
        ['1', 'Arquitectura final: planos, módulos, despliegue, API entre módulos, cambios respecto al Ex1, topología, '
              'servicios de la intranet y nombres DNS'],
        ['2', 'High Level Software Design de todos los módulos: R1, R2, R3, R4, control in-band, redundancia, clúster, DHCP, '
              'arranque y operación del slice'],
        ['3', 'Low Level Software Design: pipeline OpenFlow, funciones, estructuras de datos, parámetros, APIs y análisis '
              'cuantitativo (incluye ocupación de tablas por switch y aplicaciones de ONOS)'],
        ['4', 'Plan de pruebas con resultados: unitarias (fichas), funcionales y de carga en el slice, demostración por rol, '
              're-ejecución del 11/12/2026, pruebas de falla y de operación'],
        ['5', 'Código del prototipo: repositorio, estructura, README, instalación, ejecución y guion de la demostración'],
        ['6', 'Conclusiones'],
        ['Anexos', 'A: plano de control · B: evidencia de R1–R4 en el slice · C: salida de pytest -v'],
    ], [2 * cm, 15 * cm]))
    story.append(Spacer(1, 8))
    story.append(P('Todas las cifras de este reporte se midieron en el slice VNRT del grupo (15 VMs) con los scripts del '
                   'directorio <font name="Mono">pruebas/</font> del repositorio; cada tabla indica el script que la '
                   'produjo, de modo que puede repetirse.', 'n'))
    seccion_0(story)


def seccion_0(story):
    story.append(P('0. Guía de evidencias para la rúbrica', 'h1'))
    story.append(P('Cada criterio de la rúbrica del Ex2 apunta a la sección de este reporte donde se muestra y justifica.', 'n'))
    story.append(tabla([
        ['Req.', 'Criterio', 'Evidencia en este reporte'],
        ['R0', 'Orden, LLSD con APIs, plan de pruebas', '§1–§6 (estructura), §3 (LLSD y APIs §3.4), §4 (plan y resultados)'],
        ['R0', 'Visión, madurez, rigurosidad, costo/escalabilidad', '§1.3, §2.1, §2.9, §3.5 (análisis cuantitativo; §3.5.6 '
               'ocupación de tablas y aplicaciones de ONOS), §4.7 (operación), §6'],
        ['R1', 'Bloqueo de accesos inválidos (%)', '§4.3 tabla «R1: accesos inválidos» (21/21, 100 %); fichas 1.1.2 y 1.2.1'],
        ['R1', 'Latencia de autenticación', '§4.3 «R1: latencia» (EAP-TLS 82 ms mediana); §3.5.1'],
        ['R1', 'Escalabilidad: roles y logins/s', '§3.5.1 (costo por rol); §4.3 «R1: autenticaciones por segundo» (~33/s); '
               '§3.5.6 (AAA: un supplicant por puerto)'],
        ['R1', 'Roles, permisos y flujo según LLSD; API; intentos fallidos; pruebas', '§2.4, §3.2, §3.4; fichas 1.1.1–1.2.1; '
               '§4.7 (login de alu01 tras la recuperación); Anexo B (radius.log)'],
        ['R2', 'Escalabilidad: nodos, recursos, sesiones, tasa de sesiones', '§3.5.2, §3.5.6 (reglas por switch: acceso frente a '
               'núcleo) y §4.4 (prueba-r2-escala.sh: 0–200 sesiones, 30–54 sesiones/s)'],
        ['R2', 'Bloqueo, recursos críticos, ACLs, integración con R1, logs', '§2.3 (matriz), §3.1 (T4), fichas 2.1.1–2.3.1, '
               '§4.4 (216 pruebas, 53/53 registrados; Notas: doc01 sí, alu01 no)'],
        ['R3', 'Detección, falsas alertas, sesiones/s, escalabilidad, tiempos', '§4.5 (8/8, 0 falsos, 400 sesiones/s sin '
               'pérdidas); re-ejecución del 11/12 (8/8 en 0,3–2,4 s); §3.5.3'],
        ['R3', 'Herramientas del LLSD, mitigación, registro de incidentes', '§2.6, §3.1 (T1/T2), fichas 3.1.1–3.3.1, '
               '§4.7 (registro robusto a líneas cortadas), Anexo B (incidentes)'],
        ['R4', 'Detección, fuente correcta, falsos positivos, escalabilidad, tiempos', '§4.5 (2/2 escenarios, 3/3 fuentes, '
               '0 falsos); re-ejecución del 11/12 (12,6 s / 13,7 s, mitigación 115–170 ms); §3.5.4'],
        ['R4', 'Detección y mitigación según LLSD sin afectar tráfico inocuo', '§2.7, §3.1 (T2 39000 + meter), fichas '
               '4.1.1–4.2.2, testigo a 1 061–1 092 Mbit/s sin limitar'],
        ['R5', 'Seguridad perimetral', 'Fuera del alcance implementado: el G05 implementó R1, R2, R3 (específico) y R4 (adicional)'],
        ['—', 'Código y README', '§5; repositorio con README de instalación y ejecución'],
    ], [1.1 * cm, 6.2 * cm, 9.7 * cm]))
    story.append(PageBreak())


# ------------------------------------------------------------------ 1. arquitectura
def seccion_1(story):
    gi.seccion_1(story)
    sin_salto(story)
    story.append(P('1.3 Cambios respecto a la arquitectura del Ex1', 'h2'))
    story.append(tabla([
        ['Aspecto', 'Ex1 (slice del parcial)', 'Ex2 (arquitectura final)', 'Motivo'],
        ['Topología', '4 switches, un solo controlador', '15 VMs, 6 switches OVS en 3 dominios de falla',
         'Alta disponibilidad y separación por edificios'],
        ['Control', 'ONOS de un nodo', 'Clúster ONOS-1 + ONOS-2 con Atomix ×3 (Raft), control in-band',
         'Sin punto único de falla en el control'],
        ['Redundancia', '—', 'BFD (100 ms) + grupos Fast Failover en cada switch (g05-redundancia.py)',
         'El VNRT no propaga la caída de portadora'],
        ['R1', '802.1X EAP-TLS + LDAP', 'Igual, más bloqueo de cuentas por intentos fallidos (g05-bloqueo) y respuesta de rechazo uniforme',
         'Pruebas R1-02 y R1-03'],
        ['R2', 'r2ctl declarativo, 6 tablas', 'identity reconcilia en cada evento (login, DHCP, alerta); Core-1 enruta y filtra con nftables',
         'Sesiones dinámicas y defensa en profundidad'],
        ['R3', 'Diseño', 'Suricata sobre espejo GRE + sensor de spoofing en T1 + bloqueo T2 con TTL y cuarentena',
         'El VNRT no entrega unicast ajeno al IDS'],
        ['R4', '—', 'Monitor de contadores de ONOS + meters OpenFlow por fuente (T2 39000)',
         'Requerimiento adicional'],
        ['Servicios', 'Banners de prueba', 'DNS autoritativo de campus.lab (10.100.1.130); páginas HTML por recurso '
         '(Portal, Mesa de Ayuda, Notas) servidas por svc.py', 'Demostrar R2 con la misma URL para distintos roles'],
        ['Operación', '—', 'Arranque reproducible tras reinicio del VNRT (g05-puertos-acceso), recuperación documentada '
         'del estado de Atomix, registro de incidentes tolerante a cortes', 'Fallas reales del 11/12/2026 (§4.7)'],
    ], [2.2 * cm, 3.6 * cm, 6.6 * cm, 4.6 * cm]))
    story.append(PageBreak())
    gi.seccion_2(story)
    sin_salto(story)
    story.append(P('1.5 Servicios de la intranet y nombres DNS', 'h2'))
    story.append(P('Los usuarios reciben por DHCP (Kea) el DNS 10.100.1.130, autoritativo de la zona '
                   '<font name="Mono">campus.lab</font> (flag aa, con resolución inversa). Cada usuario simulado tiene '
                   'además su <font name="Mono">/etc/netns/u-*/resolv.conf</font> con ese servidor y '
                   '<font name="Mono">search campus.lab</font>. Verificado el 11/12/2026 desde alu01, un invitado y un '
                   'docente: los cinco nombres resuelven y el Portal se abre por nombre.', 'n'))
    story.append(tabla([
        ['Servicio', 'Nombre DNS', 'Dirección IP', 'Recurso R2', 'Contenido (svc.py)'],
        ['Portal', 'portal.campus.lab', '10.100.1.10', 'G10 · general', 'Página HTML del campus'],
        ['Mesa de Ayuda', 'mesa-ayuda.campus.lab', '10.100.1.150', 'G12 · general (también cuarentena)', 'Página HTML de soporte'],
        ['DNS', 'dns.campus.lab', '10.100.1.130', 'G11 · general', 'DNS autoritativo de campus.lab'],
        ['LDAP', 'ldap.campus.lab', '10.100.0.18', 'G02 · crítico', 'OpenLDAP (identidades y grupos de rol)'],
        ['RADIUS', 'radius.campus.lab', '10.100.0.34', 'G03 · crítico', 'FreeRADIUS (EAP-TLS)'],
        ['Notas', '—', '10.100.0.130 (tcp/443)', 'G06 · intermedio (docente y admin)', 'Página HTML «solo docentes»'],
    ], [2.3 * cm, 3.6 * cm, 3.2 * cm, 4.2 * cm, 3.7 * cm]))
    story.append(P('Los servicios de prueba responden en cada IP de recurso; si existe <font name="Mono">&lt;recurso&gt;.html</font> '
                   'junto a svc.py, un GET / devuelve la página (infraestructura/files/paginas/). Así la demostración de R2 '
                   'usa la misma URL desde dos roles y solo cambia el resultado (§4.4).', 'n'))
    story.append(PageBreak())


# ------------------------------------------------------------------ 2. HLD
def flujo(pasos, ramas, titulo, fig):
    return [gi.diagrama_flujo(pasos, ramas, titulo=titulo), P(fig, 'cap')]


def seccion_2(story):
    story.append(P('2. High Level Software Design', 'h1'))
    story.append(P('2.1 Visión general de los módulos', 'h2'))
    story.append(P('El sistema se descompone en módulos con una sola responsabilidad que se comunican por interfaces '
                   'estándar (802.1X/RADIUS, OpenFlow 1.3, REST/JSON y archivos eve.json). El módulo central es '
                   '<b>identity</b>: une la identidad autenticada (usuario y rol), la ubicación física (switch, puerto, '
                   'MAC) y la IP asignada, y traduce cada cambio en reglas OpenFlow a través de ONOS.', 'n'))
    story.append(tabla([
        ['Módulo', 'Requerimiento', 'Entradas', 'Salidas'],
        ['FreeRADIUS + OpenLDAP + g05-bloqueo', 'R1', 'EAPOL vía app AAA de ONOS (RADIUS)', 'Access-Accept con VLAN = rol×100 o Access-Reject; POST /identity/sessions y /cuenta'],
        ['App AAA de ONOS + aaa-agent', 'R1', 'EAPOL del puerto de acceso', 'Eventos APPROVED/DENIED/LOGOFF a identity'],
        ['Kea DHCPv4 + hook', 'R1/R2', 'DHCP relayado por Core-1', 'IP en la subred del rol; POST /identity/dhcp'],
        ['identity + r2ctl', 'R1/R2/R3/R4', 'Sesiones, concesiones, alertas, contadores de ONOS', 'Reglas T0–T5 y meters por REST de ONOS; registro de seguridad'],
        ['Suricata + ids-agent', 'R3 (y registro de R2)', 'Espejo GRE del puerto de usuarios', 'POST /identity/alert con firma, origen, destino y MAC'],
        ['ddos.Detector (dentro de identity)', 'R4', 'Contadores T2/T3/T4/T5 cada 2,5 s', 'Fuentes a limitar o liberar'],
        ['org.g05.inband + g05-redundancia', 'Control', 'Topología y estado BFD', 'Rutas de control in-band y grupos Fast Failover'],
        ['Core-1 (router + nftables + dhcrelay)', 'R2/servicios', 'Tráfico etiquetado por rol', 'Enrutamiento usuarios → servicios, solo lo permitido'],
    ], [4.2 * cm, 2.3 * cm, 4.6 * cm, 5.9 * cm]))
    story.append(PageBreak())
    gi.seccion_3_4(story)
    sin_salto(story)

    story.append(P('2.4 HLD de R1: control de acceso por rol', 'h2'))
    story.append(P('Objetivo: solo usuarios válidos entran a la red, y cada uno con su rol. Ningún tráfico de usuario '
                   'pasa del switch de acceso antes de la autenticación 802.1X (salvo EAPOL).', 'n'))
    story += flujo([
        ('Equipo conecta: el puerto solo deja pasar EAPOL (T0 65000/65100)', '#FFF7E6'),
        ('App AAA de ONOS ↔ FreeRADIUS: EAP-TLS con el certificado X.509', '#EEF4FB'),
        ('post-auth: CN = identidad, usuario en LDAP, no bloqueado, grupo de red', '#F9FAFB'),
        ('Access-Accept con VLAN = rol×100 (mayor privilegio si es multirol)', '#F1F8F1'),
        ('identity une RADIUS + APPROVED (≤ 30 s): sesión (sw, puerto, MAC, rol)', '#F9FAFB'),
        ('Ventana DHCP → Kea asigna IP en la subred del rol → reglas T1/T3/T5', '#E7F5EC'),
    ], [(2, 'falla', 'Access-Reject uniforme (EAP-Failure)\ng05-bloqueo cuenta el fallo', '#FBEAEA'),
        (4, '5 fallos / 15 min', 'Cuenta bloqueada 15 min\n(pwdAccountLockedTime)', '#FBEAEA')],
        'Flujo de R1', 'Figura 3. Flujo de autenticación y asignación de rol (R1).')

    story.append(P('2.5 HLD de R2: acceso a recursos privilegiados', 'h2'))
    story.append(P('Objetivo: que cada rol llegue solo a los recursos que su política permite, con denegación por defecto, '
                   'y que los recursos críticos queden protegidos y registrados.', 'n'))
    story += flujo([
        ('policy.yaml: roles, recursos (nivel), permisos y denegaciones', '#F9FAFB'),
        ('r2ctl.compile_all: reglas T0–T5 por switch (política + sesiones)', '#EEF4FB'),
        ('identity.reconcile: diff contra ONOS (POST/DELETE /flows)', '#F9FAFB'),
        ('R-SW1: T3 pone la VLAN del rol; T4 permite o descarta por destino', '#FFF7E6'),
        ('Core-1: enruta solo usuarios → servicios (nftables)', '#F1F8F1'),
        ('Suricata (firmas R2): ACCESO_PERMITIDO / INTENTO_DENEGADO', '#E7F5EC'),
    ], [(3, 'bloque crítico', 'Descarte + muestreo al\ncontrolador (meter 10 pps)', '#FBEAEA')],
        'Flujo de R2', 'Figura 4. Traducción de la política y aplicación (R2).')
    story.append(PageBreak())

    story.append(P('2.6 HLD de R3: ataques encubiertos (requerimiento específico)', 'h2'))
    story.append(P('Objetivo: detectar reconocimiento, suplantación y abuso de servicios desde usuarios ya autenticados, '
                   'bloquear solo al atacante (por su MAC autenticada) y registrar el incidente.', 'n'))
    story.append(tabla([
        ['Amenaza', 'Mecanismo de detección', 'Umbral (medido)'],
        ['Escaneo de puertos', 'Suricata sid 1000001: SYN a puertos no ofrecidos', '11 SYN en 5 s'],
        ['Escaneo de red (ICMP / TCP)', 'sid 1000002 / 1000003', '16 / 11 en 5 s'],
        ['IP spoofing externo', 'sid 1000004: origen fuera del campus', '1 paquete'],
        ['IP spoofing interno', 'Sensor del switch: regla T1 45000 por usuario', '3 paquetes en 10 s'],
        ['SQLi / XSS / traversal / herramientas', 'sid 1000010–1000013', '1 request'],
        ['Todos contra uno (bot) / inundación', 'sid 1000020 / 1000021', '41 GET / 101 SYN en 10 s'],
    ], [4.6 * cm, 8 * cm, 4.4 * cm]))
    story += flujo([
        ('Espejo OVSDB de R-SW1 (ens7) → GRE key 4735 → IDS', '#F9FAFB'),
        ('Suricata 7: firmas de R3 y R2 sobre ids-gre', '#EEF4FB'),
        ('ids-agent: eve.json → POST /identity/alert', '#F9FAFB'),
        ('identity: sesión del origen por MAC (o IP)', '#F1F8F1'),
        ('Regla T2 40000 drop por in_port + MAC, TTL 300 s', '#FBEAEA'),
        ('Registro: ALERTA_IDS · BLOQUEO · MITIGACION_APLICADA', '#E7F5EC'),
    ], [(4, '3.ª alerta / 10 min', 'Cuarentena: rol 9, VLAN 900\n(solo DNS y Mesa de ayuda)', '#FFF7E6'),
        (0, 'IP ajena en T1', 'Sensor de identity:\n3 paquetes en 10 s', '#FBEAEA')],
        'Flujo de R3', 'Figura 5. Detección y mitigación de ataques encubiertos (R3).')
    story.append(PageBreak())

    story.append(P('2.7 HLD de R4: DDoS por consumo de ancho de banda (adicional)', 'h2'))
    story.append(P('Objetivo: detectar cuando un usuario (o varios a la vez) dispara el ancho de banda hacia un servidor, '
                   'identificar a las fuentes y limitarlas en el borde, sin afectar al tráfico legítimo de los demás.', 'n'))
    story += flujo([
        ('ONOS lee los contadores de R-SW1 cada 5 s (FLOW_STATS)', '#EEF4FB'),
        ('identity lee ONOS cada 2,5 s: T3 envía, T5 recibe, T4 por recurso', '#F9FAFB'),
        ('ddos.Detector: bit/s y paquetes/s; 2 muestras; envía > recibe', '#FFF7E6'),
        ('Meter propio (DROP 2 000 kbit/s) + regla T2 39000 → meter → T3', '#FBEAEA'),
        ('Registro DDOS_DETECTADO y MITIGACION_APLICADA (ms)', '#F9FAFB'),
        ('Oferta < 5 Mbit/s y < 1 000 pps durante 30 s → LIMITE_LEVANTADO', '#E7F5EC'),
    ], [(2, 'criterio A', 'Volumétrico: un usuario\n> 50 Mbit/s o > 15 000 pps', '#F9FAFB'),
        (3, 'criterio B', 'Distribuido: recurso > 80 Mbit/s;\nfuentes: aportan > 10 Mbit/s', '#F9FAFB')],
        'Flujo de R4', 'Figura 6. Detección y limitación de DDoS (R4).')
    story += lista([
        '<b>Por qué en el borde:</b> el meter descarta el exceso en el puerto de entrada de R-SW1; Core-1, DC-DIST y el '
        'servidor dejan de recibir el ataque.',
        '<b>Por qué no afecta al legítimo:</b> cada fuente tiene su propio meter atado a su MAC; el tráfico de retorno '
        '(descargas) entra por T0 61000 → T5 y nunca pasa por T2; quien descarga recibe mucho más de lo que envía y no '
        'cumple la condición de emisor.',
    ])
    story.append(P('2.8 HLD de los módulos de soporte', 'h2'))
    story.append(tabla([
        ['Módulo', 'Función', 'Interacción'],
        ['Control in-band (org.g05.inband + bootstrap)', 'Los switches llegan a ONOS por los enlaces de datos (10.100.0.0/28)',
         'Reglas LOCAL de prioridad 64500 instaladas antes de conectar; ONOS las respeta (allowExtraneousRules)'],
        ['Redundancia (g05-redundancia.py)', 'Respaldo del canal de control ante caída de enlace o de Core-1',
         'BFD 100 ms decide la vida del puerto; grupos Fast Failover conmutan sin el controlador'],
        ['Clúster (Atomix ×3 + ONOS ×2)', 'Estado replicado; cada switch tiene master y respaldo',
         'Caída de ONOS-1 + Atomix-1: ONOS-2 toma los 6 switches en ~11 s'],
        ['DHCP (Kea + dhcrelay en Core-1)', 'Una subred por rol (10.(rol×10).0.0/24)',
         'El hook avisa cada concesión; identity fija la terna puerto–MAC–IP'],
        ['DNS (zona campus.lab)', 'Nombres de los servicios de la intranet', 'Kea lo entrega por DHCP; recurso G11 permitido a todos los roles'],
        ['Servicios de recursos (svc.py + páginas)', 'Un servidor por IP de recurso; HTML para Portal, Mesa de Ayuda y Notas',
         'Banner en TCP/UDP para nc; /descarga?mb=N para R4'],
        ['Puertos de acceso (g05-puertos-acceso)', 'Levanta ens6 (IDS) y ens7 (usuarios) de R-SW1 al arrancar',
         'Antes de g05-espejo; quita PORT_DOWN en OpenFlow'],
        ['Proxy web de la demo (proxy-web.py)', 'Ver en un navegador lo que ve un usuario simulado',
         'Escucha en 127.0.0.1 de Alumno y conecta desde el namespace del usuario (setns)'],
    ], [4.4 * cm, 5.6 * cm, 7 * cm]))
    story.append(KeepTogether([P('2.9 Arranque y operación del slice', 'h2'),
                               P('Orden de arranque que deja el slice operativo sin intervención, y procedimientos ante '
                                 'las fallas que se observaron en la operación real (§4.7).', 'n')] + flujo([
        ('Switches: OVS + g05-paper-local (reglas LOCAL in-band, timer 10 s)', '#EEF4FB'),
        ('g05-redundancia-ports + g05-redundancia (BFD + Fast Failover, timer 30 s)', '#F9FAFB'),
        ('R-SW1: g05-puertos-acceso (ens6/ens7 UP) → g05-espejo (GRE al IDS)', '#FFF7E6'),
        ('Atomix ×3 → ONOS ×2 con allowExtraneousRules/Groups = true', '#EEF4FB'),
        ('identity + aaa-agent → reconcilian sesiones y reglas de R1–R4', '#F9FAFB'),
        ('reset-demo.sh: sin sesiones, bloqueos ni límites; verifica servicios', '#E7F5EC'),
    ], [(3, 'si Atomix falla', 'Recrear su estado (§4.7):\nbloquear 6653 → ONOS → netcfg', '#FBEAEA')],
        'Arranque del slice', 'Figura 7. Orden de arranque y recuperación del plano de control.')))
    story.append(PageBreak())


# ------------------------------------------------------------------ 3. LLSD
def seccion_3(story):
    story.append(P('3. Low Level Software Design', 'h1'))
    story.append(P('3.1 Pipeline OpenFlow del switch de acceso (R-SW1)', 'h2'))
    story.append(P('Todas las reglas las genera <font name="Mono">r2ctl.compile_all</font> con la aplicación '
                   '<font name="Mono">edu.pucp.r2ctl</font> y las instala identity por la API REST de ONOS. Puerto 4 = '
                   'usuarios, 1 = Core-1, 2 = Core-2, 3 = IDS.', 'n'))
    story.append(tabla([
        ['Tabla', 'Prio.', 'Match', 'Acciones', 'Requerimiento'],
        ['T0', '65000/65100', 'LLDP/BDDP/EAPOL (por puerto)', 'CONTROLLER', 'R1 (802.1X)'],
        ['T0', '64000', 'in_port 4 + MAC, UDP 68→67 (ventana DHCP)', 'push VLAN del rol → T5', 'R1/DHCP'],
        ['T0', '61000', 'in_port 1/2 (uplinks)', 'goto T5 (retorno)', 'Reenvío'],
        ['T0', '60000', 'IPv4/ARP de usuarios', 'goto T1', 'Todos'],
        ['T0', '0', 'table-miss', 'meter de muestreo + CONTROLLER', 'Control'],
        ['T1', '50000', 'in_port + MAC + IPv4 src (y ARP spa) de la sesión', 'goto T2', 'R1 anti-spoofing'],
        ['T1', '45000', 'in_port + MAC con otra IP de origen', 'drop (el contador es el sensor)', 'R3 spoofing'],
        ['T2', '40000', 'in_port + MAC del atacante', 'drop', 'R3 bloqueo'],
        ['T2', '39000', 'in_port + MAC de la fuente', 'meter N (2 000 kbit/s DROP) → T3', 'R4 límite'],
        ['T2', '1', 'cualquiera', 'goto T3', 'Paso'],
        ['T3', '35000', 'in_port + MAC de la sesión', 'push VLAN rol×100 → T4', 'R1/R2 identidad'],
        ['T4', '29950', 'VLAN + destino de un recurso denegado', 'drop', 'R2 DENY explícito'],
        ['T4', '29900/29800', 'VLAN del admin / ARP', 'goto T5', 'R2'],
        ['T4', '25000', 'VLAN + IPv4 dst del recurso (+ proto/puerto)', 'goto T5 (contador por recurso)', 'R2 permiso / R4'],
        ['T4', '23000', 'VLAN + bloque crítico (G01–G05)', 'meter 10 pps + CONTROLLER (cuenta y muestrea)', 'R2 crítico'],
        ['T4', '22000/21000', 'VLAN + bloques privados / resto (roles con Internet)', 'drop / goto T5', 'R2'],
        ['T4', '0', 'table-miss', 'drop (denegación por defecto)', 'R2'],
        ['T5', '10100', 'in_port uplink + VLAN + ETH_DST del usuario', 'pop VLAN → output 4', 'Entrega'],
        ['T5', '10050', 'broadcast por VLAN', 'pop VLAN → output 4', 'Entrega'],
        ['T5', '10000', 'in_port 4', 'output 1 (Core-1)', 'Salida'],
    ], [1.1 * cm, 2 * cm, 5.9 * cm, 4.6 * cm, 3.4 * cm]))
    story.append(P('Por usuario se instalan en promedio 7 reglas (ventana DHCP, anti-spoofing IPv4 y ARP, sensor de '
                   'spoofing, identidad, entrega y su parte del broadcast); un bloqueo de R3 o un límite de R4 suman una '
                   'regla en T2 por atacante.', 'n'))

    story.append(P('3.2 Funciones principales por módulo', 'h2'))
    story.append(tabla([
        ['Archivo', 'Función', 'Entrada → salida'],
        ['identity.py', 'on_approved / take_radius', 'APPROVED de AAA + respuesta RADIUS (≤ 30 s) → sesión {sw, puerto, mac, usuario, rol}'],
        ['identity.py', 'on_dhcp', 'Concesión de Kea → IP de la sesión (debe estar en la subred del rol)'],
        ['identity.py', 'worker / push', 'Cambios agrupados (bandera dirty) → r2ctl.reconcile'],
        ['r2ctl.py', 'compile_all(pol, topo, meters, sessions)', 'Política + sesiones → lista de reglas ONOS (JSON) por switch'],
        ['r2ctl.py', 'reconcile / diff', 'Reglas deseadas vs. instaladas → POST /flows y DELETE /flows/{dev}/{id}'],
        ['r2ctl.py', 'evaluate_access(pol, rol, recurso, proto, port)', '→ (PERMIT|DENY, motivo); denegación por defecto'],
        ['r2ctl.py', 'ids_reglas(pol)', 'Política → firmas Suricata de R2 (sid 2xxxxxx)'],
        ['identity.py', 'on_alert / do_block / vencer / do_quarantine', 'Alerta → regla T2 40000 con TTL 300 s; 3.ª alerta en 10 min → rol 9'],
        ['identity.py', 'watch_spoofing', 'Contador T1 45000 cada 2,5 s → 3 paquetes en 10 s → do_block'],
        ['ddos.py', 'Detector.actualizar(usuarios, recursos, ofrecido, limitados, ahora, entrada)', '→ acciones limitar/levantar con usuario, tasa y criterio'],
        ['identity.py', 'watch_ddos / leer_contadores / crear_meter / do_limit / lift_limit', 'Contadores de ONOS → meter + regla T2 39000; retiro tras 30 s'],
        ['g05-bloqueo.py', 'register_failed_attempt / is_locked / register_success', 'Línea de radius.log → contador por usuario; bloqueo en LDAP'],
        ['ids-agent.py', 'follow / post', 'eve.json → POST /identity/alert (HOLD 5 s por origen y firma)'],
        ['aaa-agent.py', 'send', 'Log de ONOS (AAA) → POST /identity/aaa'],
        ['g05-redundancia.py', 'plan / do_apply / do_status', 'Topología → grupos FF + reglas de control 64600/64000'],
    ], [2.6 * cm, 5.6 * cm, 8.8 * cm]))

    story.append(P('3.3 Estructuras de datos y parámetros', 'h2'))
    story.append(tabla([
        ['Elemento', 'Formato / valor', 'Dónde'],
        ['Sesión', '{switch, puerto, mac, usuario, rol, ip, desde, meter?, bloqueo?}, clave sw|puerto|mac', '/var/lib/r2/sessions.json'],
        ['Incidente', 'JSON por línea: ts ISO-8601, ev, usuario, rol, mac, src/dst, firma, accion, ms', '/var/log/g05/incidentes.jsonl'],
        ['Política', 'roles {id: nombre, permite, deniega, internet}; recursos {Gxx: prefijo, nivel, servicios}', 'politica/policy.yaml'],
        ['R1-03', 'LIMITE 5 fallos, VENTANA 900 s, DURACION 900 s', 'g05-bloqueo.py'],
        ['R3', 'BLOCK_TTL 300 s; QUARANTINE_AFTER 3 alertas/600 s; SPOOF 3 paquetes/10 s; HOLD 5 s', 'identity.py, ids-agent.py'],
        ['R4', 'USER 50 Mbit/s o 15 000 pps; SRV 80 Mbit/s o 20 000 pps; SHARE 10 Mbit/s o 2 000 pps; '
               'SOSTENER 2; ENFRIAR 30 s; ASIMETRIA 1; LIMIT 2 000 kbit/s; POLL 2,5 s', 'ddos.py, identity.py'],
        ['Control', 'flowPollFrequency 5 s; BFD 100 ms; sesión RADIUS 3 600 s', 'ONOS, g05-redundancia, FreeRADIUS'],
    ], [2.2 * cm, 10 * cm, 4.8 * cm]))
    story.append(PageBreak())

    story.append(P('3.4 APIs', 'h2'))
    story.append(P('<b>API REST de identity</b> (HTTP/JSON en ONOS-1:5001). Cada origen solo puede llamar lo suyo; la '
                   'administración solo desde 127.0.0.1.', 'n'))
    story.append(tabla([
        ['Método y ruta', 'Origen permitido', 'Cuerpo / respuesta'],
        ['POST /identity/sessions', 'FreeRADIUS 192.168.0.19', '{"usuario":"alu01","vlan":200} → 200 {"ok":true}'],
        ['POST /identity/cuenta', 'FreeRADIUS (g05-bloqueo)', '{"ev":"fallo|bloqueo|desbloqueo","usuario":…,"fallos":…,"limite":5}'],
        ['POST /identity/aaa', 'ONOS-1/ONOS-2 (aaa-agent)', '{"ev":"APPROVED|DENIED|FAILURE|IDLE…","dev":"of:…06","port":4}'],
        ['POST /identity/dhcp', 'Kea 192.168.0.20', '{"ev":"add|del","mac":…,"ip":"10.20.0.150"}'],
        ['POST /identity/alert', 'IDS 192.168.0.22', '{"sid":1000001,"firma":…,"src_ip":…,"src_mac":…,"dest_ip":…,"dest_port":…,"proto":…,"ts":…}'],
        ['GET /identity/sessions', 'local', 'Lista de sesiones activas'],
        ['DELETE /identity/sessions/&lt;mac&gt;', 'local', 'Cierra la sesión y retira sus reglas'],
        ['POST|DELETE /identity/block/&lt;mac&gt;', 'local', 'Bloqueo manual de R3 / levantar'],
        ['POST|DELETE /identity/limit/&lt;mac&gt;', 'local', 'Límite manual de R4 / levantar'],
        ['GET|POST|DELETE /identity/quarantine/&lt;mac&gt;', 'local', 'Cuarentena (rol 9)'],
        ['GET /identity/incidents?desde=&lt;epoch&gt;', 'local', 'Registro de seguridad persistente'],
        ['GET /identity/accesos · /intentos · /trafico · /blocks · /sync', 'local', 'Accesos R2, intentos, tasas de R4 en vivo, bloqueos, sincronía con AAA'],
    ], [5.6 * cm, 3.8 * cm, 7.6 * cm]))
    story.append(Spacer(1, 6))
    story.append(P('<b>API REST de ONOS usada</b> (ONOS-1:8181, autenticación básica leída de ~/.netrc).', 'n'))
    story.append(tabla([
        ['Llamada', 'Quién', 'Efecto en la red'],
        ['GET /onos/v1/flows/application/edu.pucp.r2ctl', 'identity (cada 2,5 s), r2ctl', 'Lee reglas y contadores (R3 spoofing, R4)'],
        ['POST /onos/v1/flows?appId=edu.pucp.r2ctl', 'r2ctl.reconcile', 'ONOS → FLOW_MOD ADD por el canal in-band'],
        ['DELETE /onos/v1/flows/{deviceId}/{flowId}', 'r2ctl.reconcile', 'FLOW_MOD DELETE'],
        ['POST /onos/v1/meters/{deviceId}', 'identity.crear_meter, r2ctl.ensure_meters', 'METER_MOD ADD (KB_PER_SEC, banda DROP)'],
        ['DELETE /onos/v1/meters/{deviceId}/{meterId}', 'identity.lift_limit', 'METER_MOD DELETE'],
        ['GET /onos/aaa/app/users', 'identity.sync_with_aaa', 'Estado de los supplicants por puerto'],
        ['GET /onos/v1/cluster · /devices', 'Verificación', 'Nodos READY y switches conectados'],
    ], [6.2 * cm, 4.6 * cm, 6.2 * cm]))
    story.append(Spacer(1, 6))
    story.append(P('<b>Otras interfaces:</b> RADIUS (AAA de ONOS ↔ FreeRADIUS, UDP 1812; atributos Tunnel-Type = VLAN, '
                   'Tunnel-Medium-Type = 802, Tunnel-Private-Group-Id = rol×100); LDAP (FreeRADIUS ↔ OpenLDAP, grupos '
                   'net-*, ppolicy); OpenFlow 1.3 (ONOS ↔ switches, TCP 6653 in-band); OVSDB (espejo de R-SW1); eve.json '
                   '(Suricata → ids-agent); hook run_script de Kea (leases4_committed / lease4_release).', 'n'))
    story.append(PageBreak())

    story.append(P('3.5 Análisis cuantitativo', 'h2'))
    story.append(P('3.5.1 R1: latencia, capacidad y roles', 'h3'))
    story += lista([
        '<b>Latencia:</b> T<sub>acceso</sub> = T<sub>EAP-TLS</sub> + T<sub>reglas</sub> + T<sub>DHCP</sub>. Medido: '
        'EAP-TLS 82 ms (mediana, p95 131 ms) y primer acceso 22 ms tras la IP; las reglas ya están instaladas al aprobar. '
        'El total (9,0 s) lo dominan la espera inicial del supplicant (~2 s) y la detección de IP duplicada de dhcpcd '
        '(RFC 5227, ~5 s); con --noarp baja a 2,0 s.',
        '<b>Capacidad:</b> ~33 autenticaciones EAP-TLS completas/s (≈ 120 000/h) con FreeRADIUS al 18 % de 1 vCPU; el '
        'límite de la prueba fue el generador en la misma VM. Un campus de 5 000 usuarios que se conectan en 10 min '
        'necesita ~8,3 auth/s: margen de 4×.',
        '<b>Roles:</b> agregar un rol = un grupo LDAP, una rama del post-auth, una subred en Kea y su entrada en '
        'policy.yaml. Las reglas de política crecen con roles × recursos (58 hoy para 6 roles y 12 recursos), no con usuarios.',
    ])
    story.append(P('3.5.2 R2: reglas, nodos, sesiones y tasa de sesiones', 'h3'))
    story += lista([
        '<b>Reglas por switch de acceso:</b> N<sub>reglas</sub> = 72 + 7·N<sub>usuarios</sub> (medido: 92, 453, 803 y '
        '1 503 entradas con 0, 50, 100 y 200 sesiones). En hardware con 8 000 entradas de TCAM cabe ~1 000 usuarios por switch.',
        '<b>Nodos:</b> la política (58 reglas) se repite por switch de acceso y cada usuario solo agrega reglas en su '
        'propio switch: el costo total es lineal en switches + usuarios, sin término cruzado.',
        '<b>Recursos críticos:</b> cada recurso suma ~1 regla T4 por rol que lo permite; el bloque crítico se protege con '
        'una sola regla de descarte (23000) más un meter de muestreo de 10 pps hacia el controlador.',
        '<b>Tasa de sesiones:</b> el alta tarda 578 ms con 0 activas y 1 325 ms con 200 (reconciliación O(sesiones)); '
        'las ráfagas se agrupan en una pasada: 54 sesiones/s (0 activas) y 30 sesiones/s (200 activas). CPU de OVS ≈ 1 %.',
    ])
    story.append(P('3.5.3 R3: tiempos y capacidad', 'h3'))
    story += lista([
        '<b>Tiempo de detección</b> = tiempo de la firma en reunir su umbral (10–40 eventos) + reenvío del agente '
        '(26–109 ms). <b>Tiempo de mitigación</b> = alerta → regla T2 aceptada por ONOS: ~140 ms. Medido de punta a '
        'punta: 0,3–1,1 s con firmas del IDS; 4,7 s para el spoofing interno, que depende del sondeo de ONOS (5 s).',
        '<b>Capacidad del IDS:</b> CPU ≈ 1 % + 2,4 % por cada 100 sesiones maliciosas/s; 400 sesiones/s (~4 000 pps) '
        'usan 10,5 % de 2 vCPU sin pérdidas; por extrapolación lineal, ~3 800 sesiones/s por VM antes de saturar.',
        '<b>Tráfico y nodos:</b> el espejo copia el puerto de usuarios; con más switches de acceso se agrega un espejo '
        'por switch y hilos de AF_PACKET (cluster_flow). La mitigación cuesta 1 regla por atacante.',
    ])
    story.append(P('3.5.4 R4: tiempos, eficacia y escalabilidad', 'h3'))
    story += lista([
        '<b>Tiempo de detección:</b> T<sub>det</sub> ≤ T<sub>ONOS</sub>·(SOSTENER + 1) + T<sub>poll</sub> = 5·3 + 2,5 '
        '= 17,5 s en el peor caso; ≥ 5·SOSTENER = 10 s en el mejor. Medido: 11,3–13,8 s. Con flowPollFrequency = 2 s '
        'bajaría a ~5–7 s.',
        '<b>Tiempo de mitigación:</b> meter + regla por REST → METER_MOD + FLOW_MOD: 137–203 ms medidos.',
        '<b>Eficacia:</b> la víctima pasa de 74,8 a 2,0 Mbit/s (−97 %) con una fuente y de 124,7 a 6,0 Mbit/s '
        '(3 × 2) con tres. El testigo legítimo no se limita (921–1 133 Mbit/s durante el ataque).',
        '<b>Retiro:</b> T<sub>lift</sub> = ENFRIAR (30 s) + hasta 2 ciclos de ONOS ≈ 40 s; medido 40,8–41,5 s.',
        '<b>Escalabilidad:</b> el detector procesa O(usuarios + recursos) contadores por lectura (una sola llamada REST); '
        'cada fuente limitada cuesta 1 meter + 1 regla. OVS admite miles de meters, y la tasa total de la intranet no '
        'afecta al detector porque lee contadores, no paquetes.',
    ])
    story.append(P('3.5.5 Plano de control y costo', 'h3'))
    story += lista([
        '<b>Falla de enlace o de Core-1:</b> BFD detecta en &lt; 0,5 s y Fast Failover conmuta en el switch; ninguna sesión '
        'OpenFlow se corta (5/5 pruebas). <b>Caída de ONOS-1 + Atomix-1:</b> ONOS-2 es master de 6/6 switches a los 11 s.',
        '<b>Costo:</b> todo es software libre (ONOS, OVS, FreeRADIUS, OpenLDAP, Kea, Suricata) sobre VMs de 1–2 vCPU; '
        'no se requieren appliances. Recursos medidos: ONOS 888 MB y 2,6–3,6 % de CPU; OVS 50 MB y 1 % de CPU.',
    ])
    story.append(PageBreak())
    story.append(P('3.5.6 Ocupación de tablas: acceso frente a núcleo, y aplicaciones de ONOS', 'h3'))
    story.append(P('Medido el 11/12/2026 con 4 sesiones activas (alu01 y 3 invitados) contando las entradas de '
                   '<font name="Mono">ovs-ofctl dump-flows</font> por cookie, y por appId en la REST de ONOS (Anexo B).', 'n'))
    story.append(tabla([
        ['Switch', 'Papel', 'Entradas', 'Tablas', 'Origen de las entradas', 'Crece con'],
        ['R-SW1', 'Acceso (usuarios)', '125', 'T0–T5', '105 r2ctl/identity (R1–R4) · 12 redundancia · 4 in-band · '
         '4 ONOS core · 2 meters', 'usuarios del switch'],
        ['Core-1', 'Núcleo + router', '112', 'T0', '68 redundancia · 27 servicios (VLAN) · 10 in-band · 7 ONOS core · '
         '4 grupos FF', 'enlaces y segmentos'],
        ['Core-2', 'Núcleo', '76', 'T0', '68 redundancia · 4 in-band · 4 ONOS core · 4 grupos FF', 'enlaces'],
        ['R-SW2', 'Acceso (sin usuarios)', '48', 'T0', '40 redundancia · 4 in-band · 4 ONOS core · 2 grupos FF', 'enlaces'],
    ], [1.6 * cm, 2.6 * cm, 1.8 * cm, 1.3 * cm, 7.1 * cm, 2.6 * cm]))
    story.append(Spacer(1, 4))
    story.append(tabla([
        ['Aplicación de ONOS', 'Entradas que instala', 'Efecto en la escalabilidad'],
        ['edu.pucp.r2ctl (identity por REST)', '72 + ~7 por usuario, solo en su switch de acceso',
         'Tabla del switch y almacén distribuido de ONOS crecen con los usuarios; el sondeo de estadísticas (5 s) también'],
        ['lldpprovider', '1–2 por switch (LLDP/BDDP → controlador)', 'Crece con los enlaces, no con los usuarios'],
        ['hostprovider', '1–4 por switch (ARP → controlador)', 'Crece con los hosts; riesgo ante tormentas de ARP'],
        ['org.opencord.aaa + sadis', '1 por switch (EAPOL → controlador)', 'Crece con la tasa de logins; un supplicant por puerto'],
        ['org.g05.inband, openflow, drivers, gui', '0', 'In-band y redundancia son locales (allowExtraneousRules): ONOS no '
         'las almacena ni sincroniza'],
    ], [4.4 * cm, 5 * cm, 7.6 * cm]))
    story += lista([
        '<b>La política por usuario vive solo en el borde.</b> El núcleo usa una tabla y no tiene ninguna entrada por '
        'usuario: 1 000 usuarios más en R-SW1 no cambian Core-1 ni Core-2. Un acceso prohibido, un spoofing o un ataque '
        'se descarta en el primer switch, antes de consumir el núcleo.',
        '<b>Sin forwarding reactivo ni intents</b> (fwd desactivada, 0 intents): ningún flujo de datos genera packet-in. La '
        'carga del controlador escala con los logins y las sesiones, no con el tráfico.',
        '<b>Límites reales del plano de control:</b> la app AAA (un supplicant autenticado por puerto, verificado en §4.7) y '
        'el sondeo de estadísticas, que fija el tiempo de detección de R4 (~12–14 s) y crece con el número de reglas.',
    ])
    story.append(PageBreak())


# ------------------------------------------------------------------ 4. pruebas
FICHAS_R4 = [
    ('4.1.1', 'R4-01', 'Detección de una fuente volumétrica sin falsos positivos', 'Unitaria · normal / límite',
     'Verificar que un usuario que envía sobre 50 Mbit/s o 15 000 pps durante 2 muestras se identifica como fuente, y que '
     'el tráfico normal, un pico aislado o una descarga de 1,3 Gbit/s no disparan.',
     'ddos.Detector con los umbrales por defecto; contadores sintéticos con el formato de ONOS (bytes, paquetes, t).',
     '1. Tráfico normal.<br/>2. Un pico de una muestra.<br/>3. Descarga legítima (recibe 40× lo que envía).<br/>4. 80 '
     'Mbit/s sostenidos.<br/>5. Paquetes pequeños sobre 15 000 pps.',
     'Solo los casos 4 y 5 producen la acción «limitar» con el usuario y el criterio; 1–3 no producen acciones.',
     ['test_trafico_normal_no_dispara', 'test_un_pico_aislado_no_dispara', 'test_descarga_legitima_a_toda_velocidad_no_es_fuente',
      'test_fuente_volumetrica_por_bps', 'test_fuente_volumetrica_por_pps_con_paquetes_pequenos'],
     'pytest -v (test_ddos.py); en el slice, prueba-r4.sh (§4.5).',
     'La condición de emisor (envía más de lo que recibe) es la que evita limitar descargas legítimas.'),
    ('4.1.2', 'R4-02', 'Ataque distribuido: identificación de todas las fuentes', 'Unitaria · normal',
     'Comprobar que si un recurso recibe más de 80 Mbit/s se limitan solo los usuarios que aportan más de 10 Mbit/s, '
     'aunque ninguno supere el umbral individual.',
     'Tres fuentes de ~43 Mbit/s hacia G12 y un usuario con tráfico bajo.',
     '1. Entregar dos muestras con los contadores del recurso y de los usuarios.',
     'Acciones «limitar» para las 3 fuentes con criterio «distribuido contra G12»; el usuario de tráfico bajo no se toca.',
     ['test_ataque_distribuido_identifica_a_los_que_aportan'],
     'pytest -v; en el slice 3/3 fuentes en 13,8 s.', 'Criterio R4: identificación correcta de la fuente.'),
    ('4.2.1', 'R4-03', 'Regla de límite con meter que conserva la política', 'Unitaria · normal',
     'Verificar que la regla de R4 pasa por el meter y sigue a T3, de modo que la política de R2 se mantiene, y que un '
     'bloqueo de R3 tiene prioridad sobre el límite.',
     'r2ctl con policy.yaml; sesión de alu01 con meter asignado.',
     '1. Compilar T2.<br/>2. Simular un paquete de la fuente.<br/>3. Bloquear además por R3.',
     'Regla T2 39000 in_port + MAC → METER N → goto T3; el paquete sigue T3/T4 con su VLAN; con bloqueo R3 gana el drop 40000.',
     ['test_regla_de_limite_pasa_por_el_meter_y_conserva_la_politica', 'test_bloqueo_de_r3_gana_al_limite_de_r4'],
     'pytest -v; regla real en R-SW1 (Anexo B).', 'Criterio R4: mitigación sin afectar tráfico inocuo.'),
    ('4.2.2', 'R4-04', 'Retiro del límite y robustez de la lectura', 'Unitaria · límite',
     'Comprobar que el límite se levanta tras 30 s de oferta baja (y no antes), que sin muestra nueva de ONOS no se '
     'decide nada y que un contador reiniciado no produce tasas negativas.',
     'Detector con ENFRIAR = 30 s; respuestas de ONOS reales guardadas como JSON.',
     '1. Oferta baja durante 29 s y 31 s.<br/>2. Repetir una muestra con el mismo t.<br/>3. Contador menor al anterior.<br/>4. '
     'Leer contadores de una respuesta de ONOS.',
     'Levanta a los 31 s, no a los 29 s; sin cambios con muestras repetidas; tasa 0 al reiniciar; T2/T3/T4/T5 leídos por MAC y recurso.',
     ['test_se_levanta_tras_enfriar_y_no_antes', 'test_sin_muestra_nueva_de_onos_no_cambia_nada',
      'test_contador_reiniciado_no_da_tasa_negativa', 'test_lectura_de_contadores_de_onos'],
     'pytest -v; en el slice, límite retirado a los 40,8 s.', 'Criterio R4: recuperación automática.'),
]


def seccion_4(story):
    story.append(P('4. Plan de pruebas y resultados', 'h1'))
    story.append(P('4.1 Estructura del plan', 'h2'))
    story.append(P(f'Resultado global de las pruebas unitarias (pytest -v en el slice): <b>{gi.resumen_pytest()}</b>.', 'n'))
    story.append(tabla([
        ['Nivel', 'Qué valida', 'Herramienta / script', 'Resultado'],
        ['Unitarias (módulo aislado)', 'Funciones de R1–R4, redundancia e identity, con FreeRADIUS y Suricata reales donde aplica',
         'pytest (pruebas/unitarias, 126 casos)', '126/126 PASS'],
        ['Funcionales R1', 'Accesos inválidos, latencia y autenticaciones/s con 802.1X real', 'prueba-r1.sh', '21/21 bloqueados'],
        ['Funcionales R2', 'Matriz rol × recurso con 802.1X real y trazabilidad', 'r2ctl verify, prueba-r2-trazabilidad.sh', '216/216; 53/53 registrados'],
        ['Escala R2', 'Reglas, CPU/RAM y tiempo de alta con 0–200 sesiones', 'prueba-r2-escala.sh', 'Lineal, 30–54 sesiones/s'],
        ['Funcionales R3', '8 ataques encubiertos con testigo legítimo', 'prueba-r3.sh, incidentes.sh', '8/8, 0 falsos'],
        ['Carga R3', 'Sesiones maliciosas/s sin degradación', 'carga-ids.sh', '400/s sin pérdidas'],
        ['Funcionales R4', 'DDoS de una fuente y distribuido con testigo', 'prueba-r4.sh', '2/2, 3/3 fuentes, 0 falsos'],
        ['Falla', 'Caída de enlaces, de Core-1 y del dominio DF1', 'prueba-fallas.sh, prueba-caida-df1.sh', '5/5 sin corte; 6/6 en 11 s'],
        ['Demostración R2', 'Misma URL desde dos roles (docente y alumno), en terminal y en navegador',
         'curl en namespaces, proxy-web.py', 'doc01 sí, alu01 no'],
        ['Re-ejecución R3/R4', 'Las dos suites tras recrear Atomix (11/12/2026)', 'prueba-r3.sh, prueba-r4.sh', '8/8; 2/2, 0 falsos'],
        ['Operación', 'Reinicio del VNRT, Atomix dañado, registro cortado, dos supplicants', '§4.7', '4 fallas resueltas'],
    ], [3.2 * cm, 6.4 * cm, 4.4 * cm, 3 * cm]))
    story.append(PageBreak())
    gi.seccion_6(story)
    sin_salto(story)
    story.append(P('Fichas de R4 (DDoS)', 'h3'))
    for f in FICHAS_R4:
        story.append(gi.ficha(f))
    story.append(PageBreak())

    story.append(P('4.3 Resultados de R1 en el slice', 'h2'))
    story.append(P('Accesos inválidos (prueba-r1.sh invalidos 3)', 'h3'))
    story.append(tabla([
        ['Intento', 'Veces', 'Bloqueado', 'Motivo registrado'],
        ['Usuario válido sin grupo de red (sing01)', '3', '3/3', 'usuario sin grupo de red'],
        ['Usuario inexistente en LDAP', '3', '3/3', 'usuario inexistente en LDAP'],
        ['Certificado caducado', '3', '3/3', 'certificate has expired'],
        ['Certificado revocado (CRL)', '3', '3/3', 'certificate revoked'],
        ['Certificado de una CA ajena', '3', '3/3', 'unable to get local issuer certificate'],
        ['Suplantación: admin01 con el certificado de alu01', '3', '3/3', 'CN distinto de la identidad'],
        ['Sin 802.1X, solo DHCP', '1', '1/1', 'sin sesión: no obtiene IP ni acceso'],
        ['IP estática sin autenticar', '1', '1/1', 'sin reglas para esa MAC'],
        ['IP de un alumno usada desde otro equipo', '1', '1/1', 'T1 anti-spoofing (MAC + IP + puerto)'],
        ['<b>Total</b>', '<b>21</b>', '<b>21/21 (100 %)</b>', 'alu01 legítimo mantiene 3/3 recursos'],
    ], [6.4 * cm, 1.4 * cm, 2.6 * cm, 6.6 * cm]))
    story.append(P('Latencia (prueba-r1.sh latencia 12) y capacidad (prueba-r1.sh carga)', 'h3'))
    story.append(tabla([
        ['Tramo', 'Mediana', 'p95'],
        ['Arranque del supplicant → EAP-Success', '2 106 ms', '2 154 ms'],
        ['Intercambio EAP-TLS', '82 ms', '131 ms'],
        ['DHCP (DISCOVER → IP)', '6 824 ms', '10 794 ms'],
        ['IP → primer acceso permitido', '22 ms', '24 ms'],
        ['Total', '9 024 ms', '12 993 ms'],
    ], [8 * cm, 4 * cm, 4 * cm]))
    story.append(Spacer(1, 4))
    story.append(tabla([
        ['En paralelo', 'Autenticaciones', 'Fallos', 'Auth/s', 'CPU FreeRADIUS'],
        ['1', '40', '0', '31,5', '17 %'], ['2', '40', '0', '33,2', '17 %'], ['4', '40', '0', '33,0', '18 %'],
        ['8', '80', '0', '34,1', '19 %'], ['16', '160', '0', '33,3', '18 %'],
    ], [3 * cm, 3.4 * cm, 2.4 * cm, 2.8 * cm, 3.4 * cm]))
    story.append(P('4.4 Resultados de R2 en el slice', 'h2'))
    story.append(tabla([
        ['Métrica (r2ctl verify --roles all y prueba-r2-trazabilidad.sh)', 'Resultado'],
        ['Matriz rol × recurso con 802.1X real', '216 pruebas, 0 discrepancias'],
        ['Accesos no autorizados bloqueados', '142/142 (100 %)'],
        ['Pares denegados registrados con su usuario', '53/53 (100 %)'],
        ['Registros falsos sobre accesos permitidos', '0'],
    ], [11 * cm, 6 * cm]))
    story.append(Spacer(1, 4))
    story.append(tabla([
        ['Prueba (prueba-r2-escala.sh)', 'Con 0 activas', 'Con 200 activas'],
        ['Alta de una sesión hasta tener sus reglas en OVS (mediana de 10)', '578 ms', '1 325 ms'],
        ['Ráfaga de 50 sesiones nuevas', '927 ms (54 sesiones/s)', '1 655 ms (30 sesiones/s)'],
    ], [9 * cm, 4 * cm, 4 * cm]))
    story.append(P('Demostración por rol: la misma URL, distinto resultado (11/12/2026)', 'h3'))
    story.append(P('Cada usuario se autentica por 802.1X en su namespace de la VM Alumno y pide la misma página. En el '
                   'navegador, pruebas/proxy-web.py abre las conexiones desde el namespace del usuario, de modo que pasan '
                   'por las mismas reglas de R1/R2 que cualquier otro tráfico suyo.', 'n'))
    story.append(tabla([
        ['Petición', 'alu01 (alumno, 10.20.0.105)', 'doc01 (docente, 10.30.0.107)'],
        ['http://10.100.0.130:443/ (Notas, G06)', 'Sin respuesta: descartado en T4 de R-SW1',
         'Página «Registro de notas · Acceso solo docentes»'],
        ['http://10.100.1.10/ (Portal, G10)', 'Página del Portal', 'Página del Portal'],
        ['http://10.100.1.150/ (Mesa de Ayuda, G12)', 'Página de Mesa de Ayuda', 'Página de Mesa de Ayuda'],
        ['http://10.100.0.130/ (Notas por tcp/80)', 'Sin respuesta', 'Sin respuesta: G06 solo permite tcp/443'],
    ], [5.2 * cm, 5.6 * cm, 6.2 * cm]))
    story.append(PageBreak())
    gi.seccion_7(story)
    sin_salto(story)
    story.append(P('Re-ejecución de R3 y R4 tras recrear Atomix (11/12/2026)', 'h3'))
    story.append(P('Las dos suites se volvieron a correr sin cambios en el slice recuperado (§4.7); la salida completa está '
                   'en el Anexo B.', 'n'))
    story.append(tabla([
        ['R3 (prueba-r3.sh)', 'Atacante bloqueado a los', 'R3 (prueba-r3.sh)', 'Atacante bloqueado a los'],
        ['Escaneo de puertos (nmap SYN)', '1,3 s', 'Spoofing interno (misma subred)', '2,4 s'],
        ['Barrido ICMP', '1,1 s', 'Inyección SQL', '0,3 s'],
        ['Escaneo de red (nmap -sn -PS80)', '0,8 s', 'Path traversal', '0,3 s'],
        ['Spoofing externo', '0,5 s', 'Bot: 60 requests HTTP', '0,9 s'],
    ], [5 * cm, 3.5 * cm, 5 * cm, 3.5 * cm]))
    story.append(Spacer(1, 4))
    story.append(tabla([
        ['R4 (prueba-r4.sh)', 'Una fuente (alu01)', 'Distribuido (alu01 + 2 invitados)'],
        ['Falsos positivos con 60 s de descargas a toda velocidad', '0', '0'],
        ['Recibe la víctima con el ataque', '77,2 Mbit/s · 7 697 pps', '125,3 Mbit/s · 12 493 pps'],
        ['Fuentes identificadas / tiempo', '1/1 · 12,6 s', '3/3 · 13,7 s'],
        ['Mitigación (MITIGACION_APLICADA)', '115 ms', '116–170 ms'],
        ['Recibe la víctima con el límite', '2,0 Mbit/s', '5,5 Mbit/s'],
        ['Testigo legítimo durante el ataque', '1 092 Mbit/s, sin limitar', '1 061 Mbit/s, sin limitar'],
        ['Retiro del límite tras el ataque', '39,3 s', '38,1 s'],
    ], [6.6 * cm, 4.6 * cm, 5.8 * cm]))
    story.append(P('En el escenario distribuido la sesión de alu01 venció durante la inundación (LIMITE_LEVANTADO con causa '
                   '«sin sesión»); sin sesión, T0 descarta todo su tráfico, por lo que la víctima siguió protegida.', 'n'))
    story.append(P('4.6 Pruebas de falla del plano de control', 'h2'))
    story.append(tabla([
        ['Prueba (prueba-fallas.sh)', 'Resultado', 'Respaldo usado'],
        ['T1 · cae Core-1 ↔ R-SW1', 'Ninguna sesión OpenFlow se corta', 'R-SW1 sube por Core-2'],
        ['T2 · cae Core-1 ↔ DC-DIST', 'Ninguna sesión se corta', 'Core-1 sale por el enlace inter-core'],
        ['T3 · cae Core-2 ↔ DC-DIST', 'Ninguna sesión se corta', 'DC-DIST alcanza Core-2 vía Core-1'],
        ['T4 · cae Core-1 completo', 'Los otros 5 switches siguen conectados', 'Las hojas suben por Core-2'],
        ['T5 · cae Core-1 ↔ Core-2', 'Core-2 mantiene ONOS-1 y ONOS-2', 'R-SW2 entrega a Core-2 por su enlace directo'],
        ['DF1 · se detienen ONOS-1 y Atomix-1 (prueba-caida-df1.sh)', 'ONOS-2 master de 2/6 a los 8 s y 6/6 a los 11 s', 'Atomix sigue con 2 de 3 votos'],
    ], [5.6 * cm, 5.6 * cm, 5.8 * cm]))
    story.append(P('4.7 Pruebas de operación: fallas reales y su corrección (11/12/2026)', 'h2'))
    story.append(P('Tras un reinicio completo del VNRT el slice no volvió solo. Cada falla se diagnosticó con evidencia, se '
                   'corrigió en el código o en el procedimiento y se volvió a probar.', 'n'))
    story.append(tabla([
        ['Síntoma', 'Causa encontrada', 'Corrección', 'Verificación'],
        ['ONOS sin clúster utilizable; elecciones de líder fallan sin parar',
         'Estado de Atomix dañado («Class is not registered: Leadership» en la partición del sistema)',
         'Recrear el estado de los 3 Atomix; antes de arrancar ONOS bloquear el 6653 y restaurar netcfg y '
         'allowExtraneousRules/Groups para que no borre las reglas in-band',
         '2 nodos READY, 6/6 switches, 18 enlaces, 0 errores de Atomix'],
        ['Ningún login 802.1X responde (EAPOL con 0 paquetes)',
         'ens7 (usuarios) y ens6 (IDS) de R-SW1 quedan DOWN tras el reinicio; g05-redundancia solo levanta el fabric',
         'Nuevo servicio g05-puertos-acceso (Linux UP + quitar PORT_DOWN en OpenFlow), antes de g05-espejo',
         'Puerto bajado a mano vuelve a UP; alu01 EAP-Success, IP 10.20.0.105'],
        ['GET /identity/incidents falla; prueba-r4.sh se cae',
         'Dos líneas del 24/11 a medio escribir en incidentes.jsonl (append cortado por un apagado)',
         'leer_incidentes omite líneas inválidas; el registro no se modifica',
         'Prueba unitaria nueva (126/126); prueba-r4.sh completa'],
        ['Demostración de R4 sin detección',
         'Un segundo login 802.1X (adm01) en el mismo puerto: la app AAA mantiene un supplicant por puerto y las '
         'sesiones de alu01 y adm01 se expulsaban cada ~30 s',
         'Cerrar el login ajeno; en la demo, un solo usuario 802.1X por puerto (el resto como invitados)',
         'alu01 estable; ataque detectado y mitigado en 144 ms'],
    ], [3.4 * cm, 4.6 * cm, 5 * cm, 4 * cm]))
    story.append(PageBreak())


# ------------------------------------------------------------------ 5. código
def seccion_5(story):
    story.append(P('5. Código de la versión final del prototipo', 'h1'))
    story.append(P(f'Repositorio: <link href="{REPO}"><font color="#1F3A5F"><b>{REPO}</b></font></link> '
                   f'(versión entregada: commit <font name="Mono">{commit()}</font>). El archivo <b>README.md</b> de la raíz '
                   'explica la arquitectura, los requisitos, la instalación, la verificación, las pruebas y los resultados.', 'n'))
    story.append(tabla([
        ['Carpeta', 'Contenido'],
        ['politica/', 'identity.py (servicio central, REST :5001), r2ctl.py (compilador de política), ddos.py (R4), '
                      'aaa-agent.py, policy.yaml, topology.yaml, instalar-identity.sh'],
        ['infraestructura/', 'Playbooks de Ansible (onos, cluster, redundancia, servicios, dhcp), bootstrap in-band, '
                             'app org.g05.inband, g05-redundancia.py, R1 (r1-identidad.sh, g05-bloqueo.py), IDS (ids-setup.sh, '
                             'g05.rules, ids-agent.py, g05-espejo.sh), Core-1 (nftables, g05-servicios.py), servicios de '
                             'recursos (svc.py, paginas/*.html), g05-puertos-acceso (.sh y .service)'],
        ['pruebas/', 'Pruebas funcionales, de carga y de falla (prueba-r1/r2/r3/r4, escala, carga-ids, fallas, caída DF1, '
                     'reset-demo.sh, incidentes.sh), proxy-web.py (navegador como un usuario) y pruebas/unitarias (pytest)'],
        ['documentacion/', 'Este reporte (generar_reporte_final.py), informes del Lab 7, guion de la sustentación y evidencias'],
    ], [3.2 * cm, 13.8 * cm]))
    story.append(P('Instalación y ejecución (resumen del README)', 'h2'))
    story.append(gi.codigo(
        '# 1) En el Gateway del slice, carpeta infraestructura/ (contraseñas interactivas, no se guardan)\n'
        'bash iniciar-onos.sh Articulo                     # controlador + bootstrap in-band\n'
        'ansible-playbook -i inventario.yml redundancia.yml -k -K\n'
        'ansible-playbook -i inventario.yml -i inventario-servidores.yml servicios.yml -k -K\n'
        'ansible-playbook -i inventario.yml -i inventario-cluster.yml cluster.yml -k -K\n'
        '# 2) En la VM ldap-radius: OpenLDAP + FreeRADIUS EAP-TLS + g05-bloqueo (R1)\n'
        'sudo bash r1-identidad.sh\n'
        '# 3) En la VM IDS: túnel GRE, Suricata 7 y ids-agent (R3)\n'
        'sudo bash ids-setup.sh\n'
        '# 4) Desde el Mac, carpeta politica/: identity (ONOS-1) y aaa-agent (ONOS-1 y ONOS-2)\n'
        'bash instalar-identity.sh\n'
        '# 5) Pruebas (desde el Mac, raíz del repo)\n'
        'python3 -m pytest pruebas/unitarias -v\n'
        'bash pruebas/prueba-r1.sh invalidos 3 ; bash pruebas/prueba-r3.sh ; bash pruebas/prueba-r4.sh\n'
        'bash pruebas/reset-demo.sh                        # estado limpio del slice para la demo'))
    story += lista([
        '<b>Requisitos:</b> Ubuntu 24.04, Open vSwitch 3.3, Docker con onosproject/onos:2.7.0, Atomix 3.1.5, FreeRADIUS '
        '3.2, OpenLDAP 2.6, Kea, Suricata 7, Python 3 con pyyaml; ansible-core en el Gateway.',
        '<b>Seguridad del repositorio:</b> no se versionan contraseñas, secretos RADIUS, claves ni certificados; Ansible '
        'los genera en credentials/, excluida por .gitignore.',
    ])
    story.append(P('Guion de la demostración en vivo (resumen del README)', 'h2'))
    story.append(tabla([
        ['Req.', 'Dónde', 'Qué se muestra'],
        ['R1', 'Alumno: sudo g05-r1 login u-alu alu01; dhcp', 'EAP-Success, IP de la subred del rol, sesión VINCULADO en identity; '
         'certificado revocado o cuenta con 5 fallos rechazados'],
        ['R2', 'Alumno: curl a http://10.100.0.130:443/ desde u-alu y u-doc; o proxy-web.py en el navegador',
         'La misma URL: doc01 ve «Registro de notas», alu01 no obtiene respuesta; ambos ven Portal y Mesa de Ayuda'],
        ['R3', 'Alumno: nmap / hping3 / curl malicioso desde u-alu; ONOS-1: incidentes.sh',
         'Alerta del IDS → bloqueo T2 en &lt; 1 s; el testigo sigue con servicio'],
        ['R4', 'Alumno: hping3 -A -d 1200 -i u100 a 10.100.1.150; ONOS-1: tail de incidentes.jsonl; Recursos: rx de ens4',
         'DDOS_DETECTADO ~12 s, MITIGACION_APLICADA ~130 ms; la víctima baja a 2 Mbit/s; el testigo descarga a ~1 Gbit/s'],
        ['Cierre', 'Mac: bash pruebas/reset-demo.sh', 'Sin sesiones, bloqueos ni límites; clúster READY y 6/6 switches'],
    ], [1.4 * cm, 7.2 * cm, 8.4 * cm]))
    story.append(P('Durante la demostración de R4 solo debe haber un usuario 802.1X en el puerto de R-SW1 (la app AAA '
                   'atiende un supplicant por puerto); el testigo y los bots entran como invitados.', 'n'))
    story.append(PageBreak())


def _insertar_antes(story, parte, titulo, nuevos):
    """Inserta `nuevos` en `parte` antes del encabezado cuyo texto es `titulo` y lo agrega a `story`."""
    i = next((k for k, x in enumerate(parte) if getattr(x, 'text', None) == titulo), len(parte))
    story += parte[:i] + nuevos + parte[i:]


def seccion_6(story):
    parte = []
    gi.seccion_8_9(parte)
    _insertar_antes(story, parte, 'Repositorio', lista([
        '<b>La operación también es parte del diseño.</b> El 11/12/2026 un reinicio del VNRT dejó el estado de Atomix '
        'dañado, los puertos de acceso abajo y una línea cortada en el registro de incidentes. Las tres fallas quedaron '
        'corregidas en el código o en un procedimiento documentado (§4.7), y R1–R4 se volvieron a verificar de punta a '
        'punta en el slice recuperado.',
        '<b>La política en el borde es lo que hace escalar al núcleo.</b> Con la misma carga, R-SW1 tiene 125 entradas en '
        '6 tablas y los cores 76–112 en una sola, ninguna por usuario (§3.5.6). Sin forwarding reactivo, el controlador '
        'escala con los logins y no con el tráfico.',
    ]))


def anexos(story):
    parte = []
    gi.anexos(parte)
    extra = []
    r4 = gi.leer('r4.txt')
    if r4:
        extra += [Spacer(1, 6), P('Salida de prueba-r4.sh (11/12/2026).', 'n'), gi.codigo(r4)]
    reglas = gi.leer('reglas.txt')
    if reglas:
        extra += [Spacer(1, 6), P('Entradas por switch según su origen (ovs-ofctl dump-flows, cookie), base de §3.5.6.', 'n'),
                  gi.codigo(reglas)]
    _insertar_antes(story, parte, 'Anexo C. Salida de pytest -v', extra)


# ------------------------------------------------------------------ armado
def pie(c, doc):
    c.saveState()
    c.setFont('Arial', 7.5)
    c.setFillColor(colors.HexColor('#6B7280'))
    c.drawString(2 * cm, 1.2 * cm, 'TEL354 · Examen 2 · Grupo 05 · Reporte final del proyecto')
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f'Página {doc.page}')
    c.restoreState()


def main():
    story = []
    portada(story)
    seccion_1(story)
    seccion_2(story)
    seccion_3(story)
    seccion_4(story)
    seccion_5(story)
    seccion_6(story)
    anexos(story)
    doc = SimpleDocTemplate(str(SALIDA), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm, topMargin=1.8 * cm,
                            bottomMargin=1.8 * cm, title='G05 · Reporte final del proyecto TEL354',
                            author='Grupo 05 · TEL354', subject='Examen 2: arquitectura, HLD, LLSD, pruebas y código')
    doc.build(story, onFirstPage=lambda c, d: None, onLaterPages=pie)
    print(SALIDA, 'generado')


if __name__ == '__main__':
    main()
