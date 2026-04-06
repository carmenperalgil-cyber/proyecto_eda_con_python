# src/data_cleaning.py
# Funciones de limpieza y transformación para los datasets del proyecto.

import pandas as pd
import numpy as np

MESES_ES_EN = {
    'enero': 'january', 'febrero': 'february', 'marzo': 'march',
    'abril': 'april', 'mayo': 'may', 'junio': 'june',
    'julio': 'july', 'agosto': 'august', 'septiembre': 'september',
    'octubre': 'october', 'noviembre': 'november', 'diciembre': 'december'
}


def cargar_bank(filepath, verbose=True):
    """
    Carga el dataset principal desde un archivo Excel.
    Devuelve un DataFrame con todos los registros sin modificar.
    """
    df = pd.read_excel(filepath)
    if verbose:
        print(f"Cargado {filepath}: {df.shape[0]} filas, {df.shape[1]} columnas")
    return df


def cargar_customers(filepath, verbose=True):
    """
    Carga las 3 hojas del Excel de clientes (2012, 2013, 2014)
    y las concatena en un único DataFrame añadiendo la columna año_entrada.
    """
    xls = pd.ExcelFile(filepath)
    hojas = []
    for hoja in xls.sheet_names:
        df_h = pd.read_excel(xls, sheet_name=hoja)
        df_h['año_entrada'] = int(hoja)
        hojas.append(df_h)
    df = pd.concat(hojas, ignore_index=True)
    if verbose:
        print(f"Cargado {filepath}: {df.shape[0]} filas ({len(xls.sheet_names)} hojas)")
    return df


def normalizar_numerico_escala(serie, umbral=100):
    """
    Convierte una serie con formato mixto a float correcto.
    Valores como 4857 se interpretan como 4.857 (estaban en milésimas).
    Valores como '4,86' se convierten a 4.86.
    Si el valor no es convertible devuelve np.nan en lugar de lanzar un error.
    """
    def conv(val):
        if pd.isna(val):
            return np.nan
        try:
            f = float(str(val).strip().replace(',', '.'))
            return round(f / 1000, 3) if f > umbral else f
        except (ValueError, TypeError):
            return np.nan
    return serie.apply(conv)


def normalizar_coma_decimal(serie):
    """
    Convierte strings con coma decimal a float.
    Ejemplo: '-36,4' -> -36.4
    Si el valor no es convertible devuelve np.nan en lugar de lanzar un error.
    """
    def conv(val):
        if pd.isna(val):
            return np.nan
        try:
            return float(str(val).strip().replace(',', '.'))
        except (ValueError, TypeError):
            return np.nan
    return serie.apply(conv)


def parsear_fecha_es(fecha_str):
    """
    Convierte fechas escritas en español a datetime.
    Ejemplo: '2-agosto-2019' -> 2019-08-02
    Devuelve NaT si la conversión falla.
    """
    if pd.isna(fecha_str):
        return pd.NaT
    s = str(fecha_str).lower()
    for es, en in MESES_ES_EN.items():
        s = s.replace(es, en)
    try:
        return pd.to_datetime(s, format='%d-%B-%Y')
    except Exception:
        return pd.NaT


def limpiar_bank(df, verbose=True):
    """
    Pipeline completo de limpieza y transformación para bank-additional.xlsx.

    Pasos aplicados:
    1. Elimina la columna Unnamed: 0, que es un índice duplicado sin valor analítico.
    2. Normaliza columnas numéricas con formato mixto (euribor_3m, cons.price.idx, cons.conf.idx).
    3. Renombra columnas con puntos para evitar problemas de acceso por atributo.
    4. Convierte fechas en español a datetime y extrae mes y año de contacto.
    5. Estandariza columnas categóricas a minúsculas usando isinstance para no convertir
       nulos reales en el string 'nan', lo que impediría detectarlos con fillna().
    6. Crea la variable objetivo binaria y_binary (1=yes, 0=no).
    7. Imputa nulos numéricos con la mediana, más robusta que la media ante outliers.
       Imputa nulos categóricos con la moda, valor más frecuente de cada categoría.
       Se prioriza conservar el mayor número posible de registros evitando eliminar filas.
    """
    df = df.copy()

    # 1. Eliminar columna índice duplicada (sin valor analítico)
    df.drop(columns=['Unnamed: 0'], errors='ignore', inplace=True)

    # 2. Normalizar columnas numéricas con formato mixto
    df['euribor_3m']      = normalizar_numerico_escala(df['euribor_3m'])
    df['cons.price.idx'] = normalizar_numerico_escala(df['cons.price.idx'])
    df['cons.conf.idx']  = normalizar_coma_decimal(df['cons.conf.idx'])

    # 3. Renombrar columnas con puntos
    df.rename(columns={
        'emp.var.rate':   'emp_var_rate',
        'cons.price.idx': 'cons_price_idx',
        'cons.conf.idx':  'cons_conf_idx'
    }, inplace=True)

    # 4. Convertir fechas en español y extraer mes y año
    df['date'] = df['date'].apply(parsear_fecha_es)
    df['contact_month']      = df['date'].dt.month
    df['contact_month_name'] = df['date'].dt.strftime('%b').str.lower()
    df['contact_year']       = df['date'].dt.year

    # 5. Estandarizar categóricas a minúsculas
    # Se usa isinstance en lugar de astype(str) para preservar los nulos reales.
    # Si se usara astype(str), los nulos se convertirían en el string 'nan'
    # y fillna() no los detectaría en el paso de imputación.
    cols_str = ['job', 'marital', 'education', 'contact', 'poutcome', 'y']
    for col in cols_str:
        if col in df.columns:
            df[col] = df[col].apply(lambda x: x.lower().strip() if isinstance(x, str) else x)

    # 6. Variable objetivo binaria
    df['y_binary'] = df['y'].map({'yes': 1, 'no': 0})

    # 7. Imputar nulos
    # Numéricas: mediana (más robusta que la media ante outliers)
    for col in ['age', 'euribor_3m', 'cons_price_idx']:
        med = df[col].median()
        n = df[col].isnull().sum()
        df[col] = df[col].fillna(med)
        if verbose and n > 0:
            print(f"  {col}: {n} nulos imputados con mediana {med:.3f}")

    # Categóricas: moda (valor más frecuente de cada columna)
    for col in ['job', 'marital', 'education', 'default', 'housing', 'loan']:
        n = df[col].isnull().sum()
        if n > 0:
            moda = df[col].mode()[0]
            df[col] = df[col].fillna(moda)
            if verbose:
                print(f"  {col}: {n} nulos imputados con moda '{moda}'")

    if verbose:
        print(f"Bank limpio: {df.shape}")
    return df


def limpiar_customers(df, verbose=True):
    """
    Limpieza básica del dataset de clientes.
    Estandariza nombres de columnas y convierte la fecha de alta a datetime.
    """
    df = df.copy()
    df.columns = [c.lower() for c in df.columns]
    df.drop(columns=['unnamed: 0'], errors='ignore', inplace=True)
    df['dt_customer'] = pd.to_datetime(df['dt_customer'], errors='coerce')
    if verbose:
        print(f"Customers limpio: {df.shape}")
    return df


def merge_datasets(df_bank, df_customers, verbose=True):
    """
    Une bank y customers por ID de cliente mediante LEFT JOIN.
    Se usa LEFT JOIN para conservar todos los registros del dataset principal,
    incluso si no tienen correspondencia en customers.
    Valida que las columnas de unión existan antes de ejecutar el merge.
    """
    if 'id_' not in df_bank.columns:
        raise ValueError("df_bank no contiene la columna 'id_'")
    if 'id' not in df_customers.columns:
        raise ValueError("df_customers no contiene la columna 'id'")

    df_m = pd.merge(df_bank, df_customers, left_on='id_', right_on='id', how='left')
    pct = df_m['income'].notna().mean() * 100
    if verbose:
        print(f"Merge completado: {df_m.shape}")
        print(f"  {pct:.1f}% de registros con correspondencia en customers")
        print(f"  Un 100% indica que todos los clientes del banco tienen datos demograficos.")
    return df_m
