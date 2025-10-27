import streamlit as st
import pandas as pd
import json
from pathlib import Path


def cargar_datos(ruta_archivo: str) -> pd.DataFrame:
    archivo = Path(ruta_archivo)
    if not archivo.exists():
        st.error(f"El archivo '{ruta_archivo}' no existe.")
        return pd.DataFrame()
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)
    return pd.DataFrame(datos)

def main():
    st.set_page_config(page_title="Visualizador JSON", layout="wide")
    st.title("Consumo de datos con JSON")


    st.markdown(
        """
        Bienvenido al **visualizador de datos**.  
        Usa los botones de arriba para navegar entre las secciones.
        """
    )

    df = cargar_datos("aloha_item.json")

    st.subheader("Datos ITEMS")
    if not df.empty:
        st.dataframe(df.head(10), use_container_width=True)
    else:
        st.warning("No hay datos para mostrar.")

    st.markdown("""
    <div style="text-align:center; margin-top:50px; font-size:14px; color:gray;">
        © 2025 Demo Promociones — Desarrollado por Luis usando Streamlit
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()
