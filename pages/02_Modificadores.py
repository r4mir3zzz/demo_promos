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

def obtener_modificadores_producto(producto_id: int, df_items: pd.DataFrame, df_mods: pd.DataFrame):
    item = df_items[df_items["ID"] == producto_id]
    if item.empty:
        return pd.DataFrame()
    mod_cols = [col for col in item.columns if "MODIFICADOR" in col.upper()]
    mod_ids = item[mod_cols].values.flatten().tolist()
    mod_ids = [int(mid) for mid in mod_ids if str(mid).isdigit() and int(mid) != 0]
    if not mod_ids:
        return pd.DataFrame()
    return df_mods[df_mods["ID"].isin(mod_ids)]

def main():
    st.title("Modificadores asociados")
    df_items = cargar_datos("aloha_item.json")
    df_mods = cargar_datos("aloha_mod.json")
    if "producto_seleccionado" not in st.session_state:
        st.info("Selecciona un producto desde la pestaña **Buscar items** para ver sus modificadores.")
        return
    producto_id = st.session_state["producto_seleccionado"]
    st.markdown(f"### Producto seleccionado: **ID {producto_id}**")
    mods = obtener_modificadores_producto(producto_id, df_items, df_mods)
    if mods.empty:
        st.warning("Este producto no tiene modificadores asociados.")
    else:
        st.dataframe(mods, use_container_width=True)

if __name__ == "__main__":
    main()
