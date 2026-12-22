# Reproducing the NA12878 Analysis

## Data locations

Large sequencing files, reference resources and intermediate results
are stored outside Git on an external SSD.

Set the data directory:

    export DATA="/Volumes/ghamsini/Hamsini_Documents/variant-calling-data"

This path is specific to the original workstation.

## Environment

Create and activate the Conda environment:

    conda env create -f environment.yml
    conda activate variant-calling

GATK 4.7.0.0 was installed separately as a JAR and requires Java.
Set the GATK variable to the actual JAR location before running GATK.

## FastQC comparison figures

Required inputs: raw and trimmed FastQC ZIP files under results/qc/raw/
and results/qc/trimmed/.

Regenerate both figures:

    python scripts/compare_fastqc.py

Outputs:
- reports/figures/fastqc_comparison_R1.png
- reports/figures/fastqc_comparison_R2.png

## MAPQ distribution figure

The MAPQ CSV was extracted from SAMtools statistics using:

    awk '$1 == "MAPQ" { print $2 "," $3 }' "$DATA/results/SRR1611184.stats.txt" > "$DATA/results/SRR1611184_mapq_distribution.csv"

Regenerate the figure:

    python scripts/plot_mapq_distribution.py "$DATA/results/SRR1611184_mapq_distribution.csv"

Output: reports/figures/SRR1611184_mapq_distribution.png

The CSV contains 61 rows for MAPQ scores 0 through 60.

## Full analysis

The complete methodology, parameters, results and references are
documented in reports/NA12878-germline-variant-calling-report.md.

The original Picard read-group assignment command was not recovered.
This guide therefore does not claim that the entire workflow can
currently be rerun end to end.

## Reproducibility status

- FastQC comparison figures: regenerated successfully.
- MAPQ distribution figure: regenerated successfully.
- Analysis report: committed.
- Large inputs and intermediate files: stored externally.
- Full workflow automation: in progress.
- GIAB benchmarking: future work; not yet performed.
