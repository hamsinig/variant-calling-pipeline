# NA12878 Germline Variant Calling and Annotation

## Overview

A whole-exome sequencing (WES) germline variant-calling workflow using the NA12878 reference sample (SRA: SRR1611184).

The analysis covers read quality control, preprocessing, GRCh38 alignment, duplicate marking, base quality score recalibration, variant discovery, genotype assignment, hard filtering and functional annotation.

Detailed methodology and results are documented in [the analysis report](reports/NA12878-germline-variant-calling-report.md).

## Dataset

- Sample: NA12878 (HG001)
- SRA accession: SRR1611184
- Sequencing: Whole-exome sequencing
- Platform: Illumina HiSeq
- Reference genome: GRCh38
- Capture kit: SeqCap EZ Exome Library v3.0

## Workflow

1. Raw read quality assessment using FastQC.
2. Read preprocessing using fastp.
3. GRCh38 reference preparation and indexing.
4. Read alignment using BWA-MEM.
5. Duplicate marking using Picard.
6. Base quality score recalibration using GATK.
7. Germline variant discovery using GATK HaplotypeCaller.
8. Genotype assignment using GATK GenotypeGVCFs.
9. Variant extraction and hard filtering using GATK.
10. Functional annotation using SnpEff.
11. Exploratory candidate variant investigation.
12. Output and pipeline validation.

## Main results

- 94.90% of paired-end reads retained after preprocessing.
- 99.88% primary mapping rate.
- 56,744 genotyped variant records.
- 50,074 records passed the applied hard filters.
- 265 HIGH-impact SnpEff annotation entries (not necessarily unique variants).

These results are exploratory and do not establish clinical pathogenicity.

## Tools

BWA, SAMtools, GATK 4.7.0.0, FastQC, fastp, Picard, BCFtools, mosdepth, SnpEff 5.3a, Python, pandas, Matplotlib and Pillow.

## Repository structure

- `reports/`: analysis report and figures
- `scripts/`: Python analysis and plotting scripts
- `environment.yml`: Conda environment definition
- `data/`: input data (not tracked)
- `results/`: generated outputs (not tracked)
- `docs/`: supplementary documentation
- `logs/`: execution logs

## Reproducibility

The Conda environment provides the core command-line and Python dependencies. GATK 4.7.0.0 was installed separately as a JAR and requires Java.

The report documents the analysis commands and parameters. The original Picard read-group assignment command was not recovered and must be documented if the workflow is reconstructed.

## Limitations and future work

- This is a single-sample germline analysis, not somatic variant discovery.
- GIAB benchmarking against a truth set has not yet been performed.
- Hard-filtering thresholds are exploratory and require further evaluation.
- Candidate variant annotations require independent evidence and validation.

Future work includes formal GIAB benchmarking, workflow automation and documenting execution commands in reusable scripts.

## Status

The analysis report is completed. Repository-level workflow automation and reproducibility improvements remain in progress.
