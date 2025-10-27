import streamlit as st
import pandas as pd
import json
from pathlib import Path

PAISES = ["Costa Rica", "Panama", "Guatemala"]
RUTA_ITEMS = "aloha_item.json"
RUTA_MODIFICADORES = "aloha_mod.json"

def cargar_datos(ruta_archivo: str) -> pd.DataFrame:
    archivo = Path(ruta_archivo)
    if not archivo.exists():
        return pd.DataFrame()
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)
    df = pd.DataFrame(datos)
    df.columns = [col.replace(" ", "_") for col in df.columns]
    return df

def guardar_datos(df: pd.DataFrame, ruta_archivo: str):
    df.to_json(ruta_archivo, orient="records", indent=4, force_ascii=False)

def main():
    st.title("Agregar un nuevo Item con modificadores")

    df_items = cargar_datos(RUTA_ITEMS)
    df_mods = cargar_datos(RUTA_MODIFICADORES)

    if df_items.empty:
        nuevo_id = 1
    else:
        nuevo_id = int(df_items["ID"].max()) + 1

    with st.form("form_item"):
        st.subheader("Datos del nuevo ítem")

        st.number_input("ID del producto", value=nuevo_id, disabled=True)
        nombre_corto = st.text_input("Nombre corto")
        nombre_largo = st.text_input("Nombre largo")
        precio = st.number_input("Precio", min_value=0.0, step=0.01)
        pais = st.selectbox("País", PAISES)

        st.markdown("#### Selecciona modificadores disponibles")

        if not df_mods.empty:
            mod_options = [f"{row['ID']} - {row['NOMBRE_CORTO']}" for _, row in df_mods.iterrows()]
        else:
            mod_options = []

        mod_seleccionados = st.multiselect(
            "Modificadores",
            options=mod_options,
            default=[],
            help="Puedes buscar por ID o nombre corto"
        )

        submitted = st.form_submit_button("Agregar ítem")
        if submitted:
            mod_ids = [int(opcion.split(" - ")[0]) for opcion in mod_seleccionados]

            nuevo_item = {
                "ID": int(nuevo_id),
                "NOMBRE_CORTO": nombre_corto,
                "NOMBRE_LARGO": nombre_largo,
                "PRECIO": float(precio),
                "PAIS": pais
            }

            for i, mod_id in enumerate(mod_ids, start=1):
                nuevo_item[f"MODIFICADOR_{i}"] = int(mod_id)
            for j in range(len(mod_ids)+1, 11):
                nuevo_item[f"MODIFICADOR_{j}"] = 0

            df_items = pd.concat([df_items, pd.DataFrame([nuevo_item])], ignore_index=True)
            guardar_datos(df_items, RUTA_ITEMS)

            st.success(f"Item '{nombre_corto}' agregado correctamente!")
            st.dataframe(df_items.tail(5), use_container_width=True)

if __name__ == "__main__":
    main()
