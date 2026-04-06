# src/visualization.py
# Funciones reutilizables para la visualización del análisis.

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

sns.set_theme(style='whitegrid', palette='muted', font_scale=1.1)

# Colores centralizados
COLORS         = {'yes': '#2ecc71', 'no': '#e74c3c'}
COLOR_POSITIVO = '#2ecc71'
COLOR_NEUTRO   = '#3498db'
COLOR_NEGATIVO = '#e74c3c'
COLOR_MEDIA    = 'red'


def plot_conversion_categorica(df, col, target='y_binary', figsize=(10, 5)):
    """
    Genera un barplot horizontal con la tasa de conversión por categoría.
    Las barras por encima de la media global aparecen en verde, el resto en azul.
    Incluye una línea vertical con la media global como referencia.
    """
    conv  = df.groupby(col)[target].mean().sort_values() * 100
    media = df[target].mean() * 100

    fig, ax = plt.subplots(figsize=figsize)
    colores = [COLOR_POSITIVO if v > media else COLOR_NEUTRO for v in conv.values]
    bars = ax.barh(conv.index, conv.values, color=colores, edgecolor='white')
    ax.axvline(media, color=COLOR_MEDIA, linestyle='--', alpha=0.7, label=f'Media: {media:.1f}%')
    ax.set_xlabel('Tasa de conversión (%)')
    ax.set_title(f'Conversión por {col}', fontweight='bold')
    ax.legend()
    for bar, val in zip(bars, conv.values):
        ax.text(val + 0.2, bar.get_y() + bar.get_height()/2,
                f'{val:.1f}%', va='center', fontsize=9)
    plt.tight_layout()
    plt.show()


def plot_boxplot_por_grupo(df, col_num, col_grupo='y', figsize=(8, 5)):
    """
    Genera un boxplot de una variable numérica segmentada por grupo.
    Los outliers extremos se ocultan para mejorar la lectura del gráfico.
    """
    grupos = df[col_grupo].unique()
    datos  = [df[df[col_grupo] == g][col_num].dropna() for g in grupos]

    fig, ax = plt.subplots(figsize=figsize)
    bp = ax.boxplot(datos, labels=grupos, patch_artist=True,
                    showfliers=False, medianprops={'color': 'black', 'linewidth': 2})
    for patch, g in zip(bp['boxes'], grupos):
        patch.set_facecolor(COLORS.get(str(g), COLOR_NEUTRO))
        patch.set_alpha(0.75)
    ax.set_title(f'{col_num} por {col_grupo}', fontweight='bold')
    ax.set_ylabel(col_num)
    plt.tight_layout()
    plt.show()


def plot_heatmap_correlacion(df, cols=None, figsize=(10, 8)):
    """
    Genera un heatmap triangular inferior de correlaciones entre variables numéricas.
    Usa una escala de color divergente centrada en 0 para facilitar la lectura.
    """
    if cols is None:
        cols = df.select_dtypes(include=[np.number]).columns.tolist()
    corr = df[cols].corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))

    fig, ax = plt.subplots(figsize=figsize)
    sns.heatmap(corr, mask=mask, annot=True, fmt='.2f',
                cmap='RdYlGn', center=0, vmin=-1, vmax=1,
                ax=ax, linewidths=0.5, cbar_kws={'shrink': 0.8})
    ax.set_title('Matriz de Correlación', fontweight='bold')
    plt.tight_layout()
    plt.show()


def plot_doble_eje(df, col_grupo, target='y_binary', orden=None, figsize=(12, 5)):
    """
    Genera un gráfico de doble eje con barras para la tasa de conversión
    y una línea para el volumen de contactos por grupo.
    Útil para comparar tendencia y volumen simultáneamente.
    """
    conv = df.groupby(col_grupo)[target].mean() * 100
    vol  = df.groupby(col_grupo).size()
    if orden:
        presentes = [x for x in orden if x in conv.index]
        conv = conv.reindex(presentes)
        vol  = vol.reindex(presentes)

    fig, ax1 = plt.subplots(figsize=figsize)
    ax2 = ax1.twinx()
    x = range(len(conv))
    ax1.bar(x, conv.values, color=COLOR_POSITIVO, alpha=0.75, label='Tasa conversión')
    ax2.plot(x, vol.values, 'o-', color=COLOR_NEGATIVO, linewidth=2, label='Volumen')
    ax1.set_xticks(x)
    ax1.set_xticklabels(conv.index, rotation=30)
    ax1.set_ylabel('Tasa de conversión (%)', color=COLOR_POSITIVO)
    ax2.set_ylabel('Número de contactos', color=COLOR_NEGATIVO)
    ax1.set_title(f'Conversión y Volumen por {col_grupo}', fontweight='bold')
    lines  = ax1.get_legend_handles_labels()[0] + ax2.get_legend_handles_labels()[0]
    labels = ax1.get_legend_handles_labels()[1] + ax2.get_legend_handles_labels()[1]
    ax1.legend(lines, labels)
    plt.tight_layout()
    plt.show()
