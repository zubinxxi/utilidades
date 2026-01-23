import streamlit as st


# --- Configuración de la Página ---
st.set_page_config(
    page_title="Uilidades | Conversores y Compresores",
    page_icon="assets/favicon.ico",
    layout='centered',
    initial_sidebar_state="expanded"
)

# Modificación del padding superior (reemplaza tu clase dinámica)
st.markdown(
    """
    <style>
        /* Apunta al contenedor principal de la aplicación */
        .block-container {
            /*padding-top: 0rem !important;*/
        }        
    </style>
    """,
    unsafe_allow_html=True
)

st.title("🛠️ Uilidades Sobre Archivos")

pages = {
    "Servicios":[
        st.Page("pages/compresores.py", title="Compresores", icon="📦"),
        st.Page("pages/conversores.py", title="Conversores", icon="🔄"),
    ]
}

pg = st.navigation(
    pages=pages,
    position='sidebar',
)

pg.run()


