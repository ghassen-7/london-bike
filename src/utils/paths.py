import os
from typing import Union


def mkdir_p(path: Union[str, bytes]) -> str:
    """Create directory path if it does not exist. Retourne le chemin."""
    os.makedirs(path, exist_ok=True)
    return os.fspath(path)
