import pandas as pd
import os
import math

# --- CONFIGURACIÓN ---
nombre_archivo_excel = 'Datos_2023_2025.xlsx'  # <--- PON AQUÍ EL NOMBRE DE TU ARCHIVO
dividir_archivo = False       # False si solo quieres UN archivo CSV
filas_por_parte = 40000

# ---------------------

def convertir_excel():
    if not os.path.exists(nombre_archivo_excel):
        print(f"ERROR: No encuentro el archivo '{nombre_archivo_excel}'")
        return

    print(f"--> Cargando '{nombre_archivo_excel}' en memoria...")
    
    try:
        # Cargamos el Excel
        # df = pd.read_excel(nombre_archivo_excel, engine='openpyxl')
        df = pd.read_excel(nombre_archivo_excel, engine='openpyxl', sheet_name='Licitaciones')
        
        total_filas = len(df)
        print(f"--> ¡Cargado! El archivo tiene {total_filas} filas.")

        if dividir_archivo:
            # Lógica para dividir en varios CSVs
            num_partes = math.ceil(total_filas / filas_por_parte)
            print(f"--> Se crearán {num_partes} archivos CSV separados.")

            nombre_base = os.path.splitext(nombre_archivo_excel)[0]

            for i in range(num_partes):
                inicio = i * filas_por_parte
                fin = (i + 1) * filas_por_parte
                
                subset = df.iloc[inicio:fin]
                
                nombre_salida = f"{nombre_base}_parte_{i+1}.csv"
                subset.to_csv(nombre_salida, index=False, encoding='utf-8')
                print(f"    [OK] Creado: {nombre_salida}")
        else:
            # Lógica para un solo CSV
            nombre_salida = os.path.splitext(nombre_archivo_excel)[0] + ".csv"
            print(f"--> Guardando todo en {nombre_salida}...")
            df.to_csv(nombre_salida, index=False, encoding='utf-8')
            
        print("\n--> ¡Proceso terminado con éxito!")

    except Exception as e:
        print(f"\nERROR: Ocurrió un problema: {e}")

if __name__ == "__main__":
    convertir_excel()
    
    
    