import streamlit as st
import duckdb
import pandas as pd
import os

# ---------------------------------------------------------
# 1. CONFIGURACIÓN E INICIALIZACIÓN
# ---------------------------------------------------------
st.set_page_config(page_title="Constructor SQL Dinámico", layout="wide")
st.title("🏛️ Buscador datos PLASCP ")

# Inicializamos el estado para guardar los filtros si no existe
if 'filtros' not in st.session_state:
    st.session_state['filtros'] = [{'index_col': 0, 'valor': '', 'op': '-'}]

# ---------------------------------------------------------
# 2. CONFIGURACIÓN DEL ARCHIVO (SIDEBAR)
# ---------------------------------------------------------
with st.sidebar:
    st.header("⚙️ Archivo")
    carpeta_actual = os.path.dirname(os.path.abspath(__file__))
    nombre_archivo = st.text_input("CSV/Parquet:", value="Datos_2023_2025.parquet")
    ruta_completa = os.path.join(carpeta_actual, nombre_archivo)
    
    if st.button("🔄 Reiniciar Todo"):
        st.session_state['filtros'] = [{'index_col': 0, 'valor': '', 'op': '-'}]
        st.rerun()

    # Verificación de archivo
    if not os.path.exists(ruta_completa):
        st.error(f"❌ Archivo no encontrado: {ruta_completa}")
        st.stop()
    else:
        st.success("✅ Archivo cargado correctamente")

# ---------------------------------------------------------
# 3. LECTURA DE ESTRUCTURA (INTROSPECCIÓN)
# ---------------------------------------------------------
try:
    con = duckdb.connect(database=':memory:')
    df_estructura = con.execute(f"DESCRIBE SELECT * FROM '{ruta_completa}'").df()
    lista_columnas = df_estructura['column_name'].tolist()
except Exception as e:
    st.error(f"Error al leer el archivo: {e}")
    st.stop()

# ---------------------------------------------------------
# 4. INTERFAZ: CONSTRUCTOR DE FILTROS Y COLUMNAS
# ---------------------------------------------------------
st.divider()

# Dividimos la pantalla: 2 partes para filtros, 1 parte para seleccionar columnas de salida
col_filtros, col_salida = st.columns([2, 1])

# --- SECCIÓN IZQUIERDA: FILTROS DE BÚSQUEDA ---
with col_filtros:
    st.subheader("🛠 Construye tu búsqueda")
    st.caption("Selecciona un operador (AND/OR/NOT) para añadir una nueva condición.")

    filtros_actuales = st.session_state['filtros']

    # Iteramos sobre los filtros existentes
    for i, filtro in enumerate(filtros_actuales):
        c1, c2, c3 = st.columns([2, 3, 1])
        
        with c1:
            col_seleccionada = st.selectbox(
                f"Campo {i+1}", 
                lista_columnas, 
                index=filtro['index_col'], 
                key=f"col_{i}"
            )
            filtros_actuales[i]['index_col'] = lista_columnas.index(col_seleccionada)

        with c2:
            val_escrito = st.text_input(
                f"Valor {i+1}", 
                value=filtro['valor'], 
                key=f"val_{i}",
                placeholder="Escribe lo que buscas...",
                label_visibility="visible" if i==0 else "collapsed"
            )
            filtros_actuales[i]['valor'] = val_escrito

        with c3:
            op_seleccionado = st.selectbox(
                "Operador", 
                ["-", "AND", "OR", "NOT"], 
                index=["-", "AND", "OR", "NOT"].index(filtro['op']),
                key=f"op_{i}",
                label_visibility="visible" if i==0 else "collapsed"
            )
            
            # Lógica dinámica de filas
            if op_seleccionado != filtro['op']:
                filtros_actuales[i]['op'] = op_seleccionado
                if op_seleccionado != "-" and i == len(filtros_actuales) - 1:
                    filtros_actuales.append({'index_col': 0, 'valor': '', 'op': '-'})
                    st.rerun()
                elif op_seleccionado == "-" and i < len(filtros_actuales) - 1:
                    st.session_state['filtros'] = filtros_actuales[:i+1]
                    st.rerun()

# --- SECCIÓN DERECHA: SELECCIÓN DE COLUMNAS A MOSTRAR (NUEVO) ---
with col_salida:
    st.subheader("👁️ Proyección de datos")
    cols_a_mostrar = st.multiselect(
        "Elige qué columnas quieres ver en el resultado:",
        lista_columnas,
        placeholder="Si lo dejas vacío, se muestran todas",
        default=None
    )

# ---------------------------------------------------------
# 5. GENERACIÓN DE SQL
# ---------------------------------------------------------

# A) Construcción del SELECT (PROYECCIÓN)
if cols_a_mostrar:
    # Ponemos comillas dobles para evitar errores con espacios en nombres
    columnas_sql = ", ".join([f'"{c}"' for c in cols_a_mostrar])
    select_clause = f"SELECT {columnas_sql}"
else:
    select_clause = "SELECT *"

# B) Construcción del WHERE (FILTROS)
condiciones_sql = []
for i, filtro in enumerate(filtros_actuales):
    col_name = lista_columnas[filtro['index_col']]
    valor = filtro['valor']
    operador = filtro['op']
    
    if valor:
        val_clean = valor.replace("'", "")
        cond = f"\"{col_name}\" ILIKE '%{val_clean}%'"
        condiciones_sql.append(cond)
        
        if operador != "-" and i < len(filtros_actuales) - 1:
            if operador == "NOT":
                condiciones_sql.append("AND NOT")
            else:
                condiciones_sql.append(operador)

where_clause = " ".join(condiciones_sql)
base_query = f"{select_clause} FROM '{ruta_completa}'" # Usamos el select dinámico

if where_clause:
    query_generada = f"{base_query} WHERE {where_clause}"
else:
    query_generada = base_query

# ---------------------------------------------------------
# 6. ÁREA DE EJECUCIÓN MANUAL
# ---------------------------------------------------------
st.divider()
st.subheader("📝 Consulta SQL (Editable)")

c_limit, c_dummy = st.columns([1, 4])
with c_limit:
    limit_val = st.number_input("Límite de filas:", min_value=1, value=100, step=10)

default_query_text = f"{query_generada} LIMIT {limit_val}"

query_final = st.text_area(
    "Puedes ajustar la consulta manualmente antes de ejecutar:", 
    value=default_query_text,
    height=100
)

# ---------------------------------------------------------
# 7. EJECUCIÓN Y RESULTADOS
# ---------------------------------------------------------
if st.button("🚀 Ejecutar Consulta", type="primary"):
    try:
        # Ejecutamos la consulta
        df_res = con.execute(query_final).df()
        
        st.success(f"Resultados: {len(df_res)} filas.")
        
        # --- LÓGICA DE ENLACES (LINK COLUMN) ---
        column_config = {}
        
        # Recorremos las columnas del resultado para detectar URLs
        for col in df_res.columns:
            # Obtenemos el primer valor no nulo para chequear el formato
            first_val = df_res[col].dropna().iloc[0] if not df_res[col].dropna().empty else ""
            
            # Si parece una URL (empieza por http/https)
            if isinstance(first_val, str) and (first_val.startswith("http://") or first_val.startswith("https://")):
                column_config[col] = st.column_config.LinkColumn(
                    label=col,             # Cabecera de la columna
                    display_text=col,      # Texto visible: El nombre de la columna
                    help="Haz clic para abrir el enlace"
                )

        # Mostramos el dataframe con la configuración de enlaces aplicada
        st.dataframe(
            df_res, 
            use_container_width=True,
            column_config=column_config 
        )
        
        # Botón descarga
        if not df_res.empty:
            csv = df_res.to_csv(index=False).encode('utf-8')
            st.download_button("📥 Descargar CSV", csv, "consulta.csv", "text/csv")
            
    except Exception as e:
        st.error(f"Error en la consulta SQL: {e}")