The Science of Cellular Capacity – Quantifying Decision-Making Under Noise in Chlamydomonas reinhardtii Using Single-Cell Transcriptomics and Information Theory

Executive Summary

Cells are noisy information processors. In fluctuating environments, they must reliably decode external signals (nutrient availability, light cycles, stress) into stable phenotypic decisions (growth, division, stress response) despite molecular stochasticity. Bulk assays average away this heterogeneity; single-cell RNA-seq (scRNA-seq) reveals it. CellCap treats cellular transcriptomes as outputs of noisy communication channels and quantifies their information-processing capacity using mutual information (MI) and channel capacity. We use the landmark GSE157580 dataset (Ma et al., 2021) from Chlamydomonas reinhardtii—a powerful model alga—to build the first open-source AI stack that explores, optimizes, maps, and engineers this capacity. Integration of OmniPath signaling knowledge, KSG/MINE estimators, Blahut-Arimoto optimization, and Gemma 4-powered RAG + circuit design enables hypothesis generation and synthetic biology interventions (e.g., CRISPR circuits that maximize reliable signal transmission).

1. Biological Foundation: Why Chlamydomonas reinhardtii and GSE157580?
Chlamydomonas reinhardtii is a unicellular green alga and reference organism for photosynthetic eukaryotes, flagellar biology, and nutrient-stress responses. It exhibits clear decision-making: it senses iron/nitrogen availability, maintains diurnal rhythms even under constant light, and mounts coordinated transcriptional programs for photosynthesis, respiration, and stress.
GSE157580 (Ma et al., The Plant Cell, 2021) is the first large-scale scRNA-seq atlas of C. reinhardtii:

~60,000 single cells sequenced using 10x Genomics.
Two genotypes: cell-wall-intact (CC-1690) vs. cell-wall-deficient (CC-4533).
Three culture conditions: iron-replete (+Fe), iron-deficient (–Fe), nitrogen-deficient (–N).
Key discovery: Batch-culture heterogeneity is not primarily driven by genetic or environmental differences but by asynchronous endogenous diurnal cycle phases. Even in constant light, cells occupy different points along the ~24-hour transcriptional oscillator (Ma et al. identified ~10,000 rhythmic genes overlapping with bulk diurnal datasets from Zones et al. 2015 and Strenkert et al. 2019).
Stress signatures: Iron starvation upregulates FOX1, FTR1, IRT1/2, etc.; nitrogen starvation triggers chlorosis and lipid accumulation programs.
Diurnal modules: Cells cluster into “morning”, “midday”, “evening”, and “night” transcriptional states despite bulk synchrony assumptions being false.

This dataset is ideal for CellCap because diurnal phase acts as a natural “input signal,” stress acts as perturbation, and cell clusters/genotypes act as “outputs.” Heterogeneity = noise that cells must overcome or exploit.

2. Core Science: Information Theory Applied to Single-Cell Decision-Making
Cells operate far from equilibrium. Gene expression is stochastic (intrinsic noise from bursty transcription; extrinsic noise from cell-cycle/diurnal phase). Information theory provides the rigorous language to quantify how much reliable information a cell transmits.
Key definitions (Shannon, 1948; applied to biology by Tkačik & Bialek, 2016; Cheong et al., 2011):

Entropy $  H(X) = -\sum p(x) \log_2 p(x)  $: uncertainty in variable $  X  $.
Mutual Information $  I(X;Y) = H(X) - H(X|Y) = H(Y) - H(Y|X)  $: shared information between input $  X  $ (e.g., inferred diurnal phase or stress level) and output $  Y  $ (e.g., gene-expression state or phenotypic cluster). Measured in bits—the number of distinguishable input states a cell can resolve.
Channel Capacity $  C = \max_{p(x)} I(X;Y)  $: maximum reliable information rate over all possible input distributions $  p(x)  $. Computed numerically via the Blahut-Arimoto algorithm (Blahut 1972; Arimoto 1972), which iteratively optimizes input probabilities to achieve capacity.

Literature grounding in single-cell signaling:

Cheong et al. (2011) showed NF-κB signaling transmits ~1 bit (barely “on/off”).
Uda et al. (2013) and others found MAPK/ERK pathways transmit 1–2 bits per cell; population averaging drops this dramatically.
Recent work (e.g., Jetka et al. 2019; Thomas & Eckford 2016) shows single cells can resolve graded stimuli (>2 bits when trajectories are considered) while pooled data loses information due to asynchrony—exactly what GSE157580 demonstrates with diurnal phases.
Population heterogeneity can increase total information flow (Levchenko group; PNAS 2017): noise enables cells to sample different input ranges, raising collective capacity.

CellCap operationalizes this:

Inputs: Pseudotime along diurnal cycle (inferred via Scanpy), stress condition (–Fe/–N), genotype.
Outputs: Leiden clusters, module scores for photosynthetic/respiratory/stress genes, or continuous embeddings (PCA/UMAP).
Estimators: KSG (Kraskov-Stögbauer-Grassberger) for continuous MI; MINE (Mutual Information Neural Estimation) for high-dimensional transcriptomes.
Optimization: Blahut-Arimoto to find the “optimal input distribution” a cell should receive to maximize reliable decision-making (e.g., what diurnal-phase distribution maximizes stress-response fidelity?).

3. Computational Science in CellCap

Preprocessing (Scanpy pipeline in notebook): 10x matrix loading → gene filtering (min_cells=3) → normalization (target_sum=1e4) → log1p → PCA (50) → neighbors → UMAP → Leiden (res=0.8). This exactly reproduces the heterogeneity observed in Ma et al.
Diurnal phase scoring: Module scores on ~10k rhythmic genes (overlaps with Zones/Strenkert signatures).
Signaling layer: OmniPath database (Türei et al., 2016–present) provides curated ligand-receptor, protein-protein, and TF-target interactions (>100 resources). We map stress-response genes (e.g., iron regulon) onto signaling cascades and compute differential network degrees per cluster.
CRISPR engineering: Gemma 4 proposes circuits (knock-ins/outs of TFs, promoters, or feedback loops) that are then simulated (recompute MI after in-silico perturbation on AnnData). Goal: increase channel capacity (e.g., tighten diurnal synchrony or sharpen stress thresholds).

4. Hypotheses Enabled by CellCap

Diurnal asynchrony is adaptive noise that maximizes population-level information about fluctuating light/nutrients.
Stress reduces capacity (cells become “deaf” to other signals); optimal circuits restore it.
Cell-wall status modulates capacity via mechanosensing or volume regulation.

Expected outcomes: Quantified MI gains from CRISPR edits, ranked signaling bottlenecks, and Gemma 4-generated mechanistic explanations grounded in the data.
References (key subset)

Ma et al. (2021) Plant Cell 33:1042–1057 (GSE157580).
Cheong et al. (2011) Science.
Tkačik & Bialek (2016) Annu Rev Biophys.
Blahut-Arimoto algorithm implementations (RPG Group notebooks; Jetka et al. 2019 PLOS Comp Biol).
OmniPath (Türei et al., Nat Methods).