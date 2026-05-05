import scanpy as sc
from pathlib import Path

def load_adata():
    path = Path("data/processed/adata_gse157580.h5ad")
    return sc.read_h5ad(path)
