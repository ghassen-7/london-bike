# EDA Summary
Generated at 2026-01-19T11:30:48.030910Z

- N_TOTAL: 1048575
- N_FINAL: 1046982
- N_UNMATCHED: 16108
- Median duration: 840 sec
- 95th percentile duration: 3180 sec
- % trips on weekend: 17.7%

## Observations
- voir figures dans figs/

    # --- Distance vs durée ---
    if 'distance_km' in merged.columns and 'duration' in merged.columns:
        df_dist = merged[['distance_km', 'duration']].dropna()
        df_dist = df_dist[(df_dist['distance_km'] > 0) & (df_dist['duration'] > 0)]
        # durée en minutes déjà gérée dans le plot
        q99 = df_dist['duration'].quantile(0.99)
        df_dist_filtered = df_dist[df_dist['duration'] <= q99].copy()
        dist_csv_path = os.path.join(tables_dir, 'distance_vs_duration.csv')
        df_dist_filtered.to_csv(dist_csv_path, index=False)
        plot_distance_vs_duration(df_dist_filtered, os.path.join(figs_dir, '07_distance_vs_duration.png'), log_scale=False)
    else:
        logger.warning('distance_km or duration column missing; skipping distance vs duration analysis')

    # --- Long tail station usage ---
    # station_usage_df déjà calculé plus haut (stations_usage)
    station_usage_df = stations_usage.copy()
    station_usage_df = station_usage_df.sort_values('trips_total', ascending=False).reset_index(drop=True)
    station_usage_df['rank'] = station_usage_df['trips_total'].rank(method='first', ascending=False)
    # plot log-log
    import matplotlib.pyplot as plt
    plt.figure(figsize=(8,6))
    plt.plot(
        np.log10(station_usage_df['rank']),
        np.log10(station_usage_df['trips_total'] + 1),  # +1 pour éviter log(0)
        marker='o', linestyle='none', alpha=0.5
    )
    plt.xlabel('log10(Rang de la station)')
    plt.ylabel('log10(Nombre total de trajets + 1)')
    plt.title('Distribution long tail de l\'usage des stations')
    plt.tight_layout()
    long_tail_fig_path = os.path.join(figs_dir, '08_station_usage_long_tail.png')
    plt.savefig(long_tail_fig_path)
    plt.close()

    # --- Vérification des fichiers attendus ---
    expected_files = [
        os.path.join(figs_dir, '07_distance_vs_duration.png'),
        os.path.join(figs_dir, '08_station_usage_long_tail.png'),
        os.path.join(tables_dir, 'distance_vs_duration.csv'),
    ]
    for f in expected_files:
        if not os.path.exists(f):
            logger.warning(f"Fichier attendu manquant : {f}")
        else:
            logger.info(f"Fichier généré : {f}")
