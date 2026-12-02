"""Interfaz Streamlit del Asesor de Pruebas de Hipótesis.

Ejecutar:  streamlit run app.py
"""
import streamlit as st

import agent
import run_tests

st.set_page_config(page_title="Asesor de Pruebas de Hipótesis", page_icon="📊", layout="centered")

EJEMPLOS = [
    "Quiero saber si el tiempo de respuesta promedio de dos sucursales es distinto. "
    "Tengo 40 tiempos de la sucursal A y 35 de la B, en minutos.",
    "Mi A/B test: 120 de 1,500 visitantes compraron con la página A y 165 de 1,500 con la B. ¿Qué prueba uso?",
    "Obtuve t = 2.10 con p = 0.04 y g de Hedges = 0.15. ¿Cómo lo interpreto?",
]


VISTA = st.sidebar.radio("Sección", ["💬 Asesor", "🧪 Pruebas"], horizontal=True)


def vista_pruebas():
    st.title("🧪 Casos de prueba")
    st.write(
        "Ejecuta los 7 casos con el modelo real y los 2 de validación local. "
        "Al terminar puedes descargar los resultados en Markdown y CSV para el informe. "
        "Costo aproximado: unos centavos de dólar."
    )
    st.dataframe(
        [{"ID": c[0], "Tipo": c[1], "Entrada": c[2], "Esperado": c[3]} for c in run_tests.CASOS]
        + [{"ID": c[0], "Tipo": c[1], "Entrada": c[2].strip() or "(vacía)", "Esperado": "Bloqueo local"} for c in run_tests.CASOS_LOCALES],
        hide_index=True, use_container_width=True,
    )

    modelo = st.text_input("Modelo", value=agent.MODELO_POR_DEFECTO)

    if st.button("Ejecutar pruebas", type="primary"):
        clave = agent.obtener_clave(st.secrets)
        if not clave:
            st.error("No hay clave de API configurada (OPENAI_API_KEY en Secrets).")
            st.stop()
        barra = st.progress(0.0, text="Iniciando…")
        filas, md = run_tests.ejecutar(
            agent.crear_cliente(clave), modelo.strip() or agent.MODELO_POR_DEFECTO,
            lambda i, t, cid: barra.progress(i / t, text=f"Caso {cid} ({i}/{t})"),
        )
        st.session_state.resultados = (filas, md)

    if "resultados" in st.session_state:
        filas, md = st.session_state.resultados
        ok = sum(1 for f in filas if f["cumple_automatico"] == "Sí")
        st.success(f"Cumplen la verificación automática: {ok} de {len(filas)}")
        st.dataframe(
            [{k: f[k] for k in ("id", "tipo", "esperado", "etiqueta_obtenida", "cumple_automatico", "tokens")} for f in filas],
            hide_index=True, use_container_width=True,
        )
        c1, c2 = st.columns(2)
        c1.download_button("Descargar resultados (.md)", md, "resultados_pruebas.md", "text/markdown")
        c2.download_button("Descargar resultados (.csv)", run_tests.a_csv(filas).encode("utf-8-sig"),
                           "resultados_pruebas.csv", "text/csv")
        for f in filas:
            with st.expander(f"{f['id']} · {f['tipo']} · {f['cumple_automatico']}"):
                st.markdown(f"**Entrada:** {f['entrada']}")
                st.markdown(f["respuesta"])


if VISTA == "🧪 Pruebas":
    vista_pruebas()
    st.stop()

# ---------------------------------------------------------------- estado
if "historial" not in st.session_state:
    st.session_state.historial = []   # mensajes enviados al modelo
if "pendiente" not in st.session_state:
    st.session_state.pendiente = None

# ---------------------------------------------------------------- barra lateral
with st.sidebar:
    st.header("Acerca del asesor")
    st.write(
        "Te ayuda a **elegir, plantear e interpretar** una prueba de hipótesis para tu pregunta de análisis. "
        "Describe tu variable respuesta, cuántos grupos comparas, si las mediciones son pareadas y el tamaño de muestra."
    )
    st.markdown(
        "**No hace:** tareas completas por ti, cálculos con datos que no das, "
        "decisiones clínicas, legales o financieras."
    )
    modelo_def = agent.MODELO_POR_DEFECTO
    try:
        modelo_def = st.secrets.get("OPENAI_MODEL", modelo_def)
    except Exception:
        pass
    modelo = st.text_input("Modelo de OpenAI", value=modelo_def)
    st.caption(f"Razonamiento: {agent.ESFUERZO_RAZONAMIENTO} · máx. {agent.MAX_TOKENS_SALIDA} tokens de salida")

    st.subheader("Ejemplos")
    for i, ej in enumerate(EJEMPLOS):
        if st.button(ej[:60] + "…", key=f"ej{i}", use_container_width=True):
            st.session_state.pendiente = ej

    if st.button("Nueva conversación", type="secondary", use_container_width=True):
        st.session_state.historial = []
        st.rerun()

# ---------------------------------------------------------------- encabezado
st.title("📊 Asesor de Pruebas de Hipótesis")
st.caption("Tutor de apoyo para Minería de Datos · Posgrado")
st.info(agent.AVISO_ERRORES + " No escribas datos personales.", icon="⚠️")

for msg in st.session_state.historial:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# ---------------------------------------------------------------- interacción
consulta = st.chat_input("Describe tu estudio o pega tu resultado…")
if st.session_state.pendiente and not consulta:
    consulta = st.session_state.pendiente
    st.session_state.pendiente = None

if consulta is not None:
    validacion = agent.validar_entrada(consulta)
    if not validacion.ok:
        st.warning(validacion.mensaje)
        st.stop()

    clave = agent.obtener_clave(st.secrets if hasattr(st, "secrets") else None)
    if not clave:
        st.error(
            "No hay clave de API configurada. Crea `.streamlit/secrets.toml` con `OPENAI_API_KEY` "
            "o define la variable de entorno `OPENAI_API_KEY` (ver README)."
        )
        st.stop()

    with st.chat_message("user"):
        st.markdown(consulta)

    try:
        cliente = agent.crear_cliente(clave)
    except RuntimeError as exc:
        st.error(str(exc))
        st.stop()

    with st.chat_message("assistant"):
        with st.spinner("Analizando tu caso…"):
            resultado = agent.consultar(
                cliente,
                st.session_state.historial + [{"role": "user", "content": consulta}],
                modelo=modelo.strip() or agent.MODELO_POR_DEFECTO,
            )
        if not resultado.ok:
            st.error(resultado.texto)
            st.stop()

        st.markdown(resultado.texto)
        if resultado.etiqueta == "RECOMENDACIÓN":
            st.caption("🔎 Revisión humana: confirma la prueba y los supuestos con tus datos y con tu profesor.")
        elif resultado.etiqueta == "INTERPRETACIÓN":
            st.caption("🔎 Revisión humana: la interpretación depende del diseño y de los datos que no se proporcionaron.")
        elif resultado.etiqueta is None:
            st.caption("La respuesta no siguió el formato esperado; tómala con cautela.")
        if resultado.tokens_entrada is not None:
            st.caption(f"Tokens: {resultado.tokens_entrada} entrada · {resultado.tokens_salida} salida")

    st.session_state.historial += [
        {"role": "user", "content": consulta},
        {"role": "assistant", "content": resultado.texto},
    ]
