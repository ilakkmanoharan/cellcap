Quantifying and Engineering Cellular Decision-Making Capacity in Chlamydomonas reinhardtii Using Single-Cell Transcriptomics and Information Theory (GSE157580 Dataset)

Goal of this document: Provide a clear, self-contained, highly detailed explanation of the underlying science (Chlamydomonas biology + GSE157580 data), the exact data inputs/processing/analysis, the Blahut-Arimoto algorithm (with full mathematics and intuition), the information-theoretic pipeline, the outputs sought, and the simulations performed.

1. Executive Summary

Cells are noisy information processors. They must convert fluctuating environmental signals (light phase, nutrient levels) into reliable phenotypic decisions despite stochastic gene expression. CellCap treats single-cell transcriptomes as outputs of a noisy communication channel and uses information theory to quantify how much reliable information a cell population can transmit (measured in bits of mutual information and channel capacity).
The platform uses the landmark scRNA-seq dataset GSE157580 (Ma et al., 2021) from the model alga Chlamydomonas reinhardtii. CellCap implements a modular Python pipeline for preprocessing with Scanpy, feature engineering of biological inputs, empirical channel construction, mutual-information estimation, and channel-capacity optimization via the Blahut-Arimoto algorithm. In-silico CRISPR-style perturbations are then simulated to identify genetic interventions that increase capacity.

Key outputs sought:

Quantified channel capacity (bits of reliable decision-making) for different inputs (diurnal phase, stress) versus outputs (transcriptomic state).
Optimal input distributions that maximize reliability.
In-silico circuit simulations that increase capacity (e.g., tighter diurnal synchrony or sharper stress responses).


2. Explore Chlamydomonas Biology: The Model System

Chlamydomonas reinhardtii is a unicellular green alga and a premier model organism for:

Photosynthesis and chloroplast biology.
Flagellar motility and cell-cycle regulation.
Circadian/diurnal rhythms.
Nutrient stress responses (iron, nitrogen, sulfur).

Key biological processes relevant to CellCap:

Diurnal (circadian) rhythms: Even when grown in constant light, Chlamydomonas cells maintain an endogenous ~24-hour transcriptional oscillator. Thousands of genes (~10,000 identified in bulk studies) oscillate in phase-specific modules: morning (photosynthesis ramp-up), midday (peak metabolism), evening (preparation for dark), and night (respiration/storage).
Iron deficiency (–Fe): Cells arrest photosynthesis and division to conserve resources and strongly up-regulate high-affinity iron transporters (FOX1, FTR1, IRT1/2).
Nitrogen deficiency (–N): Triggers chlorosis, lipid accumulation, and a shared “economy mode” transcriptional program overlapping with iron stress.
Cell-wall status: Two genotypes (wall-intact CC-1690 versus wall-deficient CC-4533) differ in mechanosensing and volume regulation.

These processes create clear “decision points”: each cell must integrate light-phase and nutrient cues into coherent transcriptional outputs. Molecular noise—bursty transcription, cell-to-cell variability—makes transmission imperfect, exactly the scenario that information theory is designed to quantify.

3. The Data: GSE157580

Source: Gene Expression Omnibus (GEO) accession GSE157580 (Ma et al., The Plant Cell, 2021).
Experimental design:

Approximately 60,000 single cells captured via 10x Genomics Chromium.
Two genotypes: cell-wall-intact (CC-1690) and cell-wall-deficient (CC-4533).
Three culture conditions: iron-replete (+Fe), iron-deficient (–Fe), and nitrogen-deficient (–N).
Cultures grown in constant light, ensuring any observed diurnal variation is endogenous rather than driven by external light–dark cycles.
Raw output: multiple filtered_feature_bc_matrix folders contained inside a single GSE157580_RAW.tar archive.

Key biological findings (why this dataset is ideal for CellCap):

Bulk RNA-seq would average away heterogeneity.
Single-cell resolution reveals that the dominant source of transcriptional variation is endogenous diurnal cycle phase, not genotype or nutrient condition.
Individual cells occupy different points along the ~24-hour oscillator even in nominally synchronized bulk cultures.
Stress conditions are clearly separable but retain strong diurnal sub-structure.
This natural asynchrony constitutes biological noise that cells must either overcome or exploit for population-level robustness.

Data representation in CellCap terms:

Input (X): inferred diurnal phase (pseudotime or module score derived from rhythmic genes) + stress condition (categorical: +Fe/–Fe/–N) + genotype.
Output (Y): full transcriptomic state (or reduced representations: Leiden clusters, module scores for photosynthesis/respiration/stress pathways, PCA/UMAP coordinates).
The channel is inherently noisy due to stochastic gene expression and cell-to-cell phase differences.


4. How the Data Is Analyzed (CellCap Pipeline)

Raw data → AnnData object: 10x matrix loading → gene filtering (minimum 3 cells) → total-count normalization (target sum 10,000) → log1p transformation → PCA (50 components) → neighbor graph construction → UMAP embedding → Leiden clustering (resolution 0.8).
Feature engineering:
Diurnal module scores computed on a curated list of rhythmic genes (intersection of published bulk signatures).
Pseudotime inference along the diurnal cycle (via diffusion maps or PAGA).
Retention of condition and genotype metadata.

Channel definition: Inputs are discretized (e.g., 4–8 diurnal phase bins × 3 stress states) to construct an empirical transition matrix $  P(Y|X)  $; alternatively, continuous mutual-information estimators (KSG or MINE) are applied directly to high-dimensional transcriptomes.
Information-theoretic analysis: Computation of mutual information $  I(X;Y)  $ followed by channel-capacity optimization using the Blahut-Arimoto algorithm.
Engineering loop: In-silico gene perturbations (knock-out or over-expression) → recomputation of capacity → ranking of circuits by mutual-information gain.

Outputs sought:

Capacity value (bits): “This cell population can reliably distinguish up to 2.3 different input states.”
Optimal input distribution $  p^*(X)  $: “Maximum reliability is achieved when 40 % of cells occupy the morning phase, 30 % midday…”
Capacity gain after simulated edit: “Introduction of a negative-feedback loop on FOX1 increases capacity by 0.8 bits.”


5. The Science: Blahut-Arimoto Algorithm Explained

Channel capacity (Shannon, 1948) is defined as:
$$C = \max_{p(x)} I(X;Y) = \max_{p(x)} \sum_{x,y} p(x) \, p(y|x) \, \log_2 \frac{p(y|x)}{p(y)}$$
where the output marginal is $  p(y) = \sum_x p(x) \, p(y|x)  $.
For arbitrary discrete memoryless channels no closed-form solution exists. The Blahut-Arimoto algorithm (Blahut 1972; Arimoto 1972) is the standard iterative method that provably converges to the capacity-achieving input distribution $  p^*(x)  $.
Intuition: The algorithm alternately refines the input distribution $  p(x)  $ and an auxiliary distribution that encodes how “surprising” each output is under the current input. It effectively performs a constrained optimization that pushes probability mass toward input symbols that contribute most to mutual information.
Mathematical steps (for transition matrix $  Q = P(Y|X)  $ of shape $  |X| \times |Y|  $):

Initialize $  p^{(0)}(x)  $ uniformly: $  p^{(0)}(x_i) = 1/|X|  $.
For iteration $  t = 0, 1, \dots  $ until convergence:
Compute output marginal:$$p^{(t)}(y) = \sum_x p^{(t)}(x) \, Q(y|x)$$
Compute the “c-update” vector:$$c_i^{(t)} = \exp\left( \sum_y Q(y|i) \log_2 \frac{Q(y|i)}{p^{(t)}(y)} \right)$$
Update input distribution:$$p^{(t+1)}(x_i) = \frac{p^{(t)}(x_i) \cdot c_i^{(t)}}{\sum_j p^{(t)}(x_j) \cdot c_j^{(t)}}$$

At each step compute the current mutual information:$$I^{(t)} = \sum_{x,y} p^{(t)}(x) \, Q(y|x) \, \log_2 \frac{Q(y|x)}{p^{(t)}(y)}$$
Terminate when $  |I^{(t+1)} - I^{(t)}| < \epsilon  $ (typically $  \epsilon = 10^{-6}  $).

The converged value of $  I  $ is the channel capacity $  C  $, and the final $  p^*(x)  $ is the optimal input distribution.
Application in CellCap: The scRNA-seq channel is discretized (diurnal-phase bins → transcriptomic clusters) or handled with continuous approximations. The resulting capacity value provides a rigorous, quantitative measure of how reliably Chlamydomonas cells can transmit environmental information into transcriptional decisions.

6. Simulations Performed in CellCap

CellCap performs three classes of simulations:

Toy discrete channels (e.g., Binary Symmetric Channel) to validate the Blahut-Arimoto implementation and compare against known theoretical capacities.
Real-data channels extracted directly from the preprocessed GSE157580 AnnData object: inputs are phase–stress combinations; outputs are Leiden clusters or module scores. The empirical transition matrix $  Q  $ is built and fed into Blahut-Arimoto to obtain capacity and optimal input proportions.
In-silico CRISPR-style perturbations: Expression of selected genes (e.g., FOX1, core clock transcription factors) is set to zero (knock-out) or doubled (over-expression). The channel matrix is recomputed on the perturbed dataset and capacity is re-evaluated. The difference (ΔC) ranks candidate circuits by information gain.

Expected simulation outputs:

Numerical channel capacity (bits) with convergence diagnostics.
Bar charts of the optimal input distribution $  p^*(x)  $.
Before/after capacity-gain heatmaps or line plots for multiple candidate edits.

These simulations provide concrete, reproducible numbers that directly link biological interventions to measurable improvements in cellular decision-making reliability.

References (selected; full bibliography maintained in the project repository)

Ma et al. (2021) The Plant Cell 33:1042–1057 (GSE157580).
Blahut (1972) IEEE Trans. Inf. Theory.
Arimoto (1972) IEEE Trans. Inf. Theory.
Zones et al. (2015) Plant Cell.
Strenkert et al. (2019) Plant J.
Tkačik & Bialek (2016) Annu. Rev. Biophys.
Cheong et al. (2011) Science.

This white paper establishes the scientific foundation of CellCap. A separate, ready-to-run simulation notebook (implementing the exact Blahut-Arimoto function, real-data channel construction, perturbation analysis, and visualizations) is maintained independently in the project repository for direct execution.