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


def filtrar_datos(df: pd.DataFrame, texto_busqueda: str) -> pd.DataFrame:
    if texto_busqueda.strip() == "":
        return df
    texto_busqueda = texto_busqueda.lower()
    return df[
        df.apply(
            lambda fila: texto_busqueda in str(fila.get("NOMBRE_CORTO", "")).lower()
            or texto_busqueda in str(fila.get("NOMBRE_LARGO", "")).lower()
            or texto_busqueda in str(fila.get("ID", "")),
            axis=1,
        )
    ]


def main():
    st.title(" Buscar y filtrar items")


    df = cargar_datos("aloha_item.json")
    if df.empty:
        st.warning("No hay datos para mostrar.")
        return

    texto_busqueda = st.text_input("Escribe un nombre o ID para buscar:")
    df_filtrado = filtrar_datos(df, texto_busqueda)
    st.write(f"Se encontraron **{len(df_filtrado)}** resultados.")

    for _, fila in df_filtrado.iterrows():
        with st.expander(f"{fila['NOMBRE_CORTO']} (ID: {fila['ID']})"):
            st.write(f"**Nombre largo:** {fila.get('NOMBRE_LARGO', '-')}")
            st.write(f"**Precio:** {fila.get('PRECIO', '-')}")
            if st.button(f"➡️ Ver modificadores", key=f"btn_{fila['ID']}"):
                st.session_state["producto_seleccionado"] = int(fila["ID"])
                st.switch_page("pages/02_Modificadores.py")


if __name__ == "__main__":
    main()
