"""Visualisations EDA en matplotlib. Les fonctions sauvent les figures sur disque.

Titres et labels en français.
"""
import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def _ensure_dir(path):
    os.makedirs(os.path.dirname(path), exist_ok=True)


def plot_duration_distribution(df: pd.DataFrame, outpath: str):
    _ensure_dir(outpath)
    durations = df['duration'].dropna()
    plt.figure(figsize=(8,4))
    plt.hist(durations, bins=100, log=True, color='C0')
    plt.xlabel('Durée (secondes)')
    plt.ylabel('Effectif (échelle log)')
    plt.title('Distribution des durées des trajets')
    plt.tight_layout()
    plt.savefig(outpath)
    plt.close()


def plot_trips_by_hour(df: pd.DataFrame, outpath: str):
    _ensure_dir(outpath)
    counts = df['hour_bin'].dropna().astype(int).value_counts().sort_index()
    plt.figure(figsize=(8,4))
    plt.plot(counts.index, counts.values, marker='o')
    plt.xlabel('Heure de la journée')
    plt.ylabel('Nombre de trajets')
    plt.title('Nombre de trajets par heure')
    plt.tight_layout()
    plt.savefig(outpath)
    plt.close()


def plot_trips_by_dayofweek(df: pd.DataFrame, outpath: str):
    _ensure_dir(outpath)
    counts = df['day_of_week'].dropna().astype(int).value_counts().sort_index()
    plt.figure(figsize=(8,4))
    plt.bar(counts.index, counts.values, color='C1')
    plt.xlabel('Jour de la semaine (0=Lundi)')
    plt.ylabel('Nombre de trajets')
    plt.title('Nombre de trajets par jour de la semaine')
    plt.tight_layout()
    plt.savefig(outpath)
    plt.close()


def plot_heatmap_day_hour(df: pd.DataFrame, outpath: str):
    _ensure_dir(outpath)
    pivot = df.pivot_table(index='day_of_week', columns='hour_bin', values='duration', aggfunc='count', fill_value=0)
    plt.figure(figsize=(12,6))
    plt.imshow(pivot.values, aspect='auto', cmap='viridis')
    plt.colorbar(label='Nombre de trajets')
    plt.xlabel('Heure')
    plt.ylabel('Jour de la semaine')
    plt.title('Carte thermique: nombre de trajets par jour et heure')
    plt.xticks(ticks=np.arange(pivot.shape[1]), labels=pivot.columns)
    plt.yticks(ticks=np.arange(pivot.shape[0]), labels=pivot.index)
    plt.tight_layout()
    plt.savefig(outpath)
    plt.close()


def plot_top_stations_bar(counts_df: pd.DataFrame, outpath: str, title: str, n: int = 20):
    _ensure_dir(outpath)
    top = counts_df.sort_values('trips', ascending=False).head(n)
    plt.figure(figsize=(10,6))
    plt.barh(top['station_name'][::-1], top['trips'][::-1], color='C2')
    plt.xlabel('Nombre de trajets')
    plt.title(title)
    plt.tight_layout()
    plt.savefig(outpath)
    plt.close()
