# src/analysis.py
# Funciones reutilizables para el análisis descriptivo del dataset.

import pandas as pd
import numpy as np


def tasa_conversion(df, col, target='y_binary'):
    """
    Calcula el total de registros, conversiones y tasa de conversión
    por cada categoría de la columna indicada.
    Devuelve un DataFrame ordenado de mayor a menor tasa.
    """
    return (
        df.groupby(col)[target]
          .agg(total='count', conversiones='sum')
          .assign(tasa_pct=lambda x: (x['conversiones'] / x['total'] * 100).round(1))
          .sort_values('tasa_pct', ascending=False)
    )


def correlacion_con_target(df, target='y_binary'):
    """
    Calcula la correlación de todas las variables numéricas con la variable objetivo.
    Devuelve una Serie ordenada por valor absoluto de mayor a menor.
    """
    cols_num = df.select_dtypes(include=[np.number]).columns
    corr = df[cols_num].corr()[target].drop(target, errors='ignore')
    return corr.reindex(corr.abs().sort_values(ascending=False).index)


def segmentar_edad(df, col='age'):
    """
    Añade la columna age_group con grupos de edad predefinidos.
    Grupos: <25, 25-34, 35-44, 45-54, 55-64, 65+
    """
    bins   = [0, 25, 35, 45, 55, 65, 120]
    labels = ['<25', '25-34', '35-44', '45-54', '55-64', '65+']
    df = df.copy()
    df['age_group'] = pd.cut(df[col], bins=bins, labels=labels, right=False)
    return df


def estadisticas_por_grupo(df, col_num, col_grupo='y'):
    """
    Devuelve estadísticas descriptivas de una variable numérica
    segmentada por los valores de col_grupo.
    """
    return df.groupby(col_grupo)[col_num].describe().round(2)


def resumen_nulos(df):
    """
    Devuelve un DataFrame con el número y porcentaje de nulos
    por columna, ordenado de mayor a menor. Excluye columnas sin nulos.
    """
    nulos = df.isnull().sum()
    pct   = (nulos / len(df) * 100).round(1)
    return (
        pd.DataFrame({'nulos': nulos, '%': pct})
          .query('nulos > 0')
          .sort_values('nulos', ascending=False)
    )


def detectar_outliers_iqr(df, col, factor=3.0):
    """
    Detecta outliers extremos en una columna numérica usando el método IQR.
    El factor por defecto es 3.0 para detectar solo casos muy extremos.
    Devuelve un diccionario con los límites inferior y superior,
    el número de outliers detectados y su porcentaje sobre el total.
    """
    Q1, Q3 = df[col].quantile(0.25), df[col].quantile(0.75)
    IQR    = Q3 - Q1
    mask   = (df[col] < Q1 - factor * IQR) | (df[col] > Q3 + factor * IQR)
    return {
        'lower': Q1 - factor * IQR,
        'upper': Q3 + factor * IQR,
        'n_outliers': int(mask.sum()),
        'porcentaje': round(mask.mean() * 100, 2)
    }
