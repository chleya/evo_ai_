# PTEAC Paper Submission Materials

**Project:** PTEAC: Bio-Evo-Cognitive AGI System with Phase Transition-Enabled Adaptive Cognition  
**Date:** February 5, 2026  
**Version:** 1.0

## Overview

This directory contains all materials for the PTEAC research paper submission, including the manuscript, supplementary data, figures, and generation scripts.

## Directory Structure

```
├── pteac_paper_draft.md          # Main manuscript (Markdown format)
├── submission_checklist.md        # Pre-submission checklist
├── generate_pdf.py                # PDF generation script (Python)
├── generate_pdf.sh                # PDF generation script (Bash)
├── figure_specifications.md       # Figure quality and specs
│
├── appendix_a_small_medium_test_results.csv  # Appendix A: Test data
├── appendix_b_experiment_config.csv         # Appendix B: Parameters
├── appendix_c_statistical_analysis.csv      # Appendix C: Statistics
│
├── figure1_phase_diagram.pdf/png    # Figure 1: Phase transitions
├── figure2_energy_completion.pdf/png # Figure 2: Energy analysis
├── figure3_generational_stability.pdf/png  # Figure 3: Population analysis
├── l5_mvp_results.png                # Preliminary results
├── real_task_comparison.png          # Task comparison
├── sel_visualization.png             # Strategy evolution
│
└── results/                          # Experimental results
    ├── phase1_results.json
    ├── phase2_results.json
    ├── phase2_easy_results.json
    ├── phase3/
    │   ├── cache_scenario/results.json
    │   ├── iot_scenario/results.json
    │   └── video_scenario/results.json
    ├── small_test/
    │   ├── data_summary.csv
    │   ├── history.json
    │   └── report.txt
    └── medium_test/
        ├── data_summary.csv
        ├── history.json
        └── report.txt
```

## Quick Start

### Generate PDF

**Option 1: Python (Recommended)**
```bash
# Install dependencies
pip install -r requirements.txt

# Generate PDF
python generate_pdf.py

# Generate LaTeX only
python generate_pdf.py --format=latex

# Generate HTML preview
python generate_pdf.py --format=html
```

**Option 2: Bash Script (Linux/macOS)**
```bash
# Make executable
chmod +x generate_pdf.sh

# Generate PDF
./generate_pdf.sh

# Install dependencies first
./generate_pdf.sh --install

# Generate HTML only
./generate_pdf.sh --html
```

**Option 3: Direct Pandoc**
```bash
pandoc pteac_paper_draft.md -o paper.pdf \
    --pdf-engine=pdflatex \
    -V geometry:"left=0.625in,right=0.625in,top=0.75in,bottom=0.75in"
```

### Prerequisites

- **Pandoc** (https://pandoc.org/installing.html)
- **LaTeX distribution:**
  - Windows: MiKTeX (https://miktex.org/)
  - macOS: MacTeX (https://www.tug.org/mactex/)
  - Linux: TeX Live (`apt install texlive-latex-base`)

## Manuscript Sections

1. **Abstract** - 250 words summarizing the system and key findings
2. **Introduction** - Background, contributions, paper structure
3. **PTEAC Architecture** - Core components and phase transitions
4. **Experimental Methodology** - Test configurations and metrics
5. **Results** - Energy effects, correlation, growth analysis
6. **Discussion** - Implications, limitations, reproducibility
7. **Conclusion** - Summary and future work
8. **Supplementary Materials** - Appendices A-C

## Key Findings

| Finding | Evidence | Significance |
|---------|----------|--------------|
| Energy Network Effect (8.65x) | Total Energy comparison | p < 0.01 |
| Rejection-Survival Correlation (r=-0.94) | Statistical analysis | p < 0.001 |
| Superlinear Growth (7.9x) | Population rate | Confirmed |
| 24h Autonomous Operation | Monitoring data | Stable |

## Supplementary Materials

### Appendix A: Test Results
Complete Small and Medium test data with time series measurements.

### Appendix B: Experiment Configuration
All hyperparameters, thresholds, and configuration parameters.

### Appendix C: Statistical Analysis
Summary statistics, significance tests, confidence intervals.

## Figures

High-quality figures are provided in both PNG (300 DPI) and PDF (vector) formats:

1. **Figure 1:** Phase transition diagram
2. **Figure 2:** Energy completion trajectories
3. **Figure 3:** Generational stability analysis

## Reproducibility

All experiments use documented random seeds for reproducibility:

| Experiment | Seed |
|-----------|------|
| Phase 1 | 42, 142, 242, 342, 442, 542, 642, 742, 842, 942 |
| Phase 2 Easy | 242 |
| Phase 3 | 342, 442, 542 |
| Small/Medium Tests | 642, 742 |

## Contact

For questions about this research, please contact the author through the submission system.

## License

Research materials provided for academic submission purposes.
