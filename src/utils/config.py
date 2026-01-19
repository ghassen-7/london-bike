"""Configuration du projet: chemins et paramètres par défaut."""
from pathlib import Path

# Détection du répertoire racine du projet (2 niveaux au-dessus de src/utils)
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# Chemins alternatifs: priorité à /mnt/data (convention Docker), fallback aux fichiers locaux
def _choose(remote: str, local: Path) -> str:
    r = Path(remote)
    if r.exists():
        return str(r)
    if local.exists():
        return str(local)
    # retourner remote par défaut (les loaders lèveront une erreur si absent)
    return str(r)

DATA_PATHS = {
    "JOURNEYS": _choose("/mnt/data/journeys.csv", PROJECT_ROOT / "journeys.csv"),
    "STATIONS": _choose("/mnt/data/stations.csv", PROJECT_ROOT / "stations.csv"),
    "A_NPY": _choose("/mnt/data/A_npy.npy", PROJECT_ROOT / "A_npy.npy"),
    "A_NPZ": _choose("/mnt/data/A_npz.npz", PROJECT_ROOT / "A_npz.npz"),
    "MU_Z": _choose("/mnt/data/mu_z.npy", PROJECT_ROOT / "mu_z.npy"),
}

# Reproductibilité
SEED = 42

# Paramètres par défaut
EDGE_QUANTILE = 0.99
N_COMPONENTS = 50
K_RANGE = range(2, 11)
