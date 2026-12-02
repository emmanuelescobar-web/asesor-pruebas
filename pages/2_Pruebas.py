"""Página para ejecutar los casos de prueba desde el navegador y descargar la evidencia."""
import streamlit as st

import agent
import run_tests

st.set_page_config(page_title="Pruebas del asesor", page_icon="🧪")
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
