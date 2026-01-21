import pandas as pd

archivo = 'Datos_2023-2025.xlsx'

print(f"Leyendo nombres de pestañas de {archivo}...")
xls = pd.ExcelFile(archivo, engine='openpyxl')
print("\n--- TUS PESTAÑAS SON: ---")
print(xls.sheet_names)