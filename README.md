# RPA Search — Manual de uso ✅

## 📌 Resumen

**rpa_search.py** es un script unificado que integra las funcionalidades de `rpa11.py` y `rpacip.py`. Permite ejecutar búsquedas en el portal CIP por:
- **Nombre** (Apellido1, Apellido2, Nombre) — a partir de un CSV con columnas `Apellido1, Apellido2, Nombre`.
- **Número CIP** — a partir de un CSV con columna `CIP`.
- **DESCARGAR LA RAMA cleanup/keep-core DE PREFERENCIA SINO DESCARGARAN BASURA TAMBIEN :V `CIP`.
El script procesa los registros en paralelo usando múltiples instancias de Chrome (WebDriver). Guarda los datos extraídos en una base de datos MySQL.

---

## 🔧 Requisitos

- Python 3.10+ (se probó en 3.13 en el entorno del proyecto)
- Google Chrome instalado
- ChromeDriver (se instala automáticamente con `webdriver-manager` al ejecutar)
- Paquetes Python (instalar desde `requirements.txt` si existe):
  - selenium
  - webdriver-manager
  - mysql-connector-python

Recomendación: usar el virtualenv incluido (`env/`) o crear uno nuevo:

```bash
python3 -m venv env
source env/bin/activate
pip install -r requirements.txt
```

---

## ⚙️ Configuración de base de datos

El script intenta guardar resultados en MySQL. Por defecto la conexión usa:

```py
{
  'host': 'localhost',
  'port': 3306,
  'user': 'root',
  'password': '',
  'database': 'cip_db',
  'charset': 'utf8mb4'
}
```

Si necesitas otra configuración, pasa los parámetros modificando la clase `CoordinadorUnificado` o estableciendo la conexión previa antes de ejecutar (o añade lectura desde un archivo `config.json`).

Se incluye en el repo el SQL base en `database/database.sql` (crear la base y tabla `colegiados` antes de ejecutar).

---

## 🗂️ Formato de CSV aceptado

Modo Nombre (`name`): CSV con encabezado que incluya **`Apellido1`** y **`Nombre`**.

Ejemplo (`sample_names.csv`):

```csv
Apellido1,Apellido2,Nombre
Garcia,Lopez,Juan
Perez,,Maria
```

Modo CIP (`cip`): CSV con encabezado **`CIP`**, la columna debe contener números (sin símbolos).

Ejemplo (`sample_cips.csv`):

```csv
CIP
12345
67890
```

El script intenta detectar automáticamente el modo por el encabezado; si no se detecta, pregunta al usuario si desea buscar por Nombre o por CIP.

---

## 🚀 Uso (interactivo)

1. Ejecuta el script:

```bash
python3 rpa_search.py
```

2. Responde a las preguntas interactivas:
- Ruta del archivo CSV (ej. `sample_names.csv`).
- Si no se detecta el modo, elegir: 1 -> Nombre, 2 -> CIP.
- Número de pestañas de Chrome simultáneas (recomendado 2-4, máximo 10 pestañas a la vez).
- Modo headless (S/N).
- Procesar todos los registros o especificar un límite.

  - ¿Qué hace el modo headless?:
    - Si eliges **S**, Chrome se ejecuta sin ventanas visibles (modo "headless"). Es útil para ejecutar el script en servidores o en segundo plano y suele usar menos recursos.
    - Si eliges **N**, verás las ventanas de Chrome en pantalla — recomendable para depuración porque te permite ver qué ocurre en la página y resolver problemas de CAPTCHA o selectores.

3. Presiona ENTER para iniciar.

El script mostrará progreso en pantalla y escribirá logs en un archivo `rpa_cip_unified_<timestamp>.log`.

---

## 📋 Ejemplos rápidos

- Ejecutar buscando por nombres (usando el sample):

```bash
python3 rpa_search.py
# Ruta: CIP-RPA/sample_names.csv
# Aceptar las opciones por defecto (2 pestañas, headless S/N según preferencia)
```

- Ejecutar buscando por CIP:

```bash
python3 rpa_search.py
# Ruta: CIP-RPA/sample_cips.csv
```

---

## 🧪 Pruebas básicas y comprobaciones

- Comprobación de sintaxis (rápida):

```bash
python3 -m py_compile rpa_search.py
```

- Verificar detección y parsing de CSV (sin abrir navegadores): puedes importar la función `detectar_modo_por_csv` o usar `CoordinadorUnificado(...).leer_csv_por_nombre()` y `leer_csv_por_cip()` en un REPL para validar que el archivo se lee correctamente.

---

## ⚠️ Problemas frecuentes y soluciones

- Error al iniciar Chrome / ChromeDriver: Asegúrate que Chrome está instalado y compatible con `webdriver-manager`; revisa logs para la versión requerida.
- Timeouts en la carga de la web: reduce paralelismo (menos pestañas) o usa modo no-headless para ver lo que ocurre.
- Fallos en MySQL: verifica credenciales y que la base `cip_db` y la tabla `colegiados` existen.
- CAPTCHA no resuelto: el script prueba combinaciones optimizadas, pero si falla repetidamente puede indicar bloqueo del sitio o un cambio en el HTML; en ese caso prueba manualmente en el navegador para confirmar comportamiento.

---

## 💡 Buenas prácticas

- Empieza con 1-2 pestañas en entornos nuevos para verificar comportamiento.
- Usa `headless` en modo servidor, pero durante depuración activa la interfaz (headless=N).
- Mantén los CSV limpios de filas vacías y con la codificación UTF-8.

---

## ✍️ Contribuciones y cambios

Si quieres que añada opciones de línea de comandos (por ejemplo `--workers`, `--mode`, `--csv`), puedo adaptar el script para usar `argparse` y soportar ejecuciones no interactivas.

**Nota de compatibilidad:** Si `rpa_search.py` falla por cambios en la página, bloqueo o problemas no previstos, puedes usar los scripts individuales: **`rpa11.py`** para búsquedas por *Apellidos/Nombres* y **`rpacip.py`** para búsquedas por *Número CIP*.

---

## 📞 Contacto

Para cambios o dudas, responde este issue o contáctame en el repo.
