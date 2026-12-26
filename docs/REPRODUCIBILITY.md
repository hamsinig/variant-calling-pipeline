# Reproducibility Guide: NA12878 Germline Variant Calling

## 1. Scope and reproducibility status

This document describes the computational environment, input resources, commands, parameters and expected outputs for the NA12878 whole-exome sequencing (WES) analysis.

- Sample: NA12878 (HG001)
- SRA accession: `SRR1611184`
- Reference genome: GRCh38
- Capture kit: SeqCap EZ Exome Library v3.0
- GATK version: 4.7.0.0

The analysis was performed on an Apple Silicon Mac using an external SSD for sequencing data, reference resources and intermediate files.

**Reproducibility note:** The complete workflow has not been independently rerun end to end. This guide distinguishes historical commands and results from reconstructed commands and successfully rerun operations. Expected outputs are historical analysis results, not a guarantee that every command has been retested in a clean environment.

The complete methodology, scientific interpretation, detailed results and references are documented in [`reports/NA12878-germline-variant-calling-report.md`](../reports/NA12878-germline-variant-calling-report.md).

## 2. Repository contents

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

Large sequencing files, reference resources and intermediate results are stored outside Git. The repository contains the analysis report, configuration files, environment specifications and figure-generation scripts.

## 3. External data layout

The original analysis used an external SSD. The following directory layout is assumed:

```text
variant-calling-data/
├── raw/
├── trimmed/
├── reference/
│   ├── GRCh38/
│   └── SeqCap_v3/
├── known_sites/
├── results/
│   ├── qc/
│   ├── figures/
│   └── ...
└── tmp/
```

The paths below are examples for the original workstation. Change `DATA` to the location of your own data directory.

```bash
export DATA="/path/to/variant-calling-data"

export REF="$DATA/reference/GRCh38/Homo_sapiens_assembly38.fasta"

export HAPLOTYPECALLER_BED="$DATA/reference/SeqCap_v3/SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed"

export MOSDEPTH_BED="$DATA/reference/SeqCap_v3/SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed"
```

Create the required output directories if they do not already exist:

```bash
mkdir -p \
  "$DATA/trimmed" \
  "$DATA/results/qc/raw" \
  "$DATA/results/qc/trimmed" \
  "$DATA/results/qc/fastp" \
  "$DATA/results" \
  "$DATA/tmp"
```

The two BED variables are intentionally explicit. The primary-chromosomes BED contains 241,745 intervals, whereas the broader primary-targets BED contains 241,932 intervals, including 187 intervals on additional contigs. The analysis report identifies the primary-chromosomes BED for HaplotypeCaller and Mosdepth.

## 4. Software environment

### 4.1 Conda environment

The repository provides two environment records:

- `environment.yml`: readable Conda dependency specification.
- `envs/variant-calling-macos-arm64.txt`: explicit package-build snapshot for Apple Silicon (`osx-arm64`).

Create and activate the environment using:

```bash
conda env create -f environment.yml
conda activate variant-calling
```

The explicit package file records a platform-specific environment and can be used to recreate that recorded package set on a compatible Apple Silicon system:

```bash
conda create --name variant-calling-locked \
  --file envs/variant-calling-macos-arm64.txt
```

The environment files and the currently active environment may differ. In particular, the active environment inspected on 26 December 2026 reported SAMtools 1.25, BCFtools 1.25, Mosdepth 0.3.3 and SnpEff 5.4.0c. The explicit lock file records SAMtools 1.24, BCFtools 1.24, Mosdepth 0.3.14 and SnpEff 5.3.0a.

Do not assume that the active environment exactly reproduces the historical analysis environment. Record the versions actually used when rerunning any stage.

### 4.2 GATK and Java

GATK 4.7.0.0 was installed separately as a JAR. Java 21 is required.

Set the Java and JAR paths:

```bash
export JAVA_HOME="$CONDA_PREFIX/lib/jvm"
export PATH="$JAVA_HOME/bin:$PATH"

export GATK_JAR="/path/to/gatk-package-4.7.0.0-local.jar"
```

Use the JAR directly:

```bash
java -jar "$GATK_JAR" --version
```

The commands in this guide use `java -jar "$GATK_JAR"` for GATK operations.

### 4.3 Record software versions

Before reproducing the analysis, record the installed versions:

```bash
python --version
java -version
bwa 2>&1 | head -n 3
samtools --version
bcftools --version
fastqc --version
fastp --version
mosdepth --version
picard -version
snpEff -version
```

The historical report and output headers should be consulted when identifying the versions used for the original results. A current environment listing is not proof of historical execution.

## 5. Reference resources

### 5.1 GRCh38 reference genome

The analysis used the Broad Institute GATK GRCh38 reference:

`Homo_sapiens_assembly38.fasta`

Original download source:

```text
https://storage.googleapis.com/gcp-public-data--broad-references/hg38/v0/Homo_sapiens_assembly38.fasta
```

The recorded SHA-256 checksum is:

```text
93157a161863464c9435062fd67c173fdaf99cb8b32f1455018361387ffa5564
```

Verify the downloaded or existing reference:

```bash
shasum -a 256 "$REF"
```

The checksum was reverified against the external SSD reference file on 26 December 2026.

### 5.2 Reference indexes

The reference directory contains:

- BWA indexes: `.amb`, `.ann`, `.bwt`, `.pac`, `.sa`
- SAMtools FASTA index: `.fai`
- GATK sequence dictionary: `.dict`

These files must correspond to the same reference FASTA used for alignment and variant calling.

The existing indexes were verified by file presence. Their original generation commands and execution history were not independently recovered.

### 5.3 SeqCap EZ Exome v3 target regions

The target-region resources are stored under:

```text
reference/SeqCap_v3/
```

The directory contains:

- `SeqCap_EZ_Exome_v3_hg19_primary_targets.bb`
- `SeqCap_EZ_Exome_v3_hg19_primary_targets.bed`
- `hg19ToHg38.over.chain.gz`
- `SeqCap_EZ_Exome_v3_hg38_primary_targets.bed`
- `SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed`
- `SeqCap_EZ_Exome_v3_unmapped.bed`

The original BED was lifted from hg19 to hg38 and restricted to primary chromosomes.

Recorded interval counts:

| Resource | Intervals |
|---|---:|
| Original hg19 target BED | 242,232 |
| Lifted hg38 target BED | 241,932 |
| Unmapped intervals | 300 |
| Primary-chromosome hg38 BED | 241,745 |

The primary-targets and primary-chromosomes BED files are not interchangeable. The former includes additional contigs; the latter is restricted to chromosomes 1–22, X and Y.

### 5.4 BQSR known-sites resources

The following GRCh38 known-sites VCFs and Tabix indexes were present:

```text
known_sites/
├── Homo_sapiens_assembly38.dbsnp138.vcf.gz
├── Homo_sapiens_assembly38.dbsnp138.vcf.gz.tbi
├── Mills_and_1000G_gold_standard.indels.hg38.vcf.gz
└── Mills_and_1000G_gold_standard.indels.hg38.vcf.gz.tbi
```

Both VCFs are used as known-sites resources during base quality score recalibration.

## 6. Provenance conventions

Commands and operations in this guide should be interpreted using these distinctions:

- **Historical:** documented in the original analysis records or supported by historical output.
- **Reconstructed:** recreated from available outputs, headers, parameters or recorded results when the original command was unavailable.
- **Rerun and verified:** executed again successfully on the current workstation, with the date stated where known.

The presence of an output file does not by itself establish the exact command or software version originally used.

## 7. Stage 1 — Raw read quality assessment

Raw paired-end reads were obtained from SRA accession `SRR1611184`.

Input files:

```text
raw/
├── SRR1611184_1.fastq
└── SRR1611184_2.fastq
```

FastQC was used to assess raw read quality.

Command:

```bash
fastqc -t 4 \
  --outdir "$DATA/results/qc/raw" \
  "$DATA/raw/SRR1611184_1.fastq" \
  "$DATA/raw/SRR1611184_2.fastq"
```

Expected output files:

```text
results/qc/raw/
├── SRR1611184_1_fastqc.html
├── SRR1611184_1_fastqc.zip
├── SRR1611184_2_fastqc.html
└── SRR1611184_2_fastqc.zip
```

Recorded input characteristics:

| Metric | Result |
|---|---:|
| Reads per mate | 63,635,601 |
| Read length | 100 bp |
| Approximate bases per mate | 6.3 Gbp |
| GC content | 43% |

Both raw FastQC reports passed 9 of 11 modules. Warnings were reported for per-sequence GC content and sequence duplication. R2 showed a more pronounced decline in quality towards the 3′ end.

**Verification:** FastQC 0.13.0 was successfully rerun on 26 December 2026. The regenerated reports were written to `results/qc/raw/`.

## 8. Stage 2 — Read preprocessing

Paired-end reads were processed using fastp 1.4.0.

The preprocessing configuration used tail trimming, a four-base sliding window, a minimum mean quality of 20 and a minimum retained read length of 50 bp.

Command:

```bash
fastp \
  -i "$DATA/raw/SRR1611184_1.fastq" \
  -I "$DATA/raw/SRR1611184_2.fastq" \
  -o "$DATA/trimmed/SRR1611184_1.trimmed.fastq.gz" \
  -O "$DATA/trimmed/SRR1611184_2.trimmed.fastq.gz" \
  --cut_tail \
  --cut_tail_window_size 4 \
  --cut_tail_mean_quality 20 \
  -l 50 \
  -w 4 \
  -h "$DATA/results/qc/fastp/SRR1611184_fastp.html" \
  -j "$DATA/results/qc/fastp/SRR1611184_fastp.json"
```

Recorded preprocessing results:

| Metric | Result |
|---|---:|
| Input reads per mate | 63,635,601 |
| Retained reads per mate | 60,390,667 |
| Retained read percentage | 94.90% |
| Reads failed for low quality | 347,774 |
| Reads with excessive Ns | 108,450 |
| Reads too short | 6,033,022 |
| Adapter-trimmed reads | 178,840 |
| Adapter bases removed | 5,337,046 |

Post-trimming quality:

| Metric | R1 | R2 |
|---|---:|---:|
| Q20 | 98.4672% | 97.9715% |
| Q30 | 93.7105% | 92.38% |
| Q40 | 35.7048% | 34.1975% |

Additional recorded metrics:

- Estimated duplication: 15.2793%.
- Insert-size peak: approximately 169 bp.
- Runtime: approximately 1,145 seconds.

The trimmed FASTQ files were compressed and stored under `trimmed/`.

Post-trimming FastQC reports were generated under `results/qc/trimmed/`. The comparison figures show improvement in terminal read quality, particularly for R2. Sequence-level duplication estimates remained broadly unchanged; these estimates are not equivalent to PCR duplicate measurements.

## 9. Stage 3 — GRCh38 reference preparation

The analysis used the Broad Institute GATK GRCh38 reference FASTA described in Section 5.

The original download source and checksum are documented above. The reference file was approximately 3.0 GB and contained 3,366 FASTA sequence records.

The reference resources present in the analysis directory include:

- GRCh38 FASTA.
- BWA index files.
- SAMtools `.fai` index.
- GATK sequence dictionary.
- SeqCap EZ Exome v3 target-region resources.
- dbSNP 138 known-sites VCF.
- Mills and 1000G gold-standard indel known-sites VCF.

The reference FASTA checksum was verified against the recorded SHA-256 on 26 December 2026.

**Provenance limitation:** The reference files and indexes are present, but the original index-generation command history was not fully recovered. This guide therefore records the resources used without claiming that every index was regenerated during the current verification.

## 10. Stage 4 — Read alignment and target coverage

### 10.1 BWA-MEM alignment

Trimmed paired-end reads were aligned against the GRCh38 reference using BWA-MEM.

Command:

```bash
bwa mem -t 4 \
  "$REF" \
  "$DATA/trimmed/SRR1611184_1.trimmed.fastq.gz" \
  "$DATA/trimmed/SRR1611184_2.trimmed.fastq.gz" \
  > "$DATA/results/SRR1611184.sam"
```

### 10.2 Coordinate sorting

The SAM output was converted to coordinate-sorted BAM using SAMtools.

```bash
samtools sort \
  -@ 4 \
  -m 2G \
  -O BAM \
  -o "$DATA/results/SRR1611184.sorted.bam" \
  "$DATA/results/SRR1611184.sam"
```

Validate and index the BAM:

```bash
samtools quickcheck -v "$DATA/results/SRR1611184.sorted.bam"

samtools index -@ 4 \
  "$DATA/results/SRR1611184.sorted.bam"
```

Generate alignment statistics:

```bash
samtools flagstat \
  "$DATA/results/SRR1611184.sorted.bam" \
  > "$DATA/results/SRR1611184.flagstat.txt"

samtools stats \
  "$DATA/results/SRR1611184.sorted.bam" \
  > "$DATA/results/SRR1611184.stats.txt"
```

### 10.3 Alignment results

Recorded alignment metrics:

| Metric | Result |
|---|---:|
| Total alignment records | 121,172,931 |
| Primary records | 120,781,334 |
| Primary mapped records | 120,630,939 |
| Primary unmapped records | 150,395 |
| Primary mapping rate | 99.88% |
| Properly paired primary records | 119,287,554 |
| Properly paired percentage | 98.76% |
| Supplementary records | 391,597 |

Additional alignment characteristics:

- Mean insert size: 234.8 bp.
- Insert-size standard deviation: 33.6 bp.
- Average read length: 98 bp.
- Average base quality: 36.6.
- MAPQ 0 records: 16,330,356.
- MAPQ 60 records: 94,340,141.

### 10.4 Target coverage with Mosdepth

Target coverage was calculated using Mosdepth 0.3.14 and the primary-chromosomes BED file.

Command:

```bash
mosdepth \
  -t 4 \
  --by "$MOSDEPTH_BED" \
  --thresholds 1,10,20,30 \
  "$DATA/results/SRR1611184_exome" \
  "$DATA/results/SRR1611184.sorted.bam"
```

Recorded target coverage:

| Metric | Result |
|---|---:|
| Mean target coverage | 97.97× |
| Target bases | 63,504,140 |
| Target bases at least 1× | 98.71% |
| Target bases at least 10× | 94.20% |
| Target bases at least 20× | 89.32% |
| Target bases at least 30× | 82.08% |
| Zero-coverage intervals | 974 |
| Zero-coverage interval percentage | 0.40% |

The coverage calculation was performed on the coordinate-sorted BAM before duplicate marking. PCR duplicates may therefore contribute to the reported coverage estimates.

### 10.5 MAPQ distribution figure

The MAPQ distribution was extracted from the SAMtools statistics file:

```bash
awk '$1 == "MAPQ" {
    print $2 "," $3
}' "$DATA/results/SRR1611184.stats.txt" \
  > "$DATA/results/SRR1611184_mapq_distribution.csv"
```

Generate the figure:

```bash
python scripts/plot_mapq_distribution.py \
  "$DATA/results/SRR1611184_mapq_distribution.csv"
```

The CSV contains 61 rows, corresponding to MAPQ scores 0 through 60.

Tracked figure:

```text
reports/figures/SRR1611184_mapq_distribution.png
```
## 11. Stage 5 — Duplicate marking

PCR and optical duplicate reads were identified using Picard MarkDuplicates 2.20.4.

Input: coordinate-sorted BAM from Stage 4.

Command:

```bash
picard MarkDuplicates \
  I="$DATA/results/SRR1611184.sorted.bam" \
  O="$DATA/results/SRR1611184.dedup.bam" \
  M="$DATA/results/SRR1611184.duplicate_metrics.txt" \
  CREATE_INDEX=true \
  VALIDATION_STRINGENCY=STRICT \
  TMP_DIR="$DATA/tmp"
```

Recorded results:

| Metric | Result |
|---|---:|
| Records processed | 121,025,721 |
| Duplicates marked | 23,503,061 |
| Duplicate percentage | 19.4834% |
| Optical duplicate clusters | 0 |
| Estimated library size | 133,951,550 |
| Runtime | 47 minutes 29 seconds |

The duplicate-marked BAM was approximately 8.0 GB.

**Important:** Duplicate reads were marked, not removed. Picard's default `REMOVE_DUPLICATES=false` behaviour was retained.

The output BAM passed `samtools quickcheck`. The duplicate count in the alignment statistics agreed with the Picard metrics.

## 12. Stage 6 — Base quality score recalibration

Base quality score recalibration (BQSR) was performed using GATK 4.7.0.0.

### 12.1 Read-group assignment

The original BWA-MEM alignment did not contain the read-group information required by GATK BQSR.

The read-group fields were recovered from the BAM header:

| Field | Value |
|---|---|
| RGID | SRR1611184 |
| RGLB | NA12878_WES |
| RGPL | ILLUMINA |
| RGPU | SRR1611184 |
| RGSM | NA12878 |

The platform unit (`RGPU`) uses the SRA accession as a practical identifier because the original flowcell and lane information was unavailable.

The following command was reconstructed from the recovered read-group metadata and successfully rerun on 22 December 2026:

```bash
picard AddOrReplaceReadGroups \
  I="$DATA/results/SRR1611184.dedup.bam" \
  O="$DATA/results/SRR1611184.rg.bam" \
  RGID=SRR1611184 \
  RGLB=NA12878_WES \
  RGPL=ILLUMINA \
  RGPU=SRR1611184 \
  RGSM=NA12878 \
  SORT_ORDER=coordinate \
  CREATE_INDEX=true \
  VALIDATION_STRINGENCY=STRICT
```

This generated a coordinate-sorted BAM with the required read-group metadata.

### 12.2 BaseRecalibrator

The known-sites resources used were:

- `Homo_sapiens_assembly38.dbsnp138.vcf.gz`
- `Mills_and_1000G_gold_standard.indels.hg38.vcf.gz`

Command:

```bash
java -jar "$GATK_JAR" BaseRecalibrator \
  -R "$REF" \
  -I "$DATA/results/SRR1611184.rg.bam" \
  --known-sites "$DATA/known_sites/Homo_sapiens_assembly38.dbsnp138.vcf.gz" \
  --known-sites "$DATA/known_sites/Mills_and_1000G_gold_standard.indels.hg38.vcf.gz" \
  -O "$DATA/results/SRR1611184.recal.table"
```

Recorded results:

- 121,172,931 records processed.
- 83,933,754 reads recalibrated.
- 37,239,177 reads filtered from recalibration.
- Recalibration table size: approximately 842 KB.

Reads excluded from recalibration included those with mapping quality zero and duplicate reads.

### 12.3 ApplyBQSR

The recalibration table was applied to the read-group BAM:

```bash
java -jar "$GATK_JAR" ApplyBQSR \
  -R "$REF" \
  -I "$DATA/results/SRR1611184.rg.bam" \
  --bqsr-recal-file "$DATA/results/SRR1611184.recal.table" \
  -O "$DATA/results/SRR1611184.recal.bam"
```

The resulting recalibrated BAM contained 121,172,931 alignment records and was approximately 9.8 GB.

Validate and index:

```bash
samtools quickcheck -v "$DATA/results/SRR1611184.recal.bam"

samtools index -@ 4 \
  "$DATA/results/SRR1611184.recal.bam"
```

**Provenance:** The read-group command was successfully rerun. The BQSR commands above use the recovered historical inputs and parameters, expressed using the explicit GATK JAR invocation. This normalised invocation should not be interpreted as proof that the exact shell command was originally executed in this form.

## 13. Stage 7 — Germline variant discovery

GATK HaplotypeCaller 4.7.0.0 was used to identify germline variants and generate a genomic VCF (GVCF).

The recalibrated BAM was used as input.

The analysis report identifies the primary-chromosomes BED as the target interval resource.

Set the Java memory option:

```bash
export JAVA_TOOL_OPTIONS="-Xmx6g"
```

Command:

```bash
java -jar "$GATK_JAR" HaplotypeCaller \
  -R "$REF" \
  -I "$DATA/results/SRR1611184.recal.bam" \
  -L "$HAPLOTYPECALLER_BED" \
  -ERC GVCF \
  --native-pair-hmm-threads 4 \
  -O "$DATA/results/SRR1611184.g.vcf.gz"
```

The `-ERC GVCF` option requests reference-confidence output, retaining variant records and reference-confidence blocks for subsequent genotyping.

Recorded results:

| Metric | Result |
|---|---:|
| Regions processed | 377,460 |
| Reads processed | 96,183,101 |
| GVCF output size | Approximately 65 MB |

The GVCF contained the sample `NA12878`, reference-confidence blocks and `<NON_REF>` alleles.

**BED provenance note:** The report's input table names `SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed`. The original command used the variable `$BED`, and its exact historical shell value was not independently recovered. The explicit variable in this guide reflects the BED identified in the report.

## 14. Stage 8 — Genotype assignment

GATK GenotypeGVCFs 4.7.0.0 was used to assign genotypes from the single-sample GVCF.

Command:

```bash
java -jar "$GATK_JAR" GenotypeGVCFs \
  -R "$REF" \
  -V "$DATA/results/SRR1611184.g.vcf.gz" \
  -O "$DATA/results/SRR1611184.genotyped.vcf.gz"
```

Recorded results:

| Metric | Result |
|---|---:|
| GVCF records/regions processed | 4,125,508 |
| Runtime | Approximately 1.70 minutes |
| Genotyped VCF size | Approximately 2.9 MB |
| Genotyped variant records | 56,744 |

Variant type distribution:

| Variant type | Records |
|---|---:|
| SNP | 49,256 |
| INDEL | 7,361 |
| SNP,OVERLAP | 71 |
| INDEL,OVERLAP | 35 |
| SNP,INDEL | 21 |
| **Total** | **56,744** |

The overlap and mixed categories are retained as distinct records for the subsequent extraction and filtering procedure documented in Stage 9.
## 15. Stage 9 — Variant extraction and hard filtering

The genotyped VCF contained 56,744 records. Before filtering, records were separated into four groups:

1. SNP records.
2. INDEL records.
3. Mixed SNP/INDEL records.
4. Spanning-deletion records.

The mixed and spanning-deletion positions are maintained in the repository under `config/`.

### 15.1 Extract SNP records

```bash
java -jar "$GATK_JAR" SelectVariants \
  -R "$REF" \
  -V "$DATA/results/SRR1611184.genotyped.vcf.gz" \
  --select-type-to-include SNP \
  -O "$DATA/results/SRR1611184.snps.vcf.gz"
```

### 15.2 Extract INDEL records

```bash
java -jar "$GATK_JAR" SelectVariants \
  -R "$REF" \
  -V "$DATA/results/SRR1611184.genotyped.vcf.gz" \
  --select-type-to-include INDEL \
  -O "$DATA/results/SRR1611184.indels.vcf.gz"
```

### 15.3 Extract mixed SNP/INDEL records

The mixed records were extracted using the explicit genomic positions in `config/mixed_variant_regions.tsv`.

```bash
bcftools view \
  --regions-overlap 0 \
  -R config/mixed_variant_regions.tsv \
  -Oz \
  -o "$DATA/results/SRR1611184.mixed_variants.vcf.gz" \
  "$DATA/results/SRR1611184.genotyped.vcf.gz"
```

The configuration contains 21 single-position intervals.

### 15.4 Extract spanning-deletion records

Spanning-deletion records, represented by the `*` alternate allele, were extracted separately using `config/spanning_deletion_regions.tsv`.

```bash
bcftools view \
  --regions-overlap 0 \
  -R config/spanning_deletion_regions.tsv \
  -Oz \
  -o "$DATA/results/SRR1611184.spanning_deletions.vcf.gz" \
  "$DATA/results/SRR1611184.genotyped.vcf.gz"
```

The configuration contains 9 single-position intervals.

### 15.5 Index extracted VCFs

```bash
for file in \
  "$DATA/results/SRR1611184.snps.vcf.gz" \
  "$DATA/results/SRR1611184.indels.vcf.gz" \
  "$DATA/results/SRR1611184.mixed_variants.vcf.gz" \
  "$DATA/results/SRR1611184.spanning_deletions.vcf.gz"
do
  bcftools index -f "$file"
done
```

Expected extraction counts:

| Variant group | Records |
|---|---:|
| SNP | 49,327 |
| INDEL | 7,387 |
| Mixed SNP/INDEL | 21 |
| Spanning deletions | 9 |
| **Total** | **56,744** |

These are the recorded counts from the original analysis.

### 15.6 SNP hard filtering

SNP records were filtered using GATK VariantFiltration 4.7.0.0.

Thresholds:

| Annotation | Filter condition | Filter name |
|---|---|---|
| QD | QD < 2.0 | LowQD |
| FS | FS > 60.0 | HighFS |
| SOR | SOR > 3.0 | HighSOR |
| MQ | MQ < 40.0 | LowMQ |
| MQRankSum | MQRankSum < -12.5 | LowMQRankSum |
| ReadPosRankSum | ReadPosRankSum < -8.0 | LowReadPosRankSum |

Command:

```bash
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
```

Recorded SNP filtering results:

| Classification | Records |
|---|---:|
| PASS | 43,298 |
| Flagged | 6,029 |
| Total | 49,327 |
| PASS percentage | 87.78% |

### 15.7 INDEL hard filtering

INDEL records were filtered using the following thresholds:

| Annotation | Filter condition | Filter name |
|---|---|---|
| QD | QD < 2.0 | LowQD |
| FS | FS > 200.0 | HighFS |
| SOR | SOR > 10.0 | HighSOR |
| ReadPosRankSum | ReadPosRankSum < -20.0 | LowReadPosRankSum |

Command:

```bash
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
```

Recorded INDEL filtering results:

| Classification | Records |
|---|---:|
| PASS | 6,751 |
| Flagged | 636 |
| Total | 7,387 |
| PASS percentage | 91.39% |

### 15.8 Mixed-variant filtering

Mixed SNP/INDEL records were provisionally filtered using the SNP thresholds.

```bash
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
```

Recorded results:

- 21 mixed records.
- 16 PASS.
- 5 flagged with `HighSOR`.

The five flagged positions were:

```text
chr1:85072972
chr3:108383739
chr4:9383469
chr5:132395231
chr7:113082223
```

### 15.9 Spanning-deletion filtering

Spanning-deletion records were provisionally filtered using the INDEL thresholds.

```bash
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
```

All 9 spanning-deletion records passed the applied filters.

### 15.10 Combine filtered records

The four filtered VCFs were concatenated using BCFtools 1.24.

```bash
bcftools concat -a -Oz \
  -o "$DATA/results/SRR1611184.combined.unsorted.vcf.gz" \
  "$DATA/results/SRR1611184.snps.filtered.vcf.gz" \
  "$DATA/results/SRR1611184.indels.filtered.vcf.gz" \
  "$DATA/results/SRR1611184.mixed_variants.filtered.vcf.gz" \
  "$DATA/results/SRR1611184.spanning_deletions.filtered.vcf.gz"
```

The `-a` option allows records at the same genomic position across input files.

Sort the combined VCF:

```bash
bcftools sort \
  -Oz \
  -o "$DATA/results/SRR1611184.combined.filtered.vcf.gz" \
  "$DATA/results/SRR1611184.combined.unsorted.vcf.gz"
```

Create a Tabix index:

```bash
bcftools index -f -t \
  "$DATA/results/SRR1611184.combined.filtered.vcf.gz"
```

**Provenance:** The concatenation command was recovered from the original analysis records. The sorting operation is documented as a reconstructed operation. The indexing command is provided as the corresponding setup step for the sorted output.

### 15.11 Final filtering summary

Recorded final results:

| Classification | Records | Percentage |
|---|---:|---:|
| PASS | 50,074 | 88.25% |
| Flagged | 6,670 | 11.75% |
| **Total** | **56,744** | **100%** |

No records were removed from the combined output solely because they failed the hard filters; filter status was retained in the VCF.

The filtering thresholds are heuristic and exploratory. They have not been calibrated against a GIAB truth set.

## 16. Stage 10 — Functional annotation with SnpEff

The combined filtered VCF was annotated using SnpEff and the database:

```text
GRCh38.mane.1.2.ensembl
```

The recorded SnpEff version was 5.3a.

Command:

```bash
set -o pipefail

snpEff -v \
  -stats "$DATA/results/SRR1611184.snpeff_summary.html" \
  GRCh38.mane.1.2.ensembl \
  "$DATA/results/SRR1611184.combined.filtered.vcf.gz" \
  | bgzip -c > "$DATA/results/SRR1611184.annotated.vcf.gz"
```

Index the annotated VCF:

```bash
bcftools index -f -t \
  "$DATA/results/SRR1611184.annotated.vcf.gz"
```

The SnpEff version and database were recovered from the annotated VCF header.

### 16.1 Annotation summary

Recorded annotation results:

| Impact | Annotation entries |
|---|---:|
| MODIFIER | 43,867 |
| LOW | 13,070 |
| MODERATE | 9,638 |
| HIGH | 265 |
| **Total annotation entries** | **66,840** |

The input and output VCFs each contained 56,744 variant records.

The annotation-entry count exceeds the VCF record count because a single variant can have multiple transcript or consequence annotations.

### 16.2 HIGH-impact consequence categories

The recorded HIGH-impact annotation categories included:

| Consequence | Entries |
|---|---:|
| Frameshift | 114 |
| Stop gained | 57 |
| Splice acceptor and intron | 45 |
| Splice donor and intron | 21 |
| Stop lost | 5 |
| Other | 23 |
| **Total** | **265** |

Candidate genes selected for further exploratory investigation included:

- ZNF717
- PRPF3
- CELA1

**Interpretation limitation:** SnpEff impact categories are transcript-level functional annotations. A HIGH-impact annotation does not establish clinical pathogenicity or disease association.

## 17. Stage 11 — Exploratory candidate variant investigation

Selected HIGH-impact SnpEff annotations were investigated using the annotated VCF, recalibrated BAM and read-level evidence.

This stage was exploratory. It did not establish clinical pathogenicity.

### 17.1 ZNF717

Eight HIGH-impact annotations were associated with ZNF717.

One investigated candidate was:

| Attribute | Result |
|---|---|
| Position | chr3:75737024 |
| Reference | C |
| Alternate | A |
| QUAL | 2008.64 |
| Filter | PASS |
| Genotype | 0/1 |
| Depth | 306 |
| Allele depth | 223, 83 |
| Genotype quality | 99 |

Read-level investigation recorded 191 reference-supporting reads and 71 alternate-supporting reads. Alternate-supporting reads were observed on both forward and reverse orientations.

A dense local variant cluster and differences in mean base quality between reference- and alternate-supporting reads warranted caution.

### 17.2 PRPF3

Three HIGH-impact annotations were associated with PRPF3 across two genomic positions:

- chr1:150324880
- chr1:150343283

The multiallelic splice-site candidate at chr1:150324880 had:

| Attribute | Result |
|---|---|
| QUAL | 1986.02 |
| Filter | PASS |
| Genotype | 1/2 |
| Depth | 51 |
| Allele depth | 0, 10, 19 |
| Genotype quality | 99 |

A 31-bp insertion candidate at chr1:150343283 had:

| Attribute | Result |
|---|---|
| QUAL | 1544.6 |
| Filter | PASS |
| Genotype | 0/1 |
| Depth | 76 |
| Allele depth | 29, 47 |
| Genotype quality | 99 |

Read-level evidence included reads supporting the insertion and supplementary alignments. The exact breakpoint representation remained uncertain; the event was considered a candidate tandem duplication.

### 17.3 CELA1

Four HIGH-impact annotations were associated with CELA1. Three clustered frameshift calls were investigated:

| Position | REF | ALT | Genotype | Depth | Allele depth |
|---|---|---|---|---:|---|
| chr12:51346623 | CATAA | C | 1\|1 | 50 | 2, 48 |
| chr12:51346631 | A | AAG | 1\|1 | 52 | 1, 51 |
| chr12:51346632 | C | CG | 1\|1 | 52 | 1, 51 |

The calls occurred in a complex local alignment region. The CIGAR-level read events were not directly reconciled with the candidate variant representations.

### 17.4 Interpretation limitations

These investigations are candidate-level observations, not clinical interpretations.

The analysis did not include:

- Orthogonal validation such as Sanger sequencing.
- Clinical variant classification.
- Confirmation of complex variant representations using an independent caller.
- A complete population-frequency and clinical-evidence assessment.

HIGH-impact annotations should therefore be treated as candidates for further investigation, not confirmed pathogenic variants.

## 18. Stage 12 — Output validation

The final analysis outputs were checked for file integrity, expected record counts and consistency across stages.

Recorded validation observations:

| Check | Recorded result |
|---|---|
| Recalibrated BAM | Approximately 9.8 GB |
| BAM integrity | `samtools quickcheck` passed |
| GVCF records/regions processed | 4,125,508 |
| Genotyped VCF records | 56,744 |
| Filtered combined VCF records | 56,744 |
| Annotated VCF records | 56,744 |
| PASS records | 50,074 |
| Flagged records | 6,670 |
| Compressed VCF indexes | Present |

The final annotated VCF retained all 56,744 records. The PASS and filtered records were distinguished through the VCF filter field rather than by deleting failed records.

GIAB truth-set benchmarking was not performed.

## 19. Figure regeneration

The repository contains two Python scripts for regenerating analysis figures.

### 19.1 FastQC comparison figures

Required input files:

```text
results/qc/raw/
├── SRR1611184_1_fastqc.zip
└── SRR1611184_2_fastqc.zip

results/qc/trimmed/
├── SRR1611184_1.trimmed_fastqc.zip
└── SRR1611184_2.trimmed_fastqc.zip
```

Before running the script, make the FastQC ZIP files available in the project-local `results/` directory. If the reports are stored under `$DATA/results/qc/`, copy them using:

```bash
mkdir -p results/qc/raw results/qc/trimmed

cp "$DATA/results/qc/raw/"*_fastqc.zip results/qc/raw/
cp "$DATA/results/qc/trimmed/"*_fastqc.zip results/qc/trimmed/
```

These files are generated inputs and are not tracked in Git.

Run:

```bash
python scripts/compare_fastqc.py
```

Expected tracked outputs:

```text
reports/figures/
├── fastqc_comparison_R1.png
└── fastqc_comparison_R2.png
```

The script uses the project-relative `results/` directory structure. The FastQC ZIP files must be available at those paths.

Both comparison figures were successfully regenerated and checked on 26 December 2026.

### 19.2 MAPQ distribution figure

The MAPQ CSV is generated from the SAMtools statistics file:

```bash
awk '$1 == "MAPQ" {
    print $2 "," $3
}' "$DATA/results/SRR1611184.stats.txt" \
  > "$DATA/results/SRR1611184_mapq_distribution.csv"
```

Generate the figure:

```bash
python scripts/plot_mapq_distribution.py \
  "$DATA/results/SRR1611184_mapq_distribution.csv"
```

Expected tracked output:

```text
reports/figures/SRR1611184_mapq_distribution.png
```

The MAPQ figure was successfully regenerated and checked on 26 December 2026.

## 20. Reproducibility limitations and future work

The repository documents the analysis and preserves important configuration, environment and result information. However, it is not yet a fully automated, end-to-end reproducible workflow.

Current limitations:

1. The complete pipeline has not been independently rerun from raw FASTQ files through annotation.
2. Historical commands and software versions are not equally well documented for every stage.
3. The active Conda environment differs from the explicit environment snapshot in several package versions.
4. Large sequencing inputs, reference files and intermediate outputs are stored externally rather than distributed with the repository.
5. The original HaplotypeCaller BED variable assignment was not independently recovered; the report identifies the primary-chromosomes BED as the input.
6. GIAB benchmarking has not been performed.
7. Candidate variants have not undergone orthogonal validation.

Future improvements:

- Automate the workflow using Snakemake or Nextflow.
- Pin and validate software versions across a clean environment.
- Record checksums for all major input resources.
- Add automated checks for expected output files and record counts.
- Benchmark variant calls against an appropriate GIAB truth set.
- Investigate complex variant representations and transcript-level annotations.
- Perform orthogonal validation of selected candidate variants.

## 21. Reproducibility status

| Component | Status |
|---|---|
| Scientific analysis report | Completed |
| Reference FASTA checksum verification | Verified 26 December 2026 |
| Raw FastQC reports | Regenerated 26 December 2026 |
| FastQC comparison figures | Regenerated 26 December 2026 |
| MAPQ distribution figure | Regenerated 26 December 2026 |
| Read-group assignment command | Reconstructed and rerun 22 December 2026 |
| Historical pipeline outputs | Documented |
| Full end-to-end rerun | Not yet performed |
| GIAB benchmarking | Not yet performed |
| Workflow automation | Future work |

This guide is intended to make the original analysis more transparent and easier to reconstruct. It does not claim that the entire pipeline has already passed an independent end-to-end reproducibility test.
