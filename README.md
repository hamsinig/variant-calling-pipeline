# NA12878 Germline Variant Calling and Annotation

## Overview

A single-sample whole-exome sequencing (WES) analysis of the NA12878 (HG001) reference sample, using SRA accession `SRR1611184`.

The project covers read quality assessment, preprocessing, GRCh38 alignment, duplicate marking, base quality score recalibration (BQSR), germline variant discovery, genotype assignment, hard filtering and functional annotation.

The analysis also includes exploratory investigation of selected high-impact variant annotations.

Detailed methodology, parameters, results and references are available in the [analysis report](reports/NA12878-germline-variant-calling-report.md).

## Dataset

| Attribute | Description |
|---|---|
| Sample | NA12878 (HG001) |
| SRA accession | SRR1611184 |
| Sequencing | Whole-exome sequencing |
| Platform | Illumina HiSeq |
| Reference genome | GRCh38 |
| Capture kit | SeqCap EZ Exome Library v3.0 |

## Workflow

1. Raw read quality assessment using FastQC.
2. Read preprocessing using fastp.
3. GRCh38 reference preparation and indexing.
4. Read alignment using BWA-MEM.
5. Duplicate marking using Picard.
6. Base quality score recalibration using GATK.
7. Germline variant discovery using GATK HaplotypeCaller.
8. Genotype assignment using GATK GenotypeGVCFs.
9. Variant extraction and hard filtering.
10. Functional annotation using SnpEff.
11. Exploratory candidate variant investigation.
12. Output validation and review.

## Main results

| Metric | Result |
|---|---:|
| Paired-end reads retained after preprocessing | 94.90% |
| Primary mapping rate | 99.88% |
| Genotyped variant records | 56,744 |
| Records passing hard filters | 50,074 |
| HIGH-impact SnpEff annotation entries | 265 |

HIGH-impact annotation entries are not necessarily unique variants and do not establish clinical pathogenicity.

## Tools

BWA, SAMtools, GATK 4.7.0.0, FastQC, fastp, Picard, BCFtools, mosdepth, SnpEff, Python, pandas, Matplotlib and Pillow.

## Repository structure

```text
variant-calling-pipeline/
├── config/
│   ├── mixed_variant_regions.tsv
│   └── spanning_deletion_regions.tsv
├── docs/
│   └── REPRODUCIBILITY.md
├── envs/
│   └── variant-calling-macos-arm64.txt
├── reports/
│   ├── figures/
│   └── NA12878-germline-variant-calling-report.md
├── scripts/
│   ├── compare_fastqc.py
│   └── plot_mapq_distribution.py
├── environment.yml
├── .gitignore
└── README.md
```

Large sequencing inputs, reference resources and intermediate analysis outputs are stored externally and are not tracked in Git.

## Reproducibility

The repository provides:

- A Conda environment specification (`environment.yml`).
- An explicit Apple Silicon environment snapshot (`envs/variant-calling-macos-arm64.txt`).
- Variant extraction configuration files.
- Python scripts for regenerating the FastQC comparison and MAPQ figures.
- A detailed reproducibility guide documenting pipeline commands and expected outputs.

GATK 4.7.0.0 is distributed separately as a JAR and requires Java.

The Picard read-group fields were recovered from the BAM header. The `AddOrReplaceReadGroups` command was reconstructed and successfully rerun on 22 December 2026.

The complete workflow has not yet been independently rerun end to end. Historical commands, reconstructed commands and successfully rerun steps are distinguished in the reproducibility documentation.

## Limitations and future work

- This is a single-sample germline analysis, not somatic variant discovery.
- GIAB benchmarking against a truth set has not yet been performed.
- Hard-filtering thresholds are exploratory and require further evaluation.
- Candidate variant annotations require independent evidence and validation.
- The workflow is currently documented as manual commands rather than an automated Snakemake or Nextflow pipeline.

Future work includes formal GIAB benchmarking, workflow automation, additional validation and broader reproducibility testing.

## Status

The analysis and scientific report are complete. Repository-level workflow automation and end-to-end reproducibility improvements remain in progress.
