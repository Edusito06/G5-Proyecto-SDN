#!/usr/bin/env python3
"""Rúbrica del Ex2 con la autoevaluación del G05 y las evidencias en el Reporte Final.

Lee la plantilla de la rúbrica (xlsx del curso), usa la hoja «Grupos 1 - 5», agrega las columnas
de autoevaluación (0–20) y de evidencia, y genera:
  - documentacion/G05_Rubrica_Autoevaluacion.xlsx (la plantilla llenada)
  - documentacion/G05_Rubrica_Autoevaluacion.pdf  (lo que se entrega)
El puntaje usa la misma fórmula de la plantilla: (nota/20)·(peso/Σpesos del bloque)·puntos del bloque.

Uso:  python3 documentacion/generar_rubrica.py <plantilla.xlsx>
"""
import re
import sys
from datetime import date
from pathlib import Path

import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import cm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

sys.path.insert(0, str(Path(__file__).resolve().parent))
import generar_informe as gi  # noqa: E402  (estilos, fuentes y tabla)

DOC = Path(__file__).resolve().parent
HOJA = 'Grupos 1 - 5'
R = 'Reporte Final'

# fila de la plantilla: (autoevaluación 0–20, evidencia en el Reporte Final)
AUTO = {
    8: (18, f'{R}: estructura §0–§6 y anexos; guía de evidencias §0; guion de la demo §5'),
    9: (18, f'{R} §3: pipeline por tabla y prioridad (§3.1), funciones (§3.2), parámetros (§3.3), APIs con cuerpos (§3.4)'),
    10: (18, f'{R} §4: plan por niveles (§4.1), 18 fichas con resultado (§4.2), resultados en el slice (§4.3–§4.6), operación (§4.7), Anexo C'),
    11: (17, 'Sustentación'), 12: (17, 'Sustentación y video de la demo'), 13: (17, 'Sustentación'),
    14: (17, 'Sustentación'),
    15: (18, f'{R} §1 y §2.1: arquitectura de tres planos, clúster in-band con redundancia, R1–R4 integrados en identity; servicios y DNS campus.lab (§1.5)'),
    16: (18, f'{R} §1.3 (evolución desde el Ex1), §2.9 y §4.7 (operación y recuperación) y §6 (conclusiones, limitaciones)'),
    17: (18, f'{R} §3.5: modelos de tiempo y capacidad contrastados con lo medido'),
    18: (17, f'{R} §3.5.2 (72 + 7·N reglas, TCAM) y §3.5.5 (software libre, recursos medidos) y §3.5.6 (núcleo sin reglas por usuario; apps de ONOS)'),
    19: (18, f'{R} §2.7 (asimetría envía/recibe en R4), §3.1 (sensor de spoofing en T1), §1.3 (espejo GRE)'),
    20: (20, f'{R} §4.3: 21/21 accesos inválidos bloqueados (100 %); fichas 1.1.2 y 1.2.1'),
    21: (18, f'{R} §4.3: EAP-TLS 82 ms (mediana), acceso 22 ms tras la IP; §3.5.1'),
    22: (17, f'{R} §3.5.1 y §2.2: 6 roles, multirol por precedencia, costo de agregar un rol'),
    23: (17, f'{R} §4.3: ~33 autenticaciones EAP-TLS/s sin fallos (16 en paralelo); §3.5.6: límite de AAA (un supplicant por puerto)'),
    24: (19, f'{R} §2.4 (flujo R1), fichas 1.1.1, 1.1.3; §4.7 (login de alu01 tras la recuperación); Anexo B (radius.log)'),
    25: (19, f'{R} §3.4 (API identity y RADIUS), §3.1 (T0/T1/T3)'),
    26: (19, f'{R} fichas 1.1.2 (rechazo uniforme) y 1.2.1 (bloqueo a los 5 fallos); Anexo B'),
    27: (19, f'{R} §4.1–§4.3 y Anexo C: 126/126 unitarias PASS y pruebas funcionales en el slice'),
    28: (17, f'{R} §3.5.2 y §3.5.6: política por switch de acceso; R-SW1 125 entradas en 6 tablas, núcleo sin reglas por usuario'),
    29: (17, f'{R} §3.5.2 y §2.2: 12 recursos, ~1 regla T4 por rol permitido; bloque crítico con 1 regla'),
    30: (18, f'{R} §4.4 y §4.5: 0–200 sesiones, 92→1 503 reglas, OVS 1 % CPU'),
    31: (16, f'{R} §4.4: 54 sesiones/s (0 activas) y 30 sesiones/s (200 activas)'),
    32: (20, f'{R} §4.4: 142/142 accesos no autorizados bloqueados, 216 pruebas sin discrepancias'),
    33: (19, f'{R} §2.2–§2.3: recursos clasificados (crítico/intermedio/general), matriz; ficha 2.1.1; §1.5 (Notas, Portal y Mesa de Ayuda con nombre DNS)'),
    34: (19, f'{R} §3.1 (T4 29950–21000), fichas 2.1.3, 2.2.1 (DENY prevalece) y §4.4 (misma URL: doc01 sí, alu01 no)'),
    35: (19, f'{R} §2.4–§2.5: la VLAN del rol de R1 selecciona la política de R2 (T3 → T4)'),
    36: (19, f'{R} §4.4: 53/53 intentos registrados con su usuario; ficha 2.3.1'),
    37: (20, f'{R} §4.5: 8/8 ataques detectados (24/11 y de nuevo el 11/12)'),
    38: (19, f'{R} §4.5: 0 falsas alertas en 60 s de tráfico legítimo; fichas 3.1.1, 3.1.3'),
    39: (18, f'{R} §4.5: 400 sesiones maliciosas/s, 100 % detectadas, 0 pérdidas, 10,5 % CPU'),
    40: (16, f'{R} §3.5.3: CPU lineal (~2,4 % por 100 sesiones/s); límite: GRE por gestión'),
    41: (16, f'{R} §3.5.3: un espejo por switch de acceso; 1 regla por atacante'),
    42: (18, f'{R} §4.5: 0,3–1,3 s con firmas del IDS; 2,4–4,7 s spoofing interno (re-ejecución 11/12)'),
    43: (19, f'{R} §3.5.3: regla T2 aceptada por ONOS en ~140 ms tras la alerta'),
    44: (19, f'{R} §2.6 (Suricata + sensor T1), fichas 3.1.1–3.1.6'),
    45: (19, f'{R} §3.1 (T2 40000) y ficha 3.2.1: bloqueo selectivo con TTL y cuarentena'),
    46: (19, f'{R} ficha 3.3.1 y Anexo B: incidentes.jsonl con fecha, tipo, origen, destino y acción; lectura robusta a líneas cortadas (§4.7)'),
    47: (19, f'{R} §4.5: 2/2 escenarios detectados (una fuente y distribuido), confirmado el 11/12'),
    48: (19, f'{R} §4.5: 1/1 y 3/3 fuentes identificadas con usuario, rol, IP y MAC'),
    49: (18, f'{R} §4.5: 0 falsos positivos; testigo sin limitar (921–1 133 Mbit/s; 1 061–1 092 el 11/12)'),
    50: (16, f'{R} §3.5.4: lee contadores, no paquetes; independiente del tráfico total'),
    51: (16, f'{R} §3.5.4: O(usuarios + recursos) por lectura; 1 meter + 1 regla por fuente'),
    52: (15, f'{R} §4.5 y §3.5.4: 11,3–13,8 s; 12,6–13,7 s el 11/12 (limitado por el sondeo de ONOS de 5 s)'),
    53: (18, f'{R} §3.5.4: meter + regla en 115–203 ms; víctima 77,2 → 2,0 Mbit/s (§4.5)'),
    54: (18, f'{R} §2.7 y §3.3: detector por contadores T2/T3/T4/T5; fichas 4.1.1, 4.1.2'),
    55: (19, f'{R} §3.1 (T2 39000 + meter) y ficha 4.2.1; retiro automático (ficha 4.2.2)'),
    56: (19, f'{R} §2.7: meter por MAC, retorno fuera de T2; testigo sin afectar (§4.5)'),
}
NO_R5 = 'No implementado: fuera del alcance del G05 (R1, R2, R3 específico y R4 adicional)'
for fila in range(57, 69):
    AUTO[fila] = (0, NO_R5)


def bloques(ws):
    """fila -> (celda de puntos, celda de Σpesos) leída de la fórmula de la columna M."""
    ref = {}
    for fila in range(8, 69):
        m = re.search(r'\$C\$(\d+)\)\*\$B\$(\d+)', str(ws[f'M{fila}'].value))
        if m:
            ref[fila] = (int(m.group(2)), int(m.group(1)))
    return ref


def suma_pesos(ws, inicio, ref):
    return sum(float(ws[f'H{f}'].value) for f, (b, c) in ref.items() if c == inicio)


def main(plantilla):
    wb = openpyxl.load_workbook(plantilla)
    for n in list(wb.sheetnames):
        if n != HOJA:
            del wb[n]
    ws = wb[HOJA]
    ws['D2'] = 'Segunda entrega - GRUPO 05 [G05]'
    ref = bloques(ws)
    ws['P7'], ws['Q7'], ws['R7'] = 'Autoevaluación G05 (0-20)', 'Puntaje autoevaluado', 'Evidencia en el Reporte Final'
    for c in ('P7', 'Q7', 'R7'):
        ws[c].font = Font(bold=True)
        ws[c].alignment = Alignment(wrap_text=True, vertical='center')
        ws[c].fill = PatternFill('solid', fgColor='E8EEF6')
    ws.column_dimensions['P'].width, ws.column_dimensions['Q'].width, ws.column_dimensions['R'].width = 14, 12, 70
    filas_pdf, total, maximo, por_req = [], 0.0, 0.0, {}
    req, desc = '', ''
    for fila in range(8, 69):
        nota, evid = AUTO[fila]
        pb, pc = ref[fila]
        puntos, sp = float(ws[f'B{pb}'].value), suma_pesos(ws, pc, ref)
        peso = float(ws[f'H{fila}'].value)
        pje = nota / 20 * peso / sp * puntos
        total += pje
        maximo += peso / sp * puntos
        ws[f'P{fila}'] = nota
        ws[f'Q{fila}'] = f'=(P{fila}/20)*(H{fila}/$C${pc})*$B${pb}'
        ws[f'R{fila}'] = evid
        ws[f'R{fila}'].alignment = Alignment(wrap_text=True, vertical='top')
        if ws[f'D{fila}'].value:
            req = str(ws[f'D{fila}'].value).split('\n')[0]
        if ws[f'F{fila}'].value:
            desc = str(ws[f'F{fila}'].value)
        por_req.setdefault(req, [0.0, 0.0])
        por_req[req][0] += pje
        por_req[req][1] += peso / sp * puntos
        filas_pdf.append([req if ws[f'D{fila}'].value else '', desc if ws[f'F{fila}'].value else '',
                          str(ws[f'G{fila}'].value), f'{peso:g}', str(nota), f'{pje:.2f}', evid])
    ws['P69'], ws['Q69'] = 'TOTAL', '=ROUND(SUM(Q8:Q68),2)'
    ws['P69'].font = ws['Q69'].font = Font(bold=True)
    salida_x = DOC / 'G05_Rubrica_Autoevaluacion.xlsx'
    wb.save(salida_x)

    # ---------------- PDF
    S = gi.S
    st = dict(S)
    doc = SimpleDocTemplate(str(DOC / 'G05_Rubrica_Autoevaluacion.pdf'), pagesize=landscape(A4),
                            leftMargin=1.3 * cm, rightMargin=1.3 * cm, topMargin=1.3 * cm, bottomMargin=1.3 * cm,
                            title='G05 · Rúbrica Ex2 con autoevaluación', author='Grupo 05 · TEL354')
    story = [Paragraph('Proyecto del curso TEL354 – 2026-2 · Segunda entrega · Grupo 05', st['h1']),
             Paragraph('Rúbrica del Ex2 con autoevaluación del grupo y referencia a las evidencias del documento '
                       '<b>G05_Reporte_Final_TEL354.pdf</b> (§ = sección del Reporte Final). Escala 0–20, igual que la '
                       'de los jurados; puntaje = (nota/20)·(peso/Σpesos del bloque)·puntos del bloque, la misma fórmula '
                       f'de la plantilla. Fecha: {date.today().strftime("%d/%m/%Y")}.', st['n'])]
    res = [['Requerimiento', 'Puntaje autoevaluado', 'Máximo']]
    for r, (a, m) in por_req.items():
        res.append([r, f'{a:.2f}', f'{m:g}'])
    res.append(['<b>Total</b>', f'<b>{total:.2f}</b>', f'<b>{maximo:g}</b>'])
    story += [gi.tabla(res, [4 * cm, 4 * cm, 3 * cm]), Spacer(1, 8)]
    cab = [['Req', 'Descripción', 'Criterio', 'Peso', 'Auto (0–20)', 'Puntaje', 'Evidencia en el Reporte Final']]
    story.append(gi.tabla(cab + filas_pdf, [1.2 * cm, 2.8 * cm, 7.4 * cm, 1.1 * cm, 1.6 * cm, 1.5 * cm, 11.5 * cm]))
    story.append(Spacer(1, 6))
    story.append(Paragraph('Los criterios de «Presentación» (manejo de los expositores, multimedia, tiempo y respuestas) '
                           'se evidencian en la sustentación y en el video de la demo de R1, R2 y R3/R4.', st['n']))
    doc.build(story)
    print(salida_x, 'y PDF generados; total autoevaluado', round(total, 2), 'de', maximo)


if __name__ == '__main__':
    main(sys.argv[1])
