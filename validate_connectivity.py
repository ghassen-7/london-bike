"""Quick validation test for connectivity analysis outputs."""
import pandas as pd
import numpy as np
from scipy import sparse
import os

print("=" * 80)
print("Connectivity Analysis - Validation Test")
print("=" * 80)

# Check outputs directory
outputs = 'outputs'
files_to_check = [
    'A_data.npz',
    'station_index_mapping.csv',
    'stations_enriched.csv',
    'top_hubs_out_degree.csv',
    'top_hubs_in_degree.csv',
]

print("\n1. Checking output files...")
for f in files_to_check:
    path = os.path.join(outputs, f)
    exists = os.path.exists(path)
    size = os.path.getsize(path) if exists else 0
    status = "✓" if exists else "✗"
    print(f"   {status} {f:<40} {size/1024:>8.1f} KB")

# Load data
print("\n2. Loading data...")
A = sparse.load_npz(os.path.join(outputs, 'A_data.npz'))
mapping = pd.read_csv(os.path.join(outputs, 'station_index_mapping.csv'))
stations = pd.read_csv(os.path.join(outputs, 'stations_enriched.csv'))

print(f"   ✓ A matrix: {A.shape} (nnz={A.nnz})")
print(f"   ✓ Mapping: {mapping.shape}")
print(f"   ✓ Stations: {stations.shape}")

# Validation checks
print("\n3. Validation checks...")

# Check 1: Matrix dimensions
assert A.shape[0] == A.shape[1], "Matrix not square"
print(f"   ✓ Matrix is square: {A.shape[0]}×{A.shape[1]}")

# Check 2: Stations alignment
assert len(stations) == A.shape[0], f"Stations ({len(stations)}) != A shape ({A.shape[0]})"
print(f"   ✓ Stations align with matrix: {len(stations)} rows = {A.shape[0]} indices")

# Check 3: Index continuity
expected_indices = set(range(len(stations)))
actual_indices = set(stations['index'].values)
assert expected_indices == actual_indices, "Index gaps detected"
print(f"   ✓ Indices are continuous: 0-{len(stations)-1}")

# Check 4: station_id uniqueness
assert mapping['station_id'].nunique() == len(mapping), "Duplicate station_ids in mapping"
print(f"   ✓ Station IDs unique in mapping: {len(mapping)} stations")

# Check 5: Missing coordinates
missing_coords = stations[stations['latitude'].isna()]
print(f"   ✓ Stations with missing coords: {len(missing_coords)} ({100*len(missing_coords)/len(stations):.1f}%)")

# Check 6: Matrix stats
total_weight = A.sum()
avg_weight = np.mean(A.data) if len(A.data) > 0 else 0
print(f"   ✓ Matrix stats:")
print(f"      - Total weight: {total_weight:.0f}")
print(f"      - Avg edge weight: {avg_weight:.2f}")
print(f"      - Sparsity: {1 - A.nnz/(A.shape[0]**2):.4f}")

# Sample data
print("\n4. Sample data...")
print(f"\n   First 3 stations:")
for _, row in stations.head(3).iterrows():
    print(f"      index={int(row['index']):3d} sid={int(row['station_id']):4d} {row['station_name']:<40}")

print(f"\n   Missing coordinate stations:")
for _, row in missing_coords.head(3).iterrows():
    print(f"      index={int(row['index']):3d} sid={int(row['station_id']):4d} {row['station_name']:<40}")

print("\n" + "=" * 80)
print("✓ All validation checks passed!")
print("=" * 80)
