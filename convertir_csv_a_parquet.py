import duckdb
import os
import time

# --- CONFIGURACIÓN ---
archivo_csv = "Datos_2023_2025.csv"      # Archivo origen
archivo_parquet = "Datos_2023_2025.parquet" # Archivo destino
# ---------------------

print(f"🔄 Iniciando conversión de {archivo_csv} a formato Parquet...")
start_time = time.time()

# Conectamos a DuckDB en memoria
con = duckdb.connect()

try:
    con.sql(f"""
        COPY (SELECT * FROM '{archivo_csv}') 
        TO '{archivo_parquet}' 
        (FORMAT 'parquet', CODEC 'ZSTD')
    """)
    
    end_time = time.time()
    
    # Comprobación de tamaños
    size_csv = os.path.getsize(archivo_csv) / (1024 * 1024) # En MB
    size_parquet = os.path.getsize(archivo_parquet) / (1024 * 1024) # En MB
    reduccion = (1 - (size_parquet / size_csv)) * 100
    
    print("-" * 40)
    print(f"✅ ¡Éxito! Conversión terminada en {end_time - start_time:.2f} segundos.")
    print(f"📄 Tamaño CSV original:   {size_csv:.2f} MB")
    print(f"📦 Tamaño Parquet nuevo:  {size_parquet:.2f} MB")
    print(f"📉 Reducción de tamaño:   {reduccion:.2f}%")
    print("-" * 40)

except Exception as e:
    print(f"❌ Error: {e}")