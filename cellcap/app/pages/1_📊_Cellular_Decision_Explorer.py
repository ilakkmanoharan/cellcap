import streamlit as st
import matplotlib.pyplot as plt
import scanpy as sc

st.title("📊 Cellular Decision Explorer")
adata = sc.read_h5ad("data/processed/adata_gse157580.h5ad")
st.write(f"Loaded {adata.shape[0]:,} cells × {adata.shape[1]:,} genes")

col1, col2 = st.columns(2)
with col1:
    sc.pl.umap(adata, color="leiden", show=False)
    st.pyplot(plt.gcf())
    plt.close()
with col2:
    sc.pl.umap(adata, color="sample", show=False)
    st.pyplot(plt.gcf())
    plt.close()

st.success("✅ Full explorer wired up – ready for Gemma 4 RAG chat")
