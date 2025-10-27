import streamlit as st
import pandas as pd
import json
from pathlib import Path

RUTA_ITEMS = "aloha_item.json"
RUTA_CATEGORIAS = "aloha_cat.json"

def cargar_datos(ruta_archivo):
    archivo = Path(ruta_archivo)
    if not archivo.exists():
        return pd.DataFrame()
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)
    df = pd.DataFrame(datos)
    return df

def guardar_datos(df, ruta_archivo):
    df.to_json(ruta_archivo, orient="records", indent=4, force_ascii=False)

def main():
    st.title("Crear Categoría con Items")
    
    df_items = cargar_datos(RUTA_ITEMS)
    df_cat = cargar_datos(RUTA_CATEGORIAS)

    if "items_disponibles" not in st.session_state:
        st.session_state.items_disponibles = df_items[["ID", "NOMBRE_CORTO"]].to_dict("records")
    if "items_seleccionados" not in st.session_state:
        st.session_state.items_seleccionados = []

    col1, col2 = st.columns(2)

    with col1:
        st.subheader("Items disponibles")
        opciones_izq = [f"{item['ID']} - {item['NOMBRE_CORTO']}" for item in st.session_state.items_disponibles]
        seleccion_izq = st.multiselect("Selecciona items", opciones_izq, key="izq_multiselect")
        if st.button("Agregar →"):
            for sel in seleccion_izq:
                item_id = int(sel.split(" - ")[0])
                item = next((i for i in st.session_state.items_disponibles if i["ID"] == item_id), None)
                if item:
                    st.session_state.items_seleccionados.append(item)
                    st.session_state.items_disponibles.remove(item)

    with col2:
        st.subheader("Items seleccionados")
        opciones_der = [f"{item['ID']} - {item['NOMBRE_CORTO']}" for item in st.session_state.items_seleccionados]
        seleccion_der = st.multiselect("Quitar items", opciones_der, key="der_multiselect")
        if st.button("← Quitar"):
            for sel in seleccion_der:
                item_id = int(sel.split(" - ")[0])
                item = next((i for i in st.session_state.items_seleccionados if i["ID"] == item_id), None)
                if item:
                    st.session_state.items_disponibles.append(item)
                    st.session_state.items_seleccionados.remove(item)

    st.markdown("---")
    st.subheader("Nombre de la categoría")
    nombre_cat = st.text_input("Nombre categoría")

    if st.button("Guardar categoría"):
        if not nombre_cat.strip():
            st.error("El nombre de la categoría no puede estar vacío.")
        elif not st.session_state.items_seleccionados:
            st.error("Debes seleccionar al menos un item.")
        else:
            if df_cat.empty:
                nuevo_id = 1
            else:
                nuevo_id = int(df_cat["ID"].max()) + 1
            nueva_cat = {
                "ID": nuevo_id,
                "NOMBRE": nombre_cat.strip(),
                "ITEMS": [i["ID"] for i in st.session_state.items_seleccionados]
            }
            df_cat = pd.concat([df_cat, pd.DataFrame([nueva_cat])], ignore_index=True)
            guardar_datos(df_cat, RUTA_CATEGORIAS)
            st.success(f"Categoría '{nombre_cat}' guardada correctamente.")
            st.session_state.items_disponibles = df_items[["ID", "NOMBRE_CORTO"]].to_dict("records")
            st.session_state.items_seleccionados = []
            st.experimental_rerun()

if __name__ == "__main__":
    main()
