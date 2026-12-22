# Reproducing the NA12878 Analysis

## Data locations

Large sequencing files, reference resources and intermediate results
are stored outside Git on an external SSD.

Set the data directory:

    export DATA="/path/to/variant-calling-data"
export REF="$DATA/reference/GRCh38/Homo_sapiens_assembly38.fasta"
export BED="$DATA/reference/SeqCap_v3/SeqCap_EZ_Exome_v3_hg38_primary_targets.bed"

This path is specific to the original workstation.

## Environment

Create and activate the Conda environment:

    conda env create -f environment.yml
    conda activate variant-calling

GATK 4.7.0.0 must be installed separately as a JAR. Java 21 is required.

Configure Java and the GATK JAR path:

    export JAVA_HOME="$CONDA_PREFIX/lib/jvm"
    export PATH="$JAVA_HOME/bin:$PATH"
    export GATK_JAR="/path/to/gatk-package-4.7.0.0-local.jar"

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

## Stage 9: Variant extraction

The genotyped VCF is split into four groups before filtering.

Ensure `GATK_JAR`, `DATA` and `REF` are set before running these commands.

Extract SNPs:

    java -jar "$GATK_JAR" SelectVariants \
      -R "$REF" \
      -V "$DATA/results/SRR1611184.genotyped.vcf.gz" \
      --select-type-to-include SNP \
      -O "$DATA/results/SRR1611184.snps.vcf.gz"

Extract indels:

    java -jar "$GATK_JAR" SelectVariants \
      -R "$REF" \
      -V "$DATA/results/SRR1611184.genotyped.vcf.gz" \
      --select-type-to-include INDEL \
      -O "$DATA/results/SRR1611184.indels.vcf.gz"

Extract mixed SNP/INDEL records using the verified region list:

    bcftools view \
      --regions-overlap 0 \
      -R config/mixed_variant_regions.tsv \
      -Oz \
      -o "$DATA/results/SRR1611184.mixed_variants.vcf.gz" \
      "$DATA/results/SRR1611184.genotyped.vcf.gz"

Extract spanning-deletion records:

    bcftools view \
      --regions-overlap 0 \
      -R config/spanning_deletion_regions.tsv \
      -Oz \
      -o "$DATA/results/SRR1611184.spanning_deletions.vcf.gz" \
      "$DATA/results/SRR1611184.genotyped.vcf.gz"

Index the extracted VCFs:

    for file in "$DATA"/results/SRR1611184.{snps,indels,mixed_variants,spanning_deletions}.vcf.gz; do
      bcftools index -f "$file"
    done

Expected record counts:
- SNP: 49,327
- INDEL: 7,387
- Mixed: 21
- Spanning deletions: 9

These counts describe the original analysis outputs.


## Stage 9: Variant filtering

Filtering was performed with GATK VariantFiltration 4.7.0.0.
Missing annotation values were not evaluated as failures.

### SNP filtering

    java -jar "$GATK_JAR" VariantFiltration \
      -R "$REF" \
      -V "$DATA/results/SRR1611184.snps.vcf.gz" \
      --filter-expression "QD < 2.0" \
      --filter-expression "FS > 60.0" \
      --filter-expression "SOR > 3.0" \
      --filter-expression "MQ < 40.0" \
      --filter-expression "MQRankSum < -12.5" \
      --filter-expression "ReadPosRankSum < -8.0" \
      --filter-name LowQD \
      --filter-name HighFS \
      --filter-name HighSOR \
      --filter-name LowMQ \
      --filter-name LowMQRankSum \
      --filter-name LowReadPosRankSum \
      --missing-values-evaluate-as-failing false \
      -O "$DATA/results/SRR1611184.snps.filtered.vcf.gz"

### Indel filtering

    java -jar "$GATK_JAR" VariantFiltration \
      -R "$REF" \
      -V "$DATA/results/SRR1611184.indels.vcf.gz" \
      --filter-expression "QD < 2.0" \
      --filter-expression "FS > 200.0" \
      --filter-expression "SOR > 10.0" \
      --filter-expression "ReadPosRankSum < -20.0" \
      --filter-name LowQD \
      --filter-name HighFS \
      --filter-name HighSOR \
      --filter-name LowReadPosRankSum \
      --missing-values-evaluate-as-failing false \
      -O "$DATA/results/SRR1611184.indels.filtered.vcf.gz"

### Mixed-variant filtering

The mixed records were provisionally filtered using the SNP thresholds.

    java -jar "$GATK_JAR" VariantFiltration \
      -R "$REF" \
      -V "$DATA/results/SRR1611184.mixed_variants.vcf.gz" \
      --filter-expression "QD < 2.0" \
      --filter-expression "FS > 60.0" \
      --filter-expression "SOR > 3.0" \
      --filter-expression "MQ < 40.0" \
      --filter-expression "MQRankSum < -12.5" \
      --filter-expression "ReadPosRankSum < -8.0" \
      --filter-name LowQD \
      --filter-name HighFS \
      --filter-name HighSOR \
      --filter-name LowMQ \
      --filter-name LowMQRankSum \
      --filter-name LowReadPosRankSum \
      --missing-values-evaluate-as-failing false \
      -O "$DATA/results/SRR1611184.mixed_variants.filtered.vcf.gz"

### Spanning-deletion filtering

The spanning-deletion records were provisionally filtered using the indel thresholds.

    java -jar "$GATK_JAR" VariantFiltration \
      -R "$REF" \
      -V "$DATA/results/SRR1611184.spanning_deletions.vcf.gz" \
      --filter-expression "QD < 2.0" \
      --filter-expression "FS > 200.0" \
      --filter-expression "SOR > 10.0" \
      --filter-expression "ReadPosRankSum < -20.0" \
      --filter-name LowQD \
      --filter-name HighFS \
      --filter-name HighSOR \
      --filter-name LowReadPosRankSum \
      --missing-values-evaluate-as-failing false \
      -O "$DATA/results/SRR1611184.spanning_deletions.filtered.vcf.gz"


## Stage 9: Combining filtered variants

The four filtered VCFs were concatenated with bcftools 1.24.
The original command used the `-a` option to allow records with
the same position across input files.

    bcftools concat -a -Oz \
      -o "$DATA/results/SRR1611184.combined.unsorted.vcf.gz" \
      "$DATA/results/SRR1611184.snps.filtered.vcf.gz" \
      "$DATA/results/SRR1611184.indels.filtered.vcf.gz" \
      "$DATA/results/SRR1611184.mixed_variants.filtered.vcf.gz" \
      "$DATA/results/SRR1611184.spanning_deletions.filtered.vcf.gz"

Sort the concatenated VCF:

    bcftools sort \
      -Oz \
      -o "$DATA/results/SRR1611184.combined.filtered.vcf.gz" \
      "$DATA/results/SRR1611184.combined.unsorted.vcf.gz"

Index the sorted VCF:

    bcftools index -f "$DATA/results/SRR1611184.combined.filtered.vcf.gz"

The concatenation command was recovered from the original VCF header.
The sorting command is documented as a reconstructed operation.

## Stage 10: Variant annotation

Variants were annotated using SnpEff 5.3a and the
`GRCh38.mane.1.2.ensembl` database.

    set -o pipefail
    snpEff -v \
      -stats "$DATA/results/SRR1611184.snpeff_summary.html" \
      GRCh38.mane.1.2.ensembl \
      "$DATA/results/SRR1611184.combined.filtered.vcf.gz" \
      | bgzip -c > "$DATA/results/SRR1611184.annotated.vcf.gz"

    bcftools index -f "$DATA/results/SRR1611184.annotated.vcf.gz"

The SnpEff version and database were recovered from the
annotated VCF header.

## Full analysis

The complete methodology, parameters, results and references are
documented in reports/NA12878-germline-variant-calling-report.md.

The read-group fields were recovered from the BAM header. The AddOrReplaceReadGroups command was reconstructed and successfully rerun on 22 December 2026. Read-group fields: ID=SRR1611184, LB=NA12878_WES, PL=ILLUMINA, PU=SRR1611184, SM=NA12878.
This guide therefore does not claim that the entire workflow can
currently be rerun end to end.

## Reproducibility status

- FastQC comparison figures: regenerated successfully.
- MAPQ distribution figure: regenerated successfully.
- Analysis report: committed.
- Large inputs and intermediate files: stored externally.
- Full workflow automation: in progress.
- GIAB benchmarking: future work; not yet performed.
