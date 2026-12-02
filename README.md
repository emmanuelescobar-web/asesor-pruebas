# Asesor de Pruebas de Hipótesis (OpenAI + Streamlit)

Agente conversacional que ayuda a estudiantes de posgrado de minería de datos a **elegir, plantear e interpretar** una prueba de hipótesis. Responde solo cuando el usuario consulta y se basa en un conjunto acotado de reglas (`reglas_pruebas.md`).

Equipo: Emmanuel Escobar Ramírez (687034) y Victor Jesús Espejo de Llano (687074) · Maestría en Análisis e Inteligencia de Negocios · Minería de Datos, UDEM.

## Estructura
Todos los archivos van en la misma carpeta (sin subcarpetas), para subirlos fácil a GitHub.
```
app.py              # interfaz Streamlit: vista "Asesor" (chat) y vista "Pruebas"
agent.py            # instrucciones, validación, llamada a OpenAI y manejo de errores
reglas_pruebas.md   # datos de referencia del agente
run_tests.py        # casos de prueba (desde la app o por consola)
test_agent.py       # pruebas offline, sin API
requirements.txt
secrets.toml.example
```

## Requisitos
- Python 3.10 o superior
- Una clave de la API de OpenAI con saldo

## Instalación
```bash
python -m venv .venv
# macOS/Linux
source .venv/bin/activate
# Windows
.venv\Scripts\activate

pip install -r requirements.txt
```

## Configurar la clave (no se incluye en el código)
Opción A, `st.secrets`: crea la carpeta `.streamlit`, copia ahí `secrets.toml.example` como `secrets.toml` y escribe tu clave.
Opción B, variable de entorno:
```bash
export OPENAI_API_KEY="tu-clave"          # macOS/Linux
$env:OPENAI_API_KEY="tu-clave"            # Windows PowerShell
```
`.streamlit/secrets.toml` está en `.gitignore`. No lo entregues ni lo muestres en capturas.

## Ejecutar
```bash
streamlit run app.py
```
Se abre en `http://localhost:8501`.

## Publicar sin instalar nada (Streamlit Community Cloud)
1. Sube estos archivos a un repositorio de GitHub.
2. En https://share.streamlit.io elige *Create app*, el repositorio y `app.py` como archivo principal.
3. En *Advanced settings → Secrets* escribe `OPENAI_API_KEY = "tu-clave"` y despliega.
4. La sección **Pruebas** de la barra lateral corre los casos y descarga los resultados.

## Pruebas
```bash
python -m unittest test_agent         # lógica local, sin costo
python run_tests.py                   # 7 casos con el modelo real + 2 de validación local
```
`run_tests.py` genera `pruebas/resultados_pruebas.csv` y `pruebas/resultados_pruebas.md` con la entrada, la etiqueta esperada, la obtenida, la respuesta y una columna para la valoración manual.

## Modelo y parámetros
| Parámetro | Valor | Motivo |
|---|---|---|
| Modelo | `gpt-6-luna` (configurable en la barra lateral o con `OPENAI_MODEL`) | Modelo eficiente de OpenAI para tareas acotadas y de alto volumen; bajo costo |
| API | Responses (`client.responses.create`) | Interfaz actual de OpenAI para texto |
| `reasoning.effort` | `low` | Basta para aplicar reglas de decisión; reduce costo y tiempo |
| `max_output_tokens` | 1200 | Limita la extensión y el costo |
| `store` | `False` | No se guardan las conversaciones en OpenAI |
| Historial | últimos 6 mensajes | Permite repreguntar sin enviar toda la conversación |

Si eliges un modelo sin razonamiento, la app reintenta automáticamente sin `reasoning`.

## Limitaciones conocidas
- Solo recomienda las pruebas incluidas en `reglas_pruebas.md`; diseños con medidas repetidas, varios factores o GLM se derivan al profesor.
- No calcula estadísticos con datos: orienta e interpreta resultados que el usuario ya obtuvo.
- El modelo puede equivocarse o no seguir el formato; la app lo indica cuando falta la etiqueta.
- La detección de datos personales usa patrones simples (correo, teléfono, CURP) y no detecta nombres.
- Requiere internet y saldo en la cuenta de OpenAI.
