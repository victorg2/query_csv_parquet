# 🏛️ PLASCP Data Explorer

A high-performance data exploration tool designed to handle large datasets (such as Public Sector Contracting Platform data) without consuming excessive RAM. Built with **Streamlit** and **DuckDB**.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Streamlit](https://img.shields.io/badge/Streamlit-1.31%2B-FF4B4B)
![DuckDB](https://img.shields.io/badge/DuckDB-0.10%2B-yellow)

## 🚀 Key Features

* **Zero-RAM Load:** Uses DuckDB to query large CSV or Parquet files directly from disk (OLAP) without loading them entirely into memory.
* **Dynamic Query Builder:** Visually build complex SQL queries using a clean interface with `AND`, `OR`, and `NOT` logic.
* **Column Projection:** Select exactly which columns you want to view in the results.
* **Smart Links:** Automatically detects URLs in the results and converts them into clickable links named after the column header.
* **SQL Inspector:** View and manually edit the generated SQL query for advanced usage.
* **Export:** Download filtered results to CSV.

## 📦 Installation

1.  **Clone the repository:**
    ```bash
    git clone [https://github.com/victorg2/query_csv_parquet.git](https://github.com/victorg2/query_csv_parquet.git)
    cd query_csv_parquet
    ```

2.  **Install dependencies:**
    Make sure you have Python installed. Then run:
    ```bash
    pip install -r requirements.txt
    ```

    *If you don't have a `requirements.txt`, create one with:*
    ```text
    streamlit
    duckdb
    pandas
    openpyxl
    ```

3.  **Add your Data:**
    Place your `.csv` or `.parquet` file in the root directory (e.g., `Datos_2023_2025.parquet`).

## 🛠️ Usage

### Running the App
Execute the following command in your terminal:

```bash
streamlit run explorador.py