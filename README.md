# FarmaLex

**Analizador léxico-sintáctico de gestión de una farmacia** — aplicación académica para interpretar instrucciones de registro y administración de medicamentos.

## Requisitos
- Python 3.10 o superior
- pip

## Ejecutar localmente (Windows)
```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```
Abre `http://127.0.0.1:5000`.

## Ejecutar localmente (Linux/macOS)
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

## Despliegue en Render
Este proyecto necesita un servidor Python; GitHub Pages no ejecuta Flask. Sube el repositorio a GitHub y crea un Web Service en Render:
- Build command: `pip install -r requirements.txt`
- Start command: `gunicorn --bind 0.0.0.0:$PORT app:app`
- Runtime: Python 3

Se incluye `render.yaml` como configuración de referencia. Para conservar la base SQLite entre despliegues, configura un disco persistente y define `FARMALEX_DB` en una ruta dentro de ese disco. SQLite es adecuado para demostración académica; para producción se recomienda una base de datos administrada.

## Lenguaje FarmaLex
Cada instrucción termina con punto y coma. Los textos de medicamentos van entre comillas dobles y la fecha se escribe como `AAAA-MM-DD`.

```text
REGISTRAR("PARACETAMOL", 500, 100, 0.50, 2027-12-31);
CONSULTAR("PARACETAMOL");
ACTUALIZAR("PARACETAMOL", 120);
SALIDA("PARACETAMOL", 10);
ELIMINAR("PARACETAMOL");
```

- `REGISTRAR(nombre, concentración, stock, precio, vencimiento)`
- `ACTUALIZAR(nombre, nuevo_stock)`
- `CONSULTAR(nombre)`
- `SALIDA(nombre, unidades)`
- `ELIMINAR(nombre)`

## Incluye
- Interfaz web adaptable con navegación por módulos.
- Analizador léxico con 11 categorías de tokens y reporte de errores por línea/columna.
- Analizador sintáctico descendente recursivo para ejecutar las cinco instrucciones.
- Constructor de estados y tabla SLR(1) con traza de desplazamiento/reducción/aceptación.
- Catálogo de tokens, visualización de autómatas, secuencia de tokens y árboles sintácticos.
- Validación de reglas de negocio y persistencia SQLite.
- Carga de archivos `.txt` (máximo 1 MB).

## Consideraciones académicas
La gramática y los autómatas mostrados son modelos didácticos del lenguaje definido en este proyecto. La fecha se reconoce léxicamente con el patrón `AAAA-MM-DD` y se valida como fecha real en la capa semántica. La notación por conjuntos se presenta de forma resumida para facilitar su lectura en la interfaz. El parser que ejecuta las operaciones es descendente recursivo; la traza LR es un analizador SLR(1) separado que se calcula sobre la gramática declarada. Esta aplicación no es un sistema farmacéutico certificado ni sustituye controles sanitarios o trazabilidad regulatoria.

## Estructura
```text
FarmaLex/
├── app.py
├── analyzers/       # lexer, parser, semántica y autómatas
├── models/          # persistencia SQLite
├── database/        # archivo de base de datos generado en ejecución
├── templates/       # interfaz HTML
├── static/css/      # estilos
├── static/js/       # interacción de la interfaz
├── tests/           # pruebas automatizadas
├── requirements.txt
├── Procfile
└── render.yaml
```
