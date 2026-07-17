# -*- coding: utf-8 -*-
"""
Parser de HTML de CIS Benchmarks a CSV
--------------------------------------
Este script analiza un archivo HTML que contiene directivas de configuración
de seguridad (como las de CIS Benchmarks) y extrae de forma limpia su contenido
en columnas estructuradas de un archivo CSV.

Columnas generadas:
- Title
- Profile applicability
- Description
- Rationale
- Impact
- Audit
- Remediation
- Default Value
"""

import os
import re
import csv
from bs4 import BeautifulSoup


def es_cabecera_seccion(p_tag):
    """
    Identifica si un párrafo actúa como cabecera de sección (p. ej. "Description:", "Audit:").
    Devuelve el nombre normalizado de la columna si coincide, de lo contrario None.
    """
    texto = p_tag.get_text(strip=True).rstrip(':').strip()

    # Mapeo exacto de las cabeceras encontradas en el HTML a las columnas del CSV
    mapa_cabeceras = {
        'profile applicability': 'Profile applicability',
        'description': 'Description',
        'rationale': 'Rationale',
        'impact': 'Impact',
        'audit': 'Audit',
        'remediation': 'Remediation',
        'default value': 'Default Value'
    }

    # Comprobamos coincidencia exacta (sin importar mayúsculas/minúsculas)
    texto_lower = texto.lower()
    if texto_lower in mapa_cabeceras:
        return mapa_cabeceras[texto_lower]

    return None


def parsear_html_a_datos(html_content):
    """
    Analiza el HTML y acumula las secciones de cada regla, manejando párrafos
    divididos y saltos de página de forma inteligente.
    """
    soup = BeautifulSoup(html_content, 'html.parser')
    items_extraidos = []

    # Registro temporal de la regla que estamos construyendo actualmente
    item_actual = None
    campo_actual = None  # Almacena el campo activo (p. ej. 'Description') donde se acumulará el texto

    # Iteramos sobre todos los párrafos de interés en el documento
    for p in soup.find_all('p'):
        texto_p = p.get_text(strip=True)

        # 1. Ignorar de raíz indicadores de página (ej. "Page 46", "Page 120", etc.)
        if re.match(r'^Page\s+\d+\s*$', texto_p, re.IGNORECASE):
            continue

        if not texto_p:
            continue

        # 2. Comprobar si el párrafo es el título de una nueva regla/directiva
        # Normalmente los títulos tienen la clase 'config-title' o empiezan con numeración estructurada (ej. 1.1.3)
        es_titulo = False
        titulo_span = p.find(class_='config-title')

        if titulo_span:
            es_titulo = True
            texto_titulo = titulo_span.get_text(strip=True)
        else:
            # Respaldo: Comprobamos si tiene un patrón numérico inicial de CIS (ej. "1.1.3 (L1)...")
            if re.match(r'^\d+(\.\d+)+\s+(\(L\d\))?', texto_p):
                es_titulo = True
                texto_titulo = texto_p

        if es_titulo:
            # Si ya veníamos armando un item previo, lo guardamos antes de iniciar el nuevo
            if item_actual:
                items_extraidos.append(item_actual)

            # Inicializamos el nuevo registro con todas las columnas esperadas vacías
            item_actual = {
                'Title': texto_titulo,
                'Profile applicability': [],
                'Description': [],
                'Rationale': [],
                'Impact': [],
                'Audit': [],
                'Remediation': [],
                'Default Value': []
            }
            campo_actual = None  # Reseteamos el campo de acumulación activa
            continue

        # Si el documento tiene texto de introducción antes del primer título, lo ignoramos
        if not item_actual:
            continue

        # 3. Comprobar si es un cambio de sección dentro de la regla actual
        cabecera = es_cabecera_seccion(p)
        if cabecera:
            campo_actual = cabecera
            continue

        # 4. Si no es título ni cabecera, acumulamos el texto en la sección activa actual
        if campo_actual and texto_p:
            item_actual[campo_actual].append(texto_p)

    # Añadir el último item procesado al salir del bucle
    if item_actual:
        items_extraidos.append(item_actual)

    # Unimos las listas de texto con un espacio y limpiamos espaciados duplicados
    for item in items_extraidos:
        for columna in ['Profile applicability', 'Description', 'Rationale', 'Impact', 'Audit', 'Remediation',
                        'Default Value']:
            texto_unido = " ".join(item[columna])
            # Limpiamos múltiples espacios en blanco consecutivos por uno solo
            texto_limpio = re.sub(r'\s+', ' ', texto_unido).strip()
            item[columna] = texto_limpio

    return items_extraidos


def exportar_a_csv(datos, ruta_salida):
    """
    Toma los diccionarios procesados y los escribe en un archivo CSV estructurado.
    """
    columnas = [
        'Title', 'Profile applicability', 'Description', 'Rationale',
        'Impact', 'Audit', 'Remediation', 'Default Value'
    ]

    try:
        # Usamos newline='' y codificación utf-8-sig para que Excel en Windows abra el CSV con tildes correctamente
        with open(ruta_salida, 'w', encoding='utf-8-sig', newline='') as f:
            # Usamos delimitador de coma ',' estándar. Puedes cambiarlo por ';' si tu Excel está en español.
            writer = csv.DictWriter(f, fieldnames=columnas, delimiter=',')
            writer.writeheader()
            for fila in datos:
                writer.writerow(fila)
        return True
    except Exception as e:
        print(f"Error escribiendo el archivo CSV: {e}")
        return False


def convertir_html_benchmark_a_csv(ruta_html_entrada, ruta_csv_salida):
    """
    Función integrada que lee el archivo HTML, lo procesa y genera el archivo CSV.
    """
    if not os.path.exists(ruta_html_entrada):
        print(f"Error: El archivo HTML de entrada '{ruta_html_entrada}' no existe.")
        return False

    print(f"Leyendo '{ruta_html_entrada}'...")
    with open(ruta_html_entrada, 'r', encoding='utf-8') as f:
        html_content = f.read()

    print("Analizando estructura de las directivas de seguridad...")
    datos_extraidos = parsear_html_a_datos(html_content)

    print(f"Se encontraron {len(datos_extraidos)} reglas de configuración.")

    print(f"Exportando a CSV en '{ruta_csv_salida}'...")
    exito = exportar_a_csv(datos_extraidos, ruta_csv_salida)

    if exito:
        print("¡CSV creado exitosamente!")
    return exito
