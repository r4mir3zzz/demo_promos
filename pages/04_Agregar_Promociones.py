import streamlit as st
import pandas as pd
import json
from pathlib import Path

RUTA_PROMOS = "aloha_pro.json"
RUTA_CATEGORIAS = "aloha_cat.json"
RUTA_CIT = "aloha_cit.json"
RUTA_ITEMS = "aloha_itemjson"

def cargar_json(ruta):
    archivo = Path(ruta)
    if not archivo.exists():
        return pd.DataFrame()
    with open(archivo, "r", encoding="utf-8") as f:
        datos = json.load(f)
    df = pd.DataFrame(datos)
    df.columns = [col.replace(" ", "_") for col in df.columns]
    return df

def guardar_json(df, ruta):
    df.to_json(ruta, orient="records", indent=4, force_ascii=False)

def obtener_items_por_categoria(categoria_id, df_cit):
    rows = df_cit[df_cit["CATEGORIA"] == categoria_id]
    items = []
    for r in rows["ITEMS"]:
        if isinstance(r, list):
            items.extend(r)
    return items

def main():
    st.title("Promociones - Crear y visualizar")

    df_pro = cargar_json(RUTA_PROMOS)
    df_cat = cargar_json(RUTA_CATEGORIAS)
    df_cit = cargar_json(RUTA_CIT)
    df_items = cargar_json(RUTA_ITEMS)

    if "ITEMS" in df_cit.columns:
        df_cit["ITEMS"] = df_cit["ITEMS"].apply(lambda x: x if isinstance(x, list) else [])

    if "ID" in df_items.columns and "NOMBRE_CORTO" in df_items.columns:
        df_items_dict = df_items.set_index("ID")["NOMBRE_CORTO"].to_dict()
    else:
        df_items_dict = {}

    st.subheader("Agregar nueva promoción")
    with st.form("form_promocion"):
        if df_pro.empty:
            nuevo_id = 1
        else:
            nuevo_id = int(df_pro["ID"].max()) + 1
        st.number_input("ID de la promoción", value=nuevo_id, disabled=True)

        nombre = st.text_input("Nombre de la promoción")
        activo = st.selectbox("Activo", ["Y", "N"])

        TIPOS = ["Check Reduction", "Coupon", "New price", "Combo", "Bogo"]
        tipo = st.selectbox("Tipo", TIPOS)
        tipo_norm = str(tipo).strip().lower()

        fecha_inicio = st.date_input("Fecha inicio")
        fecha_fin = st.date_input("Fecha fin")

        if st.session_state.get("ultimo_tipo") != tipo_norm:
            for key in ["categoria_sel", "items_desc_sel"]:
                if key in st.session_state:
                    del st.session_state[key]
            st.session_state["ultimo_tipo"] = tipo_norm

        categoria_sel = None
        items_desc_sel = []

        if tipo_norm == "check reduction":
            st.markdown("### 🧩 Configuración Check Reduction")
            cat_options = [f"{row['ID']} - {row['NOMBRE']}" for _, row in df_cat.iterrows()]
            categoria_str = st.selectbox("Categoría", options=cat_options, key="categoria_select")
            categoria_sel = int(categoria_str.split(" - ")[0])
            items_disponibles = obtener_items_por_categoria(categoria_sel, df_cit)
            items_opciones = [f"{i} - {df_items_dict.get(i,'Desconocido')}" for i in items_disponibles]
            items_desc_sel_str = st.multiselect(
                "Items para descuento",
                options=items_opciones,
                default=[],
                key="items_multiselect"
            )
            items_desc_sel = [int(s.split(" - ")[0]) for s in items_desc_sel_str]

        submitted = st.form_submit_button("Agregar promoción")
        if submitted:
            nueva_pro = {
                "ID": int(nuevo_id),
                "NOMBRE": nombre,
                "ACTIVO": activo,
                "TIPO": tipo,
                "FECHA_INICIO": str(fecha_inicio),
                "FECHA_FIN": str(fecha_fin)
            }
            if tipo_norm == "check reduction":
                nueva_pro["CATEGORIA"] = categoria_sel
                nueva_pro["ITEMS_DESC"] = items_desc_sel

            df_pro = pd.concat([df_pro, pd.DataFrame([nueva_pro])], ignore_index=True)
            guardar_json(df_pro, RUTA_PROMOS)
            st.success(f"✅ Promoción '{nombre}' agregada correctamente.")

            df_tail = df_pro.tail(5).copy()
            if "ITEMS_DESC" in df_tail.columns:
                df_tail["ITEMS_DESC"] = df_tail["ITEMS_DESC"].apply(
                    lambda x: ", ".join([f"{i} - {df_items_dict.get(i,'Desconocido')}" for i in x])
                    if isinstance(x, list) else ""
                )
            st.dataframe(df_tail, use_container_width=True)

if __name__ == "__main__":
    main()
