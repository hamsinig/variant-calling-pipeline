# Germline Whole-Exome Variant Calling and Functional Annotation: An Analysis of NA12878

## Abstract

This project implemented an end-to-end germline variant-calling workflow using whole-exome sequencing data from the NA12878 reference sample (SRA accession SRR1611184). The workflow included raw read quality assessment, preprocessing, alignment to the GRCh38 reference genome, duplicate marking, base quality score recalibration, variant discovery, genotype assignment, hard filtering and functional annotation.

Following preprocessing, approximately 94.90% of the original paired-end reads were retained. Alignment using BWA-MEM achieved a primary mapping rate of 99.88%. GATK HaplotypeCaller and GenotypeGVCFs generated a callset containing 56,744 variant records. Hard filtering classified 50,074 records (88.25%) as PASS and flagged 6,670 (11.75%) for further evaluation.

Functional annotation using SnpEff identified 265 HIGH-impact annotation entries (not necessarily 265 unique variants). Exploratory read-level investigations of variants annotated in ZNF717, PRPF3 and CELA1 highlighted the importance of examining alignment evidence alongside predicted functional consequences.

This project establishes a computational workflow for germline WES variant discovery, quality assessment and annotation. Benchmark-based accuracy evaluation and experimental validation remain important future steps.

## Table of Contents

- [Abstract](#abstract)
- [Introduction](#introduction)
- [Methods and Tools](#methods-and-tools)
- [Workflow Overview](#workflow-overview)
- [Stage 1 — Raw Sequencing Data Quality Assessment](#stage-1--raw-sequencing-data-quality-assessment)
- [Stage 2 — Read Preprocessing and Quality Assessment](#stage-2--read-preprocessing-and-quality-assessment)
- [Stage 3 — Reference Genome Preparation (GRCh38)](#stage-3--reference-genome-preparation-grch38)
- [Stage 4 — Read Alignment Using BWA-MEM](#stage-4--read-alignment-using-bwa-mem)
- [Stage 5 — Duplicate Marking Using Picard MarkDuplicates](#stage-5--duplicate-marking-using-picard-markduplicates)
- [Stage 6 — Base Quality Score Recalibration (BQSR) Using GATK](#stage-6--base-quality-score-recalibration-bqsr-using-gatk)
- [Stage 7 — Germline Variant Discovery Using GATK HaplotypeCaller](#stage-7--germline-variant-discovery-using-gatk-haplotypecaller)
- [Stage 8 — Genotype Assignment Using GATK GenotypeGVCFs](#stage-8--genotype-assignment-using-gatk-genotypegvcfs)
- [Stage 9 — Variant Quality Filtering Using GATK VariantFiltration](#stage-9--variant-quality-filtering-using-gatk-variantfiltration)
- [Stage 10 — Functional Variant Annotation Using SnpEff](#stage-10--functional-variant-annotation-using-snpeff)
- [Stage 11 — Exploratory Candidate Variant Investigation](#stage-11--exploratory-candidate-variant-investigation)
- [Stage 12 — Final Pipeline Validation and Overall Results](#stage-12--final-pipeline-validation-and-overall-results)
- [Overall Conclusion](#overall-conclusion)
- [Limitations and Future Work](#limitations-and-future-work)
- [References](#references)

## Introduction

### Background

Genetic variation refers to differences in DNA sequence between individuals. Germline variants are inherited genetic changes that are generally present throughout an individual's genome and can contribute to differences in biological traits, disease susceptibility and drug response.

Whole-exome sequencing (WES) is a sequencing approach that focuses on protein-coding regions of the genome. Although these regions represent only a fraction of the genome, they contain many variants relevant to human biology and genetic disease. WES therefore provides a practical approach for identifying coding and nearby splice-region variants.

Identifying variants from sequencing data requires several computational steps. Sequencing reads must first be assessed for quality, processed and aligned against a reference genome. Variant-calling algorithms then identify candidate differences between the aligned reads and the reference. These calls require quality assessment, filtering and functional annotation before biological interpretation.

Importantly, a predicted functional consequence does not by itself establish that a variant is pathogenic. Read-level evidence, genomic context, annotation quality and independent validation all influence how confidently a candidate can be interpreted.

### Research Question

How can germline variants be identified and characterised from whole-exome sequencing reads using a reproducible computational workflow, and how can read-level evidence support the evaluation of selected functionally annotated variants?

### Project Objectives

The objectives of this project were to:

1. Assess the quality of raw paired-end whole-exome sequencing reads.
2. Preprocess the reads and evaluate improvements in sequencing quality.
3. Prepare and verify the GRCh38 reference genome for alignment.
4. Align the processed reads and assess mapping quality and exome target coverage.
5. Mark potential duplicate reads and perform base quality score recalibration.
6. Discover germline variants and assign genotypes using GATK.
7. Apply hard-filtering criteria to classify variant records for further evaluation.
8. Annotate the filtered variants using SnpEff.
9. Investigate selected HIGH-impact annotations using read-level evidence.
10. Validate the integrity and consistency of the principal pipeline outputs.

### Dataset and Scope

This analysis used the NA12878 whole-exome sequencing dataset obtained from the Sequence Read Archive under accession **SRR1611184**. The reads were aligned against the Broad Institute GRCh38 reference genome.

The project covers read-level quality control, preprocessing, alignment, variant discovery, filtering, functional annotation and exploratory candidate investigation.

The analysis was restricted to a single whole-exome sequencing sample. It did not include a formal comparison against a Genome in a Bottle (GIAB) benchmark truth set, population-level analysis or experimental validation. Consequently, the results describe the computational callset and its quality-control characteristics rather than a measured estimate of variant-calling accuracy or clinical pathogenicity.

## Methods and Tools

### Study Design

This study used a single-sample germline whole-exome sequencing (WES) workflow to identify, genotype, filter and functionally annotate variants in the NA12878 reference sample (SRA accession SRR1611184). The analysis was performed against the Broad Institute GRCh38 reference genome and restricted to the exome capture targets where specified.

### Computational Methods

| Analysis component | Method or software | Purpose |
|---|---|---|
| Raw read quality control | FastQC [1] | Assess the quality characteristics of raw sequencing reads. |
| Read preprocessing | fastp [2] | Perform adapter trimming and quality-based read preprocessing. |
| Reference preparation | Broad Institute GRCh38 [15] | Prepare the reference FASTA and required alignment and sequence dictionary indexes. |
| Read alignment | BWA-MEM [3, 14] | Align processed paired-end reads against the reference genome. |
| Alignment quality control | SAMtools [4, 5] | Inspect alignment statistics, sort and index BAM files, and verify BAM integrity. |
| Exome coverage | mosdepth [6] | Quantify sequencing depth across the capture target intervals. |
| Duplicate marking | Picard MarkDuplicates [7] | Identify and mark duplicate sequencing reads. |
| Base quality recalibration | GATK BaseRecalibrator and ApplyBQSR [8–10] | Model systematic base-quality errors and apply recalibration. |
| Variant discovery | GATK HaplotypeCaller [8–10] | Perform local haplotype-based variant discovery and generate a GVCF. |
| Genotype assignment | GATK GenotypeGVCFs [8–10] | Convert the reference-confidence GVCF into a genotyped VCF. |
| Variant filtering | GATK SelectVariants and VariantFiltration [8–10] | Extract variant classes and apply selected hard-filtering criteria. |
| VCF inspection | BCFtools [5] | Inspect variant records, annotations and output consistency. |
| Functional annotation | SnpEff 5.3a [11] | Predict variant consequences using the GRCh38 MANE v1.2 Ensembl database [17, 18]. |

### Reference Resources

The principal reference resources used in the workflow were:

- **Reference genome:** Broad Institute GRCh38 assembly (`Homo_sapiens_assembly38.fasta`) [15].
- **Exome capture targets:** SeqCap EZ Exome Library v3.0 target intervals in GRCh38 coordinates.
- **Known variant sites for BQSR:** dbSNP138 [12] and the Mills and 1000G gold-standard indel resource [13].
- **Functional annotation database:** `GRCh38.mane.1.2.ensembl`.

The known-sites resources were used during base quality score recalibration, while the selected SnpEff database provided transcript-based functional consequence annotations.

### Variant Interpretation Strategy

The resulting variant callset was evaluated using variant-level quality annotations and separate hard-filtering criteria for SNPs and indels. Complex and mixed variant records were handled separately to preserve records not represented by straightforward SNP or indel extraction.

Variants receiving HIGH-impact SnpEff annotations were considered for exploratory candidate investigation. Selected candidates were examined using read-level evidence, including allele support and local alignment characteristics. These investigations were exploratory and were not treated as clinical classification or independent experimental validation.

## Workflow Overview

The analysis followed a sequential germline whole-exome sequencing workflow, beginning with raw read quality assessment and ending with functional annotation, exploratory candidate investigation and validation.

```mermaid
    flowchart TD
    A["Raw paired-end FASTQ files"] --> B["Stage 1: Raw read quality assessment"]
    B --> C["Stage 2: Read preprocessing and quality assessment"]
    C --> D["Stage 3: GRCh38 reference preparation"]
    D --> E["Stage 4: BWA-MEM alignment and exome coverage"]
    E --> F["Stage 5: Duplicate marking"]
    F --> G["Stage 6: Base quality score recalibration"]
    G --> H["Stage 7: HaplotypeCaller variant discovery"]
    H --> I["Stage 8: Genotype assignment"]
    I --> J["Stage 9: Variant quality filtering"]
    J --> K["Stage 10: SnpEff functional annotation"]
    K --> L["Stage 11: Exploratory candidate investigation"]
    L --> M["Stage 12: Final pipeline validation"]
    M --> N["Final annotated variant callset"]
```

Each stage generated intermediate files and quality-control results used by subsequent stages. The workflow was designed to preserve traceability between the input sequencing reads, intermediate alignment and variant files, and the final annotated callset.
## Stage 1 — Raw Sequencing Data Quality Assessment

### 1.1 Objective

The objective of this stage was to assess the quality and characteristics of the raw paired-end whole-exome sequencing (WES) reads before proceeding with read preprocessing and alignment.

Quality assessment was performed to identify potential sequencing errors, nucleotide composition biases, GC-content deviations, sequence duplication and adapter contamination.

### 1.2 Dataset and Input Files

The analysis used the NA12878 whole-exome sequencing dataset, accession **SRR1611184**.

The sequencing data was downloaded from the Sequence Read Archive (SRA) and converted into paired-end FASTQ files using the SRA Toolkit.

| Parameter | Read 1 (R1) | Read 2 (R2) |

|---|---:|---:|

| Input file | SRR1611184_1.fastq | SRR1611184_2.fastq |

| Total sequences | 63,635,601 | 63,635,601 |

| Total bases | Approximately 6.3 Gbp | Approximately 6.3 Gbp |

| Read length | 100 bp | 100 bp |

| Mean read length | 100 bp | 100 bp |

| Median read length | 100 bp | 100 bp |

| GC content | 43% | 43% |

The two files represent the forward and reverse reads generated from the same set of DNA fragments. Each R1 read is paired with a corresponding R2 read.

### 1.3 Methodology

Raw read quality assessment was performed using **FastQC**.

FastQC evaluates multiple characteristics of sequencing data through statistical summaries and graphical representations.

The following modules were examined:

- Per base sequence quality

- Per tile sequence quality

- Per sequence quality scores

- Per base sequence content

- Per sequence GC content

- Per base N content

- Sequence length distribution

- Sequence duplication levels

- Overrepresented sequences

- Adapter content

FastQC reports were generated independently for R1 and R2.

### 1.4 Results and Observations

#### 1.4.1 Per Base Sequence Quality

Both R1 and R2 passed the FastQC per-base sequence quality assessment.

R1 exhibited high quality scores across most read positions, with a gradual decline towards the 3′ end.

R2 also exhibited high initial quality scores, followed by a more pronounced decline towards the 3′ end. The mean quality decreased more noticeably than the median, while the spread of quality scores increased towards the end of the read.

This suggests that a subset of reads contains lower-quality terminal bases, even though the majority of reads retain relatively high quality.

#### 1.4.2 Per Tile Sequence Quality

Both reads passed this assessment.

The quality distribution across sequencing tiles was predominantly uniform, with no prominent tile-specific quality deviations.

This indicates an absence of obvious widespread spatial quality problems across the sequencing flow cell.

#### 1.4.3 Per Sequence Quality Scores

Both R1 and R2 passed this assessment.

The distribution of mean Phred quality scores per read showed a prominent peak around Q38.

This indicates that most individual reads have high average sequencing quality, despite the decline in quality observed at the terminal positions.

#### 1.4.4 Per Base Sequence Content

Both R1 and R2 passed this assessment.

Nucleotide composition fluctuated slightly across the initial read positions but became relatively stable thereafter.

The approximate nucleotide proportions were:

| Nucleotide | Approximate proportion |

|---|---:|

| Adenine (A) | 28–29% |

| Thymine (T) | 28–29% |

| Guanine (G) | 21–22% |

| Cytosine (C) | 21–22% |

The reads therefore exhibited a higher proportion of A and T nucleotides than G and C nucleotides.

No substantial positional nucleotide-composition fluctuations were observed after the initial bases.

#### 1.4.5 Per Sequence GC Content

Both R1 and R2 received a FastQC warning for per-sequence GC content.

The observed GC-content distribution peaked around 39–40%, but differed from the theoretical distribution generated by FastQC.

The observed distribution was narrower around the peak and exhibited a longer right tail.

This indicates a deviation from the expected statistical GC distribution.

Since the dataset consists of whole-exome sequencing reads, non-uniform target capture and library preparation biases may contribute to this pattern. However, the FastQC result alone cannot establish the underlying cause or confirm contamination.

#### 1.4.6 Per Base N Content

Both R1 and R2 passed this assessment.

No significant positional accumulation of undetermined nucleotide calls (N bases) was detected according to FastQC's quality criteria.

#### 1.4.7 Sequence Length Distribution

Both reads passed this assessment.

The sequence length distribution showed a sharp peak at 100 bp, with essentially all reads having the same length.

This was consistent with the expected read length of the sequencing dataset.

#### 1.4.8 Sequence Duplication Levels

Both R1 and R2 received a FastQC warning for sequence duplication levels.

The percentage of sequences remaining after FastQC's sequence-level deduplication estimate was:

| Metric | R1 | R2 |

|---|---:|---:|

| Sequences remaining | 65.49% | 66.65% |

| Estimated duplicated fraction | 34.51% | 33.35% |

The majority of sequences occurred once or a small number of times, while a smaller subset exhibited higher duplication levels.

Possible explanations include PCR amplification during library preparation and repeated sampling of targeted genomic regions during exome capture.

These estimates are based on identical read sequences and should not be interpreted as direct measurements of PCR duplicates. Alignment-based duplicate identification will be performed later using genomic mapping coordinates.

#### 1.4.9 Overrepresented Sequences

Both R1 and R2 passed this assessment.

FastQC did not detect significant overrepresented sequence populations according to its reporting criteria.

#### 1.4.10 Adapter Content

Both R1 and R2 passed this assessment.

The adapter-content profiles remained close to zero across read positions, indicating negligible detectable contamination from the adapter sequences screened by FastQC.

No substantial adapter-related trimming requirement was identified at this stage.

### 1.5 Overall FastQC Summary

The FastQC results for both paired-end read files are summarised below.

| FastQC module | R1 | R2 |

|---|---|---|

| Basic Statistics | PASS | PASS |

| Per base sequence quality | PASS | PASS |

| Per tile sequence quality | PASS | PASS |

| Per sequence quality scores | PASS | PASS |

| Per base sequence content | PASS | PASS |

| Per sequence GC content | WARN | WARN |

| Per base N content | PASS | PASS |

| Sequence length distribution | PASS | PASS |

| Sequence duplication levels | WARN | WARN |

| Overrepresented sequences | PASS | PASS |

| Adapter content | PASS | PASS |

Both files passed nine of the eleven FastQC modules and received warnings in two modules: per-sequence GC content and sequence duplication levels.

### 1.6 Discussion

The raw sequencing data demonstrated generally good quality characteristics.

Both read files exhibited high average per-read quality, stable nucleotide composition after the initial positions, consistent read lengths and negligible detectable adapter contamination.

However, two observations require consideration before proceeding.

First, both reads exhibited deviations in their GC-content distributions relative to FastQC's theoretical expectation. This may be associated with the non-random nature of whole-exome capture and library preparation.

Second, both reads exhibited appreciable sequence-level duplication. This may arise from PCR amplification and the enrichment of targeted genomic regions. The extent of genomic duplication will be evaluated after alignment using coordinate-based duplicate marking.

Additionally, R2 exhibited a more pronounced decline in per-base quality towards the 3′ end than R1. Although both files passed the overall per-base quality assessment, this terminal quality deterioration warrants consideration during read preprocessing.

### 1.7 Conclusion and Next Steps

The raw sequencing data was found to be suitable for proceeding to the read preprocessing stage, subject to further quality assessment.

No substantial adapter contamination was detected. Therefore, adapter removal is not expected to be the primary objective of preprocessing.

The observed decline in terminal base quality, particularly in R2, will be evaluated during quality-based trimming using **fastp**.

Following preprocessing, FastQC will be performed again to assess changes in read quality, sequence length and adapter content.

The cleaned paired-end reads will subsequently be used for alignment against the GRCh38 human reference genome.

**Stage 1 status: Completed — Raw FASTQ quality assessment.**

---

## Stage 2 — Read Preprocessing and Quality Assessment

### 2.1 Objective

The objective of this stage was to preprocess the raw paired-end whole-exome sequencing reads using fastp and evaluate the effect of preprocessing on sequencing quality.

The primary goals were to remove low-quality terminal bases, detect and trim adapter sequences, discard reads that did not satisfy the minimum length requirement and retain a high proportion of usable paired-end reads for downstream alignment.

Post-preprocessing quality assessment was performed using FastQC to compare the original and trimmed reads.

### 2.2 Input Dataset

The input consisted of the original paired-end FASTQ files generated during Stage 1.

| Parameter | R1 | R2 |

|---|---:|---:|

| Input file | SRR1611184_1.fastq | SRR1611184_2.fastq |

| Initial reads | 63,635,601 | 63,635,601 |

| Initial bases | 6,363,560,100 | 6,363,560,100 |

| Initial read length | 100 bp | 100 bp |

Both files were processed together to preserve the pairing between reads originating from the same DNA fragments.

### 2.3 Methodology

3.1. Tool Used

Read preprocessing was performed using **fastp v1.4.0**.

fastp is a tool for quality control and preprocessing of high-throughput sequencing reads. It supports adapter detection, quality-based trimming, filtering and generation of quality-control reports.

3.2. Preprocessing Parameters

The following parameters were used:

| Parameter | Value | Purpose |

|---|---|---|

| `-i` | Raw R1 FASTQ | Input forward reads |

| `-I` | Raw R2 FASTQ | Input reverse reads |

| `-o` | Trimmed R1 FASTQ | Output forward reads |

| `-O` | Trimmed R2 FASTQ | Output reverse reads |

| `--cut_tail` | Enabled | Quality-based trimming from the 3′ end |

| `--cut_tail_window_size` | 4 | Number of bases evaluated per sliding window |

| `--cut_tail_mean_quality` | 20 | Minimum mean Phred quality threshold |

| `-l` | 50 | Minimum retained read length |

| `-w` | 4 | Number of processing threads |

| `-h` | HTML report | Generate an HTML quality-control report |

| `-j` | JSON report | Generate a JSON quality-control report |

Adapter trimming was left enabled using fastp's default behaviour.

No sequence deduplication, poly-G trimming or overlap-based correction was explicitly enabled.

3.3. Quality-Based Trimming

The `--cut_tail` option was used to remove low-quality bases from the 3′ end of each read.

A sliding-window size of four bases was selected, with a minimum mean quality threshold of Q20.

The window size determines how many bases are evaluated together, while the mean quality threshold determines the minimum acceptable average quality of the window.

The minimum read length was set to 50 bp. Reads shorter than this threshold after preprocessing were discarded.

3.4. Execution

Both paired-end FASTQ files were processed together using the following command:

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

  -h "$PROJECT/results/qc/fastp/SRR1611184_fastp.html" \

  -j "$PROJECT/results/qc/fastp/SRR1611184_fastp.json"

```

The original FASTQ files were preserved, and the preprocessed reads were written as compressed FASTQ files on the external SSD.

### 2.4 fastp Results

#### 2.4.1 Read Retention

The number of reads before and after preprocessing is summarised below.

| Metric | R1 | R2 |

|---|---:|---:|

| Reads before filtering | 63,635,601 | 63,635,601 |

| Reads after filtering | 60,390,667 | 60,390,667 |

| Reads removed | 3,244,934 | 3,244,934 |

| Percentage retained | 94.90% | 94.90% |

A total of 120,781,334 individual reads were retained across both mates, corresponding to 60,390,667 paired-end read pairs.

Approximately 94.90% of the original read pairs were retained following preprocessing.

#### 2.4.2 Filtering Summary

The fastp filtering results were:

| Filtering category | Number of reads |

|---|---:|

| Failed due to low quality | 347,774 |

| Failed due to excessive N bases | 108,450 |

| Failed due to insufficient length | 6,033,022 |

| Failed due to adapter dimer | 622 |

| **Total failed reads** | **6,489,868** |

The largest filtering category consisted of reads that did not satisfy the minimum length requirement after preprocessing.

This is consistent with the application of quality-based terminal trimming followed by a minimum retained length threshold of 50 bp.

The filtering categories above represent individual reads, not paired-end read pairs.

#### 2.4.3 Base Quality Improvement

The percentage of bases meeting different Phred quality thresholds before and after preprocessing is shown below.

| Quality metric | R1 Before | R1 After | R2 Before | R2 After |

|---|---:|---:|---:|---:|

| Q20 bases (%) | 95.64 | 98.47 | 93.37 | 97.97 |

| Q30 bases (%) | 90.53 | 93.71 | 87.73 | 92.38 |

| Q40 bases (%) | 33.89 | 35.70 | 32.04 | 34.20 |

Both R1 and R2 showed improvements in the proportion of bases meeting Q20, Q30 and Q40 thresholds.

R2 initially exhibited lower base quality than R1, consistent with the raw FastQC observations.

The increase in quality percentages indicates an improvement in the quality distribution of the retained reads following preprocessing.

#### 2.4.4 Adapter Trimming

The fastp report recorded:

- Reads with adapter sequences trimmed: 178,840

- Total adapter bases removed: 5,337,046

The initial FastQC assessment had shown negligible adapter contamination. The relatively small number of reads requiring adapter trimming is consistent with this observation.

#### 2.4.5 Additional Statistics

Additional statistics reported by fastp included:

| Metric | Result |

|---|---:|

| Duplication rate | 15.2793% |

| Estimated insert size peak | 169 bp |

| Processing time | 4,736 seconds |

| fastp version | 1.4.0 |

The estimated insert size peak of 169 bp represents the inferred DNA fragment length based on paired-end read information.

The fastp duplication estimate is distinct from the sequence-level duplication estimate reported by FastQC. Coordinate-based duplicate marking will be performed after alignment.

### 2.5 Post-Preprocessing FastQC Assessment

#### 2.5.1 Objective

FastQC was performed again on the preprocessed R1 and R2 files to independently evaluate the effects of read preprocessing.

The original and trimmed FastQC reports were compared using their graphical outputs.

A Python script was developed to extract the original FastQC graphs from the ZIP reports and arrange the raw and trimmed graphs side by side.

This enabled direct visual comparison of the following modules:

1. Per-base sequence quality

2. Per-sequence quality scores

3. Per-base sequence content

4. Per-sequence GC content

5. Per-base N content

6. Sequence length distribution

7. Sequence duplication levels

8. Adapter content

#### 2.5.2 R1 — Raw versus Trimmed Comparison

![Raw versus trimmed FastQC comparison for R1](figures/fastqc_comparison_R1.png)

*Figure: Raw versus trimmed FastQC metrics for forward reads (R1).*

##### A. Per-Base Sequence Quality

The raw R1 reads already exhibited generally high per-base quality across most positions, with a gradual decline towards the 3′ end.

Following preprocessing, the terminal quality profile showed improvement, particularly towards the end of the reads.

However, the overall visual change was relatively modest because the initial R1 quality was already high.

The trimmed graph continued to show high median quality across most read positions.

**Interpretation:** Preprocessing produced a modest improvement in terminal base quality while retaining the generally high-quality profile of the original R1 reads.

##### B. Per-Sequence Quality Scores

The raw R1 distribution showed a prominent peak around Q38, with a lower-quality tail extending towards smaller mean quality scores.

After preprocessing, the distribution showed a reduction in the lower-quality tail, while the main peak remained around Q38.

This indicates that the retained reads had a stronger overall quality distribution.

**Interpretation:** The overall read quality distribution improved, although the change was not substantial because the majority of raw R1 reads already had high average quality.

##### C. Per-Base Sequence Content

The nucleotide composition remained broadly consistent before and after preprocessing.

A and T continued to represent approximately 28–30% of the bases, while G and C represented approximately 20–22%.

The initial positional fluctuations were still visible, and no major change in nucleotide composition was observed.

**Interpretation:** Quality-based preprocessing did not substantially alter the nucleotide composition of the retained R1 reads.

##### D. Per-Sequence GC Content

The observed GC distribution continued to differ from the theoretical distribution after preprocessing.

The observed distribution peaked around 39–40%, with a right-skewed tail.

The overall shape remained similar between raw and trimmed R1, suggesting that quality trimming did not substantially alter the underlying GC composition.

This deviation may be associated with library preparation or exome capture characteristics. However, the FastQC warning alone is insufficient to establish contamination.

**Interpretation:** The GC-content warning persisted after preprocessing. This was expected because quality trimming is not designed to correct underlying GC bias.

##### E. Per-Base N Content

N content remained negligible across all read positions in both raw and trimmed R1.

No significant increase or accumulation of ambiguous nucleotide calls was observed.

**Interpretation:** The R1 reads maintained negligible N content following preprocessing.

##### F. Sequence Length Distribution

The raw R1 reads were concentrated around 100 bp.

After preprocessing, the distribution included a broader range of read lengths, with most reads still near their original length and a smaller population of shorter reads.

This change is consistent with quality-based terminal trimming. Reads shorter than the specified 50 bp minimum were discarded.

**Interpretation:** The broader post-preprocessing length distribution reflects the removal of low-quality terminal bases. Most retained reads remained close to the original read length.

##### G. Sequence Duplication Levels

The FastQC sequence-level duplication profile remained broadly unchanged.

| Metric | Raw R1 | Trimmed R1 |

|---|---:|---:|

| Sequences remaining if deduplicated | 65.49% | 65.74% |

| Estimated duplicated fraction | 34.51% | 34.26% |

The small difference indicates that preprocessing did not substantially alter the sequence-level duplication profile.

This metric should not be interpreted as a direct estimate of PCR duplicates, since FastQC evaluates identical sequence strings rather than genomic alignment coordinates.

**Interpretation:** Sequence-level duplication remained broadly unchanged after preprocessing.

##### H. Adapter Content

Adapter content remained negligible in both raw and trimmed R1.

This is consistent with the initial FastQC assessment and the relatively small amount of adapter trimming reported by fastp.

**Interpretation:** No substantial adapter contamination was observed in the trimmed R1 reads.

#### 2.5.3 R1 Comparison Summary

| FastQC module | Observation after preprocessing |

|---|---|

| Per-base sequence quality | Modest improvement towards read ends |

| Per-sequence quality scores | Lower-quality tail reduced |

| Per-base sequence content | Broadly unchanged |

| Per-sequence GC content | Original distribution pattern persisted |

| Per-base N content | Remained negligible |

| Sequence length distribution | Broader distribution due to trimming |

| Sequence duplication levels | Broadly unchanged |

| Adapter content | Remained negligible |

#### 2.5.4 Interpretation of R1 Results

The comparison indicates that preprocessing produced a measurable but relatively modest improvement in R1 base quality.

This is consistent with the initially good quality of the raw R1 reads.

The Q20 percentage increased from 95.64% to 98.47%, while the Q30 percentage increased from 90.53% to 93.71%.

Several FastQC modules, including GC content, nucleotide composition, N content, duplication and adapter content, showed little visual change.

This is expected because quality trimming primarily addresses low-quality terminal bases rather than underlying library composition or sequence duplication characteristics.

The results suggest that preprocessing improved base quality without substantially altering the overall characteristics of the retained R1 reads.

#### 2.5.5 R2 — Raw versus Trimmed Comparison

The raw R2 reads initially exhibited lower base quality than R1, particularly towards the 3′ end. The visual comparison of raw and trimmed R2 was performed using the same eight FastQC modules.

![Raw versus trimmed FastQC comparison for R2](figures/fastqc_comparison_R2.png)

*Figure: Raw versus trimmed FastQC metrics for reverse reads (R2).*

##### A. Per-Base Sequence Quality

The raw R2 reads showed a progressive decline in quality towards the 3′ end.

The median quality decreased towards the final read positions, while the spread of quality scores became considerably wider. This indicated greater variability in terminal base quality, with a subset of reads containing very low-quality bases.

Following preprocessing, the per-base quality profile improved noticeably.

The decline towards the 3′ end became less pronounced, and the distribution of quality scores was narrower across the terminal positions compared with the raw reads.

Some variation remained towards the end of the trimmed reads, but the overall quality profile was substantially improved.

**Interpretation:** Quality-based trimming produced a clear improvement in R2 terminal base quality, particularly towards the 3′ end, where the raw reads had shown the greatest deterioration.

##### B. Per-Sequence Quality Scores

The raw R2 distribution showed a prominent peak around Q38, along with a lower-quality tail extending towards smaller mean quality scores.

Following preprocessing, the lower-quality tail was reduced, while the main peak remained around Q38.

The distribution indicates that fewer retained reads had low average quality after preprocessing.

**Interpretation:** The overall quality distribution of R2 improved following preprocessing, with a reduction in the lower-quality read population.

##### C. Per-Base Sequence Content

The nucleotide composition remained broadly similar before and after preprocessing.

The approximate proportions remained:

- A and T: approximately 28–30%

- G and C: approximately 21–22%

Initial positional fluctuations remained visible, but the composition was relatively stable across most read positions.

**Interpretation:** Quality-based trimming did not substantially alter the nucleotide composition of the retained R2 reads.

##### D. Per-Sequence GC Content

The observed GC-content distribution continued to differ from FastQC's theoretical distribution after preprocessing.

The observed distribution peaked around 39–40% GC and retained a right-hand tail.

The overall distribution shape remained broadly similar between raw and trimmed R2.

As with R1, this pattern may be associated with whole-exome capture or library preparation characteristics. However, the FastQC distribution alone cannot establish the cause or confirm contamination.

**Interpretation:** The GC-content warning persisted after preprocessing. Quality-based trimming improved base quality but did not substantially alter the underlying GC-content distribution.

##### E. Per-Base N Content

N content remained almost zero across all read positions in both raw and trimmed R2.

No meaningful accumulation of ambiguous nucleotide calls was observed.

**Interpretation:** The R2 reads maintained negligible N content following preprocessing.

##### F. Sequence Length Distribution

The raw R2 reads were uniformly 100 bp in length.

Following preprocessing, the sequence length distribution became broader, with most reads remaining close to 100 bp and a smaller population of shorter reads.

This is consistent with the removal of low-quality terminal bases using the quality-based trimming parameters.

Reads shorter than the specified minimum length of 50 bp were discarded.

**Interpretation:** The broader post-preprocessing length distribution reflects quality-based terminal trimming. Most retained R2 reads remained close to their original length.

##### G. Sequence Duplication Levels

The FastQC sequence-level duplication profile remained almost unchanged after preprocessing.

| Metric | Raw R2 | Trimmed R2 |

|---|---:|---:|

| Sequences remaining if deduplicated | 66.65% | 66.42% |

| Estimated duplicated fraction | 33.35% | 33.58% |

The estimated duplicated fraction changed by only 0.23 percentage points.

The duplication distribution also retained a small population of sequences occurring at higher duplication levels.

These estimates represent identical sequence-level duplication and should not be interpreted as direct measurements of PCR duplicates.

**Interpretation:** Quality-based preprocessing did not substantially alter the sequence-level duplication profile of R2. Coordinate-based duplicate identification will be performed after alignment using Picard MarkDuplicates.

##### H. Adapter Content

Adapter content remained close to zero across read positions in both raw and trimmed R2.

No substantial adapter contamination was visible in either profile.

This observation is consistent with the initial FastQC assessment and the relatively small amount of adapter trimming reported by fastp.

**Interpretation:** No substantial adapter contamination was observed in the trimmed R2 reads.

#### 2.5.6 R2 Comparison Summary

| FastQC module | Observation after preprocessing |

|---|---|

| Per-base sequence quality | Clear improvement, particularly towards the 3′ end |

| Per-sequence quality scores | Lower-quality tail reduced |

| Per-base sequence content | Broadly unchanged |

| Per-sequence GC content | Original distribution pattern persisted |

| Per-base N content | Remained negligible |

| Sequence length distribution | Broader distribution due to trimming |

| Sequence duplication levels | Essentially unchanged |

| Adapter content | Remained negligible |

#### 2.5.7 Combined R1 and R2 Comparison

The raw and trimmed FastQC reports demonstrate that the effect of preprocessing differed between the two read files.

R1 initially exhibited relatively high base quality, with only a gradual decline towards the 3′ end. Consequently, the visual improvement following preprocessing was modest.

R2 initially exhibited a more pronounced decline in terminal base quality. Following preprocessing, the terminal quality profile improved more noticeably, and the lower-quality tail in the per-sequence quality distribution was reduced.

The comparison across both read files is summarised below.

| FastQC module | R1 after preprocessing | R2 after preprocessing |

|---|---|---|

| Per-base sequence quality | Modest improvement | Clear improvement |

| Per-sequence quality scores | Lower-quality tail reduced | Lower-quality tail reduced |

| Per-base sequence content | Broadly unchanged | Broadly unchanged |

| Per-sequence GC content | Original pattern persisted | Original pattern persisted |

| Per-base N content | Remained negligible | Remained negligible |

| Sequence length distribution | Broader due to trimming | Broader due to trimming |

| Sequence duplication levels | Broadly unchanged | Essentially unchanged |

| Adapter content | Remained negligible | Remained negligible |

The comparison indicates that R2 benefited more noticeably from quality-based trimming than R1, consistent with its poorer initial terminal quality.

### 2.6 Discussion

The preprocessing stage retained approximately 94.90% of the original paired-end reads while improving the proportion of bases meeting Q20, Q30 and Q40 quality thresholds.

The numerical improvements were observed in both read files:

- R1 Q20 increased from 95.64% to 98.47%.

- R1 Q30 increased from 90.53% to 93.71%.

- R2 Q20 increased from 93.37% to 97.97%.

- R2 Q30 increased from 87.73% to 92.38%.

The R1 comparison demonstrated that the improvement was relatively modest, as the raw R1 reads already exhibited good sequencing quality.

In contrast, R2 showed a more noticeable improvement in per-base quality, particularly towards the 3′ end. This is consistent with the more pronounced terminal quality deterioration observed during the initial raw-read assessment.

Several FastQC modules remained broadly unchanged after preprocessing. These included GC-content distribution, nucleotide composition, N content, sequence duplication and adapter content.

These observations are consistent with the purpose of quality-based trimming, which primarily removes low-quality terminal bases rather than correcting underlying sequencing-library characteristics.

The sequence length distributions became broader following preprocessing because low-quality terminal bases were removed from reads. Reads shorter than the specified minimum length of 50 bp were discarded.

The sequence-level duplication estimates also remained broadly unchanged. This is expected because quality-based trimming is not intended to identify or remove genomic PCR duplicates.

It is important to distinguish between sequence-level duplication estimates reported by FastQC and coordinate-based duplicate marking. FastQC evaluates identical read sequences, whereas alignment-based duplicate identification uses genomic mapping coordinates and fragment information. Potential PCR duplicates will therefore be evaluated later using Picard MarkDuplicates.

Overall, the results demonstrate that preprocessing improved base quality while retaining approximately 94.90% of the original paired-end read pairs. The improvement was more pronounced in R2, while the overall nucleotide composition and other underlying read characteristics remained broadly consistent.

### 2.7 Conclusion and Next Steps

Preprocessing using fastp retained approximately 94.90% of the original paired-end reads while improving the proportions of bases meeting Q20, Q30 and Q40 quality thresholds.

The raw-versus-trimmed FastQC comparison demonstrated:

- A modest improvement in R1 base quality.

- A more pronounced improvement in R2 terminal base quality.

- Reduced lower-quality tails in the per-sequence quality distributions.

- Broadly unchanged nucleotide composition and GC-content distributions.

- Negligible N content and adapter contamination.

- Broader sequence length distributions due to quality-based trimming.

- Essentially unchanged sequence-level duplication estimates.

The results indicate that quality-based preprocessing improved the sequencing quality of the retained reads without substantially altering their overall characteristics.

The original FASTQ files have been preserved, and the preprocessed paired-end reads are available for downstream analysis.

The next stage will involve preparation of the GRCh38 human reference genome, followed by alignment of the trimmed paired-end reads using BWA-MEM.

**Stage 2 status: Completed — Read preprocessing and post-preprocessing quality assessment of R1 and R2.**

---
**Next stage: Stage 3 — Reference Genome Preparation (GRCh38).**
## Stage 3 — Reference Genome Preparation (GRCh38)
### 3.1 Objective
The objective of this stage was to obtain and inspect the human GRCh38 reference genome required for alignment of the preprocessed paired-end WES reads.

A reference genome provides the coordinate framework against which sequencing reads are aligned. In this workflow, the GRCh38 reference was used by BWA-MEM during read alignment and by downstream tools during variant calling and annotation.
### 3.2 Reference Genome Selection
The reference selected for this workflow was the Broad Institute GATK resource:
- Reference build: GRCh38
- Reference file: Homo_sapiens_assembly38.fasta
- Source: Broad Institute public GATK reference resources
- Format: FASTA
The reference was downloaded to the external SSD to keep large genomic data files separate from the project scripts, reports and figures.
### 3.3 Directory Organisation
A dedicated directory was created for the GRCh38 reference files:
$DATA/reference/GRCh38/
The reference FASTA was stored at:
$DATA/reference/GRCh38/Homo_sapiens_assembly38.fasta
Here, $DATA refers to the external SSD data directory used throughout this project.
### 3.4 Reference Download
The reference was downloaded using curl.

An initial download URL returned an XML AccessDenied response rather than the FASTA file. The incomplete file was inspected and removed. The download was then restarted using the corrected Broad public-reference bucket URL.

The corrected download command was:
curl -L --fail --show-error \
  -o Homo_sapiens_assembly38.fasta \
  "https://storage.googleapis.com/gcp-public-data--broad-references/hg38/v0/Homo_sapiens_assembly38.fasta"
The first attempt transferred part of the file but did not complete. The download was resumed using HTTP range continuation:
curl -L --fail --show-error \
  -C - \
  -o Homo_sapiens_assembly38.fasta \
  "https://storage.googleapis.com/gcp-public-data--broad-references/hg38/v0/Homo_sapiens_assembly38.fasta"
The resumed download completed successfully.
### 3.5 Initial FASTA Inspection
The downloaded file was inspected using basic shell commands:
ls -lh Homo_sapiens_assembly38.fasta
head -n 6 Homo_sapiens_assembly38.fasta
file Homo_sapiens_assembly38.fasta
The inspection returned the following observations:
- The file size was approximately 3.0 GB.
- The file was identified as ASCII text, consistent with a plain-text FASTA file.
- The first sequence header identified chromosome 1 (chr1).
- The chromosome 1 header included the sequence length LN:248956422 and the assembly annotation AS:GRCh38.
- The header also contained an M5 sequence checksum field.
The beginning of the FASTA file contained N bases in the reference sequence. These represent positions for which the reference assembly does not provide a resolved nucleotide and are valid in reference genome files.

The number of FASTA sequence records was counted using:
grep -c "^>" Homo_sapiens_assembly38.fasta
This returned 3,366 sequence records.

The headers were also inspected using:
grep "^>" Homo_sapiens_assembly38.fasta | head -20
grep "^>" Homo_sapiens_assembly38.fasta | tail -10
The records included the primary chromosome sequences and additional reference contigs, including HLA-DRB1 allele sequences. Therefore, the file contains more than only the 24 primary chromosome records.
### 3.6 Reference Integrity Verification
The file size, FASTA format and sequence headers were consistent with the expected Broad GRCh38 reference resource.

The primary chromosome check identified the expected 25 records: chr1–`chr22`, chrX, chrY and chrM. The complete FASTA contained 3,366 sequence records, including additional reference sequences such as HLA-DRB1 alleles.

A whole-file SHA-256 checksum was calculated using:
shasum -a 256 Homo_sapiens_assembly38.fasta
The resulting checksum was:
93157a161863464c9435062fd67c173fdaf99cb8b32f1455018361387ffa5564
This value exactly matched a published SHA-256 checksum for the Broad GATK Homo_sapiens_assembly38.fasta reference file. The matching checksum confirms that the downloaded file is consistent with the published reference file.

The M5 values present in individual FASTA headers refer to individual reference sequences; they are not checksums of the complete FASTA file.

Reference integrity verification: Passed.
### 3.7 BWA Index Construction
BWA version 0.7.19-r1273 was used to build the alignment index from the GRCh38 FASTA reference.

The command was:
bwa index Homo_sapiens_assembly38.fasta
BWA completed the indexing process successfully. The log reported:
- Burrows-Wheeler Transform construction completed in 711 iterations.
- BWT construction time: 1,296.02 seconds.
- Suffix array construction time: 715.19 seconds.
- Total real elapsed time: 2,650.332 seconds (approximately 44 minutes and 10 seconds).
- CPU time: 2,040.531 seconds.
The five expected BWA index files were present after execution:
File	Observed size
Homo_sapiens_assembly38.fasta.amb	20 KB
Homo_sapiens_assembly38.fasta.ann	445 KB
Homo_sapiens_assembly38.fasta.bwt	3.0 GB
Homo_sapiens_assembly38.fasta.pac	767 MB
Homo_sapiens_assembly38.fasta.sa	1.5 GB


The SAMtools FASTA index (.fai, 157 KB) and GATK sequence dictionary (.dict, 621 KB) were also present. The .fai and .dict each contained 3,366 sequence entries, matching the number of records in the reference FASTA.
### 3.8 Stage 3 Summary
The GRCh38 reference preparation tasks have been completed:
1. The Broad GATK GRCh38 reference FASTA was downloaded.
2. Initial FASTA inspection identified 3,366 sequence records, including the 25 primary chromosome sequences and additional contigs.
3. The whole-file SHA-256 checksum matched the published checksum recorded for this reference file.
4. The SAMtools FASTA index (.fai) was generated and verified to contain 3,366 entries.
5. The GATK sequence dictionary (.dict) was generated and verified to contain 3,366 sequence entries.
6. The BWA index was generated successfully, and all five expected index files were confirmed present.
The reference FASTA remains unchanged; the .fai, .dict and BWA index files are supporting files used by downstream tools.

Stage 3 status: Completed — GRCh38 reference downloaded, integrity-verified, indexed with SAMtools and BWA, and accompanied by a GATK sequence dictionary.

## Stage 4 — Read Alignment Using BWA-MEM

### 4.1 Objective

The objective of this stage was to align the quality-controlled paired-end sequencing reads against the GRCh38 reference genome using BWA-MEM.

The trimmed FASTQ files generated during Stage 2 were used as input. The resulting alignments were subsequently converted into BAM format, sorted by genomic coordinates, indexed, and evaluated using SAMtools.

### 4.2 Input Files

| File | Description |
|---|---|
| `SRR1611184_1.trimmed.fastq.gz` | Trimmed forward reads (R1) |
| `SRR1611184_2.trimmed.fastq.gz` | Trimmed reverse reads (R2) |
| `Homo_sapiens_assembly38.fasta` | GRCh38 reference genome |

### 4.3 Alignment Using BWA-MEM

BWA-MEM was used to align paired-end sequencing reads against the GRCh38 reference genome.

BWA-MEM identifies maximal exact matches (MEMs) between reads and the reference, then extends these matches to determine suitable alignment locations.

Both forward and reverse reads were supplied together, allowing BWA-MEM to use paired-end information, including read orientation and insert-size estimates.

**Command executed:**

```bash
bwa mem -t 4 \
  "$REF" \
  "$DATA/trimmed/SRR1611184_1.trimmed.fastq.gz" \
  "$DATA/trimmed/SRR1611184_2.trimmed.fastq.gz" \
  > "$DATA/results/SRR1611184.sam"
```

**Execution details:**

- BWA version: 0.7.19-r1273
- Threads: 4
- Output format: SAM
- Output file: `SRR1611184.sam`
- Output file size: approximately 36 GB
- Real execution time: 3,476.238 seconds (approximately 58 minutes)
- CPU time: 10,026.753 seconds

The alignment completed successfully. The SAM header contained reference sequence information and the BWA program record. Actual alignment records were also inspected to verify chromosome positions, mapping qualities, CIGAR strings, and paired-end flags.

### 4.4 SAM to BAM Conversion and Coordinate Sorting

The SAM file stores alignment information in a human-readable text format. However, SAM files are comparatively large and less efficient for downstream processing.

SAMtools was used to convert the SAM file into compressed BAM format and sort the alignments by genomic coordinates.

**Command executed:**

```bash
samtools sort \
  -@ 4 \
  -m 2G \
  -O BAM \
  -o "$DATA/results/SRR1611184.sorted.bam" \
  "$DATA/results/SRR1611184.sam"
```

The sorting process generated temporary BAM chunks, which were subsequently merged into the final coordinate-sorted BAM file.

**Output:**

`SRR1611184.sorted.bam`

Final file size: approximately 7.6 GB.

Coordinate sorting arranges alignment records according to their genomic positions. This is required for efficient regional access and several downstream operations, including duplicate marking and variant calling.

### 4.5 BAM Integrity Verification

The resulting BAM file was checked using SAMtools quickcheck.

**Command:**

```bash
samtools quickcheck -v \
  "$DATA/results/SRR1611184.sorted.bam"
```

The command completed without producing any error messages.

The BAM header was also inspected:

```bash
samtools view -H \
  "$DATA/results/SRR1611184.sorted.bam" | head -n 5
```

The header contained:

```text
@HD VN:1.5 SO:coordinate
```

The `SO:coordinate` field confirms that the BAM file is coordinate-sorted.

### 4.6 BAM Indexing

A BAM index was generated using SAMtools.

**Command executed:**

```bash
samtools index -@ 4 \
  "$DATA/results/SRR1611184.sorted.bam"
```

The following index file was successfully generated:

`SRR1611184.sorted.bam.bai`

File size: approximately 3.8 MB.

The BAI index allows efficient retrieval of alignment records from specific genomic regions without scanning the entire BAM file.

### 4.7 Alignment Quality Control Using SAMtools

After generating the sorted and indexed BAM file, alignment quality was evaluated using two SAMtools utilities: `flagstat` and `stats`.

#### 4.7.1 SAMtools Flagstat

**Command executed:**

```bash
samtools flagstat \
  "$DATA/results/SRR1611184.sorted.bam" \
  > "$DATA/results/SRR1611184.flagstat.txt"
```

The command generated a summary of alignment statistics.

**Results:**

| Metric | Result |
|---|---:|
| Total alignment records | 121,172,931 |
| Primary alignment records | 120,781,334 |
| Supplementary alignments | 391,597 |
| Primary mapped reads | 120,630,939 |
| Primary unmapped reads | 150,395 |
| Mapping rate | 99.88% |
| Properly paired reads | 119,287,554 |
| Properly paired percentage | 98.76% |
| Singleton reads | 3,185 |
| Reads with mates mapped to a different chromosome | 1,144,512 |
| Marked duplicate reads | 0 |

**Interpretation:**

The primary mapping rate of 99.88% indicates that nearly all primary reads were successfully aligned against the GRCh38 reference genome.

The properly paired percentage of 98.76% indicates that most read pairs satisfied BWA-MEM's paired-end alignment criteria, including expected orientation and distance.

A total of 391,597 supplementary alignment records were reported. These represent additional alignment segments rather than additional sequenced reads.

The duplicate count was zero because duplicate marking had not yet been performed. This does not indicate that the sequencing data contains no PCR duplicates.

#### 4.7.2 Detailed Alignment Statistics Using SAMtools Stats

**Command executed:**

```bash
samtools stats \
  "$DATA/results/SRR1611184.sorted.bam" \
  > "$DATA/results/SRR1611184.stats.txt"
```

Selected results:

| Metric | Result |
|---|---:|
| Primary sequences | 120,781,334 |
| Reads mapped | 120,630,939 |
| Reads unmapped | 150,395 |
| Reads properly paired | 119,287,554 |
| Reads with MAPQ 0 | 16,330,356 |
| Supplementary alignments | 391,597 |
| Mismatches | 26,159,985 |
| Error rate | 0.002202970 |
| Average read length | 98 bp |
| Average base quality | 36.6 |
| Mean insert size | 234.8 bp |
| Insert-size standard deviation | 33.6 bp |
| Inward-oriented pairs | 59,692,975 |

**Interpretation:**

The average aligned read length was 98 bp, consistent with the quality-controlled reads generated during preprocessing.

The mismatch rate was approximately 0.2203%, calculated using the mismatch count relative to the aligned bases reported by SAMtools. This is an alignment mismatch rate and should not be interpreted directly as the sequencing error rate because genuine genetic variation can also contribute to mismatches.

The mean insert size estimated from alignment information was 234.8 bp, with a standard deviation of 33.6 bp.

The majority of read pairs exhibited the expected inward-facing orientation associated with conventional paired-end sequencing.

The insert-size estimate differs from the 169 bp peak reported by fastp. These values are derived using different methods and should not be treated as directly interchangeable statistics.

### 4.8 Mapping Quality Analysis

Mapping quality (MAPQ) represents the aligner's confidence in the genomic placement of a read.

Higher MAPQ values indicate greater confidence, while MAPQ 0 indicates an ambiguous or insufficiently confident placement.

The mapping-quality distribution was extracted from the SAMtools statistics report.

**Command executed:**

```bash
grep "^MAPQ" "$DATA/results/SRR1611184.stats.txt"
```

The results were converted into a CSV file containing mapping-quality scores and their corresponding read counts.

```bash
awk '$1 == "MAPQ" {
    print $2 "," $3
}' "$DATA/results/SRR1611184.stats.txt" \
> "$DATA/results/SRR1611184_mapq_distribution.csv"
```

The resulting CSV contained 61 rows, representing MAPQ scores from 0 to 60.

#### Mapping Quality Distribution

A Python script was used to generate a bar plot of the mapping-quality distribution.

The Y-axis was displayed on a logarithmic scale to make differences across the wide range of read counts visible.

**Figure: Mapping Quality Distribution — SRR1611184**

Output file:

`results/figures/SRR1611184_mapq_distribution.png`

![Mapping quality distribution for SRR1611184](figures/SRR1611184_mapq_distribution.png)

*Figure: Mapping quality distribution of aligned reads.*

**Observations:**

- MAPQ 60: 94,340,141 reads, approximately 78.2% of primary mapped reads.
- MAPQ 0: 16,330,356 reads, approximately 13.54% of primary mapped reads.
- The remaining approximately 8.3% of primary mapped reads had intermediate MAPQ scores.

The distribution exhibited prominent peaks at MAPQ 0 and MAPQ 60.

The large MAPQ 60 peak indicates that most mapped reads received the highest mapping-quality score reported by BWA-MEM.

The MAPQ 0 peak indicates that a subset of reads had ambiguous genomic placements. Potential explanations include repetitive genomic regions, paralogous sequences, pseudogenes, and multiple plausible alignment locations.

These reads should not automatically be discarded. Their suitability for downstream analysis will depend on the variant-calling strategy and filtering criteria.

### 4.9 Overall Interpretation

The alignment results indicate successful mapping of the NA12878 paired-end sequencing reads against the GRCh38 reference genome.

The primary mapping rate was 99.88%, while 98.76% of reads were classified as properly paired.

The mismatch rate was approximately 0.2203%, and the mapping-quality distribution showed that approximately 78.2% of primary mapped reads received MAPQ 60.

Although these results are encouraging, mapping rate alone does not establish the completeness or reliability of coverage across the targeted exome. Coverage depth, coverage breadth, duplicate rates, and other alignment-quality metrics must also be evaluated.

### 4.10 Stage 4 Outputs

| File | Description |
|---|---|
| `SRR1611184.sam` | Raw alignment output from BWA-MEM |
| `SRR1611184.sorted.bam` | Coordinate-sorted BAM file |
| `SRR1611184.sorted.bam.bai` | BAM index |
| `SRR1611184.flagstat.txt` | Alignment summary |
| `SRR1611184.stats.txt` | Detailed alignment statistics |
| `SRR1611184_mapq_distribution.csv` | Mapping-quality data |
| `SRR1611184_mapq_distribution.png` | Mapping-quality distribution plot |

### 4.11 Stage 4 Status

**Read alignment, BAM conversion, coordinate sorting, indexing, and initial alignment QC: Completed.**

Additional alignment evaluation, particularly coverage analysis and duplicate assessment, remains to be performed before proceeding with downstream variant-calling preparation.

### 4.12 Exome Target Coverage Assessment

#### 4.12.1 Objective

Following alignment and initial BAM quality control, coverage across the targeted exome regions was evaluated.

The objective was to assess sequencing depth and coverage breadth across the genomic regions targeted by the SeqCap EZ Exome Library v3.0 capture design.

Coverage analysis was performed using **Mosdepth v0.3.14**.

#### 4.12.2 Preparation of the Capture Target BED File

The sequencing experiment used the SeqCap EZ Exome Library v3.0 capture design. The corresponding primary-target BED file was obtained in the hg19 assembly.

Since the alignment was performed against GRCh38, the target coordinates needed to be converted to the same reference assembly.

The following steps were performed:

1. Downloaded the SeqCap EZ Exome v3 hg19 primary-target BigBed file.
2. Converted the BigBed file into BED format using `bigBedToBed`.
3. Downloaded the UCSC hg19-to-hg38 chain file.
4. Converted the target coordinates from hg19 to hg38 using UCSC LiftOver.
5. Restricted the resulting BED file to the primary chromosomes (chr1–chr22, chrX and chrY).

The original BED file contained 242,232 intervals. After LiftOver, the mapped BED contained 241,932 records. Some original intervals were split into multiple mapped intervals during conversion, while 300 original intervals were reported as unmapped.

The final primary-chromosome BED file contained **241,745 target intervals**.

The chromosome names in the final BED file were checked against the GRCh38 FASTA index. No unmatched chromosome names were identified.

#### 4.12.3 Coverage Calculation Using Mosdepth

Mosdepth was used to calculate sequencing depth across the target intervals.

The following command was executed:

```bash
mosdepth \
  -t 4 \
  --by SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed \
  --thresholds 1,10,20,30 \
  "$DATA/results/SRR1611184_exome" \
  "$DATA/results/SRR1611184.sorted.bam"
```

The parameters were:

| Parameter | Purpose |
|---|---|
| `-t 4` | Use four processing threads |
| `--by` | Calculate coverage for each target interval in the BED file |
| `--thresholds 1,10,20,30` | Calculate the number of bases reaching at least 1×, 10×, 20× and 30× coverage |
| Output prefix | Specify the location and prefix for generated files |

Mosdepth generated global and regional coverage summaries, per-base coverage data, interval-level coverage data and threshold-based coverage results.

#### 4.12.4 Mean Target Coverage

The Mosdepth summary reported the following statistics for the target regions:

| Metric | Result |
|---|---:|
| Total target bases | 63,504,140 |
| Total depth across target bases | 6,221,729,052 |
| Mean target coverage | 97.97× |
| Minimum coverage | 0× |
| Maximum coverage | 10,986× |

The mean target depth was approximately **97.97×**.

However, mean depth alone does not describe how uniformly the target regions were covered. Therefore, coverage breadth was also evaluated using the threshold-based output.

#### 4.12.5 Percentage of Target Bases at Different Coverage Thresholds

The Mosdepth threshold output was aggregated to calculate the percentage of target bases reaching different sequencing-depth thresholds.

The total number of target bases was 63,504,140.

| Coverage threshold | Covered bases | Percentage of target bases |
|---|---:|---:|
| ≥1× | 62,687,741 | 98.71% |
| ≥10× | 59,821,433 | 94.20% |
| ≥20× | 56,722,983 | 89.32% |
| ≥30× | 52,124,874 | 82.08% |

The results indicate that 98.71% of the target bases had at least one read covering them, while 94.20% had coverage of at least 10×.

Approximately 82.08% of the target bases reached a depth of at least 30×.

Coverage decreased as the minimum depth threshold increased, indicating that sequencing depth was not uniform across all target positions.

#### 4.12.6 Distribution of Mean Coverage Across Target Intervals

The regional coverage output was used to examine the mean sequencing depth of individual target intervals.

A total of 241,745 intervals were evaluated and grouped according to their mean coverage.

| Mean interval depth | Number of intervals | Percentage |
|---|---:|---:|
| Below 10× | 9,445 | 3.91% |
| 10–19.99× | 8,587 | 3.55% |
| 20–29.99× | 15,242 | 6.30% |
| 30–99.99× | 121,722 | 50.35% |
| ≥100× | 86,749 | 35.88% |
| **Total** | **241,745** | **100%** |

Approximately 86.23% of the target intervals had a mean depth of at least 30×.

A substantial proportion of intervals (35.88%) had mean coverage of at least 100×. This contributes to the relatively high overall mean target depth.

However, interval-level mean coverage does not necessarily indicate that every base within an interval has adequate coverage.

#### 4.12.7 Zero-Coverage Target Intervals

The regional coverage output was further examined to identify target intervals with exactly zero mean coverage.

The results were:

| Metric | Result |
|---|---:|
| Total target intervals | 241,745 |
| Zero-coverage intervals | 974 |
| Percentage of zero-coverage intervals | 0.40% |
| Intervals with non-zero coverage | 240,771 |
| Mean length of zero-coverage intervals | 210.24 bp |

The zero-coverage intervals were further grouped according to their lengths.

| Interval length | Number of intervals |
|---|---:|
| Below 100 bp | 0 |
| 100–249 bp | 778 |
| 250 bp or longer | 196 |
| **Total** | **974** |

The majority of zero-coverage intervals (778 out of 974) were between 100 and 249 bp in length.

The presence of zero-coverage intervals indicates that a small subset of the targeted regions did not receive detectable aligned-read coverage in the current BAM file.

Potential explanations include capture inefficiency, sequence composition, repetitive regions, alignment difficulty and differences introduced during genome assembly conversion. The available coverage results alone are insufficient to establish the cause.

#### 4.12.8 Interpretation of Coverage Results

The coverage assessment demonstrated a mean target depth of 97.97×, with 94.20% of target bases reaching at least 10× coverage and 82.08% reaching at least 30× coverage.

Although most target intervals had a mean depth of at least 30×, coverage was not uniform across the entire exome.

The presence of high-depth intervals alongside low- and zero-coverage intervals indicates variation in sequencing depth across the capture targets.

These findings are important for downstream variant analysis because regions with insufficient coverage may have reduced sensitivity for variant detection.

An important limitation is that coverage was calculated using the coordinate-sorted BAM **before duplicate marking**. Consequently, PCR duplicates may contribute to the reported depth and inflate the estimated coverage. Duplicate-adjusted coverage will need to be evaluated after duplicate marking.

#### 4.12.9 Stage 4 Outputs

| File | Description |
|---|---|
| `SRR1611184_exome.mosdepth.summary.txt` | Global and regional coverage summary |
| `SRR1611184_exome.mosdepth.global.dist.txt` | Global coverage distribution |
| `SRR1611184_exome.mosdepth.region.dist.txt` | Regional coverage distribution |
| `SRR1611184_exome.regions.bed.gz` | Mean coverage for individual target intervals |
| `SRR1611184_exome.thresholds.bed.gz` | Number of bases reaching specified coverage thresholds |
| `SRR1611184_exome.per-base.bed.gz` | Per-base coverage information |
| `SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed` | Final GRCh38 primary-chromosome target BED file |

#### 4.12.10 Stage 4 Status

**Read alignment, BAM conversion, coordinate sorting, indexing, initial alignment quality control, and preliminary exome target coverage assessment: Completed.**

Duplicate marking and duplicate-adjusted coverage assessment remain to be performed before proceeding with downstream variant-calling preparation.
---

## Stage 5 — Duplicate Marking Using Picard MarkDuplicates

### 5.1 Objective

The objective of this stage was to identify and mark potential PCR and optical duplicates in the coordinate-sorted BAM file generated during Stage 4.

During library preparation, DNA fragments may undergo PCR amplification. Consequently, multiple sequencing reads may originate from the same original DNA fragment.

These duplicate reads can contribute to artificially increased sequencing depth and may affect downstream variant analysis. Duplicate marking helps identify such reads so that downstream tools can account for them appropriately.

### 5.2 Input Files

| File | Description |
|---|---|
| `SRR1611184.sorted.bam` | Coordinate-sorted BAM file generated during Stage 4 |
| `Homo_sapiens_assembly38.fasta` | GRCh38 reference genome used during alignment |

### 5.3 Tool Used

Duplicate marking was performed using **Picard MarkDuplicates**.

The version invoked was:

- Picard version: `2.20.4-SNAPSHOT`

Picard identifies duplicate reads using alignment positions, paired-end information and fragment orientation.

For paired-end sequencing, reads originating from the same DNA fragment are grouped based on their alignment characteristics. One representative is retained as non-duplicate, while the other reads in the group are marked as duplicates.

### 5.4 Duplicate Marking

The following command was executed:

```bash
picard MarkDuplicates \
  I="$DATA/results/SRR1611184.sorted.bam" \
  O="$DATA/results/SRR1611184.dedup.bam" \
  M="$DATA/results/SRR1611184.duplicate_metrics.txt" \
  CREATE_INDEX=true \
  VALIDATION_STRINGENCY=STRICT \
  TMP_DIR="$DATA/tmp"
```

The parameters were:

| Parameter | Purpose |
|---|---|
| `I` | Input coordinate-sorted BAM |
| `O` | Output duplicate-marked BAM |
| `M` | Output duplicate metrics file |
| `CREATE_INDEX=true` | Generate a BAM index |
| `VALIDATION_STRINGENCY=STRICT` | Apply strict input validation |
| `TMP_DIR` | Specify the temporary working directory |

The `REMOVE_DUPLICATES` option was left at its default value of `false`. Therefore, duplicate reads were retained in the output BAM and marked using the duplicate flag rather than being physically removed.

### 5.5 Execution Results

Picard completed duplicate marking successfully.

Execution details:

| Metric | Result |
|---|---|
| Picard version | 2.20.4-SNAPSHOT |
| Records processed | 121,025,721 |
| Records marked as duplicates | 23,503,061 |
| Optical duplicate clusters | 0 |
| Execution time | 47 minutes 29 seconds |

The output files were generated successfully:

- `SRR1611184.dedup.bam`
- `SRR1611184.dedup.bai`
- `SRR1611184.duplicate_metrics.txt`

The duplicate-marked BAM was approximately 8.0 GB in size.

### 5.6 Duplicate Metrics

The Picard duplication metrics file was inspected to evaluate the extent of duplication.

The reported metrics were:

| Metric | Result |
|---|---:|
| Unpaired reads examined | 3,185 |
| Read pairs examined | 60,313,877 |
| Secondary or supplementary records | 391,597 |
| Unmapped reads | 150,395 |
| Unpaired read duplicates | 1,343 |
| Read-pair duplicates | 11,750,859 |
| Read-pair optical duplicates | 0 |
| Percentage duplication | 19.4834% |
| Estimated library size | 133,951,550 |

The estimated duplicate fraction was approximately **19.48%**.

This indicates that a proportion of the sequenced fragments were identified as potential duplicates based on their alignment characteristics.

The estimated library size represents Picard's estimate of the number of distinct original DNA molecules in the sequencing library.

### 5.7 Interpretation of Duplicate Metrics

Picard identified 11,750,859 duplicate read pairs and 1,343 unpaired duplicate reads.

The duplicate percentage of 19.48% is calculated by Picard using its duplication metrics and should not be derived directly from the number of duplicate alignment records.

The duplication estimates reported by different tools are not directly interchangeable:

- FastQC estimates sequence-level duplication by examining identical read sequences.
- fastp reports a sequence-based duplication estimate.
- Picard identifies duplicates using genomic alignment positions and paired-end fragment information.

Therefore, the 19.48% Picard estimate is a more relevant measure of coordinate-based duplication for this alignment dataset.

Picard reported zero optical duplicate clusters. This does not indicate the absence of duplicates; rather, no optical duplicates were identified by its optical duplicate detection procedure.

### 5.8 Verification of the Duplicate-Marked BAM

The output files were inspected using:

```bash
ls -lh \
  "$DATA/results/SRR1611184.dedup.bam" \
  "$DATA/results/SRR1611184.dedup.bai" \
  "$DATA/results/SRR1611184.duplicate_metrics.txt"
```

BAM integrity was checked using:

```bash
samtools quickcheck -v \
  "$DATA/results/SRR1611184.dedup.bam"
```

The command completed without producing any error messages.

The duplicate-marked BAM was further evaluated using:

```bash
samtools flagstat \
  "$DATA/results/SRR1611184.dedup.bam"
```

The resulting statistics were:

| Metric | Result |
|---|---:|
| Total alignment records | 121,172,931 |
| Primary alignment records | 120,781,334 |
| Supplementary alignments | 391,597 |
| Duplicate records | 23,503,061 |
| Primary duplicate records | 23,503,061 |
| Primary mapped reads | 120,630,939 |
| Mapping rate | 99.88% |
| Properly paired reads | 119,287,554 |
| Properly paired percentage | 98.76% |

The duplicate count reported by SAMtools matched the number of records marked as duplicates in the Picard execution log.

The total number of alignment records remained unchanged compared with the original coordinate-sorted BAM. This confirms that duplicate records were marked rather than removed.

The mapping rate and properly paired percentage also remained unchanged, as duplicate marking does not modify the genomic alignment positions.

### 5.9 Important Consideration for Downstream Analysis

The output file is named `SRR1611184.dedup.bam`, but it contains the duplicate reads with their duplicate flags set. It is not a physically deduplicated BAM.

This approach preserves the original alignment information while allowing downstream tools to exclude or account for duplicate reads.

The coverage assessment performed in Stage 4 used the original coordinate-sorted BAM, before duplicate marking. Therefore, the previously reported mean target coverage of 97.97× includes potential duplicate contributions.

Duplicate-adjusted coverage should be evaluated separately using the duplicate-marked BAM with duplicate reads excluded from the coverage calculation.

### 5.10 Stage 5 Outputs

| File | Description |
|---|---|
| `SRR1611184.dedup.bam` | Coordinate-sorted BAM with duplicate records marked |
| `SRR1611184.dedup.bai` | Index for the duplicate-marked BAM |
| `SRR1611184.duplicate_metrics.txt` | Picard duplicate-marking metrics |

### 5.11 Stage 5 Status

**Duplicate identification, marking, metrics generation, BAM indexing and integrity verification: Completed.**

The duplicate-marked BAM is ready for downstream processing. The next stage will involve Base Quality Score Recalibration (BQSR) using GATK and a compatible set of known variant sites.

**Next stage: Stage 6 — Base Quality Score Recalibration (BQSR).**
## Stage 6 — Base Quality Score Recalibration (BQSR) Using GATK

### 6.1 Objective

The objective of this stage was to recalibrate base quality scores in the duplicate-marked BAM file using the Genome Analysis Toolkit (GATK).

Sequencing platforms assign quality scores to individual bases to represent the estimated probability of an incorrect base call. However, systematic biases associated with sequencing cycles, nucleotide context and other technical factors may cause the reported quality scores to differ from the observed error rates.

Base Quality Score Recalibration (BQSR) models these systematic differences using known variant sites and recalibrates the reported base quality scores accordingly.

### 6.2 Input Files

The following files were used:

| File | Description |
|---|---|
| `SRR1611184.dedup.bam` | Coordinate-sorted BAM with duplicate reads marked |
| `Homo_sapiens_assembly38.fasta` | GRCh38 reference genome |
| `Homo_sapiens_assembly38.dbsnp138.vcf.gz` | dbSNP known-sites resource |
| `Mills_and_1000G_gold_standard.indels.hg38.vcf.gz` | Known indel resource |

Both known-sites resources were obtained from the Broad Institute GATK GRCh38 resource collection.

The compressed VCF files were checked for integrity, and their indexes were verified.

### 6.3 Read Group Assignment

Before performing BQSR, the BAM file was inspected for read group information.

The original BWA-MEM alignment did not contain a read group header. Since GATK uses read group information during recalibration, read groups were added using Picard AddOrReplaceReadGroups.

The following metadata was assigned:

| Read group field | Value |
|---|---|
| RGID | SRR1611184 |
| RGLB | NA12878_WES |
| RGPL | ILLUMINA |
| RGPU | SRR1611184 |
| RGSM | NA12878 |

The output BAM file was:

`SRR1611184.rg.bam`

The read group header was inspected to confirm that the metadata had been added successfully.

The RGPU value was assigned using the SRA accession as a practical identifier because the original flowcell and lane information was not recovered from the available read names.

### 6.4 BaseRecalibrator

GATK BaseRecalibrator was used to analyse the base quality scores and estimate systematic sequencing errors.

The command executed was:

```bash
"$GATK" BaseRecalibrator \
  -R "$REF" \
  -I "$DATA/results/SRR1611184.rg.bam" \
  --known-sites "$DATA/known_sites/Homo_sapiens_assembly38.dbsnp138.vcf.gz" \
  --known-sites "$DATA/known_sites/Mills_and_1000G_gold_standard.indels.hg38.vcf.gz" \
  -O "$DATA/results/SRR1611184.recal.table"
```

The known-sites resources were used to distinguish likely genuine genomic variation from sequencing errors during model construction.

BaseRecalibrator generated a recalibration table containing the estimated quality adjustments.

#### Execution results

| Metric | Result |
|---|---:|
| GATK version | 4.7.0.0 |
| Records processed | 121,172,931 |
| Reads recalibrated | 83,933,754 |
| Reads filtered | 37,239,177 |
| Output file | `SRR1611184.recal.table` |
| Output size | Approximately 842 KB |

The reported read filters included:

- MappingQualityNotZeroReadFilter: 16,623,663 reads
- NotDuplicateReadFilter: 20,615,514 reads

The duplicate reads were retained in the BAM file but excluded from the BQSR model training process.

The recalibration table contained the following covariates:

- ReadGroupCovariate
- QualityScoreCovariate
- ContextCovariate
- CycleCovariate

### 6.5 ApplyBQSR

After generating the recalibration table, GATK ApplyBQSR was used to apply the calculated quality adjustments to the BAM file.

The command executed was:

```bash
"$GATK" ApplyBQSR \
  -R "$REF" \
  -I "$DATA/results/SRR1611184.rg.bam" \
  --bqsr-recal-file "$DATA/results/SRR1611184.recal.table" \
  -O "$DATA/results/SRR1611184.recal.bam"
```

The recalibration process completed successfully.

#### Execution results

| Metric | Result |
|---|---:|
| Records processed | 121,172,931 |
| Reads filtered by WellformedReadFilter | 0 |
| Output BAM | `SRR1611184.recal.bam` |
| Output size | Approximately 9.8 GB |

The resulting BAM file was checked using SAMtools quickcheck and passed the integrity check.

A BAM index was generated using:

```bash
samtools index -@ 4 "$DATA/results/SRR1611184.recal.bam"
```

### 6.6 Interpretation

BQSR adjusts base quality scores to account for systematic differences between reported and empirically estimated sequencing error probabilities.

The recalibrated BAM file preserves the alignment information while updating the base quality scores.

Duplicate reads remain present in the BAM file with their duplicate flags. Their exclusion from BQSR model training does not mean that they were physically removed.

### 6.7 Stage 6 Outputs

| File | Description |
|---|---|
| `SRR1611184.rg.bam` | BAM file containing read group metadata |
| `SRR1611184.rg.bai` | Index for the read-group BAM |
| `SRR1611184.recal.table` | BQSR recalibration table |
| `SRR1611184.recal.bam` | BAM file with recalibrated base quality scores |
| `SRR1611184.recal.bam.bai` | Index for the recalibrated BAM |

**Stage 6 status: Completed — Read group assignment, BQSR model construction and application of base quality recalibration.**

---

## Stage 7 — Germline Variant Discovery Using GATK HaplotypeCaller

### 7.1 Objective

The objective of this stage was to identify candidate germline variants from the recalibrated whole-exome sequencing reads.

GATK HaplotypeCaller was used to identify potential SNPs and indels by analysing sequencing reads and performing local haplotype assembly.

The analysis was restricted to the targeted exome regions represented by the SeqCap EZ Exome Library v3.0 BED file.

### 7.2 Input Files

| File | Description |
|---|---|
| `SRR1611184.recal.bam` | Recalibrated alignment file |
| `Homo_sapiens_assembly38.fasta` | GRCh38 reference genome |
| `SeqCap_EZ_Exome_v3_hg38_primary_chromosomes.bed` | GRCh38 exome target intervals |

### 7.3 HaplotypeCaller Methodology

HaplotypeCaller identifies candidate variants through local assembly of sequencing reads.

Instead of evaluating every genomic position independently, it identifies active regions containing evidence of variation and constructs possible haplotypes from the reads in those regions.

These haplotypes are compared against the reference sequence, and genotype likelihoods are calculated.

This approach enables the detection of both single-nucleotide polymorphisms and small insertions and deletions.

### 7.4 Execution

HaplotypeCaller was executed in GVCF mode.

The command used was:

```bash
export JAVA_TOOL_OPTIONS="-Xmx6g"

"$GATK" HaplotypeCaller \
  -R "$REF" \
  -I "$DATA/results/SRR1611184.recal.bam" \
  -L "$BED" \
  -ERC GVCF \
  --native-pair-hmm-threads 4 \
  -O "$DATA/results/SRR1611184.g.vcf.gz"
```

The parameters were:

| Parameter | Purpose |
|---|---|
| `-R` | Specify the GRCh38 reference genome |
| `-I` | Input recalibrated BAM |
| `-L` | Restrict analysis to exome target intervals |
| `-ERC GVCF` | Generate a genomic VCF containing variant and reference-confidence information |
| `--native-pair-hmm-threads 4` | Use four threads for PairHMM calculations |
| `-O` | Specify the output GVCF |

### 7.5 Execution Results

HaplotypeCaller completed successfully.

| Metric | Result |
|---|---:|
| GATK version | 4.7.0.0 |
| Total regions processed | 377,460 |
| Reads processed | 96,183,101 |
| Output file | `SRR1611184.g.vcf.gz` |
| Output size | Approximately 65 MB |

The output GVCF contained the sample NA12878.

It included reference-confidence blocks as well as candidate variant records.

Reference-confidence blocks represent genomic regions where the sample is considered consistent with the reference, while candidate variant records contain alternate alleles supported by the sequencing reads.

The GVCF also contained `<NON_REF>` symbolic alleles used to represent non-reference confidence information.

### 7.6 Interpretation

The HaplotypeCaller output is an intermediate representation rather than the final genotyped VCF.

GVCF mode preserves reference-confidence information, allowing genotype information to be determined in the subsequent joint-genotyping step.

Since this project involves a single sample, GenotypeGVCFs was used to produce the final genotyped VCF from the generated GVCF.

**Stage 7 status: Completed — Candidate germline variant discovery using GATK HaplotypeCaller.**

---

## Stage 8 — Genotype Assignment Using GATK GenotypeGVCFs

### 8.1 Objective

The objective of this stage was to convert the GVCF generated by HaplotypeCaller into a conventional genotyped VCF.

GenotypeGVCFs uses the reference-confidence information stored in the GVCF to determine genotype calls at variant positions.

This produces a VCF containing the called variants, their genotypes and associated quality annotations.

### 8.2 Input Files

| File | Description |
|---|---|
| `SRR1611184.g.vcf.gz` | GVCF generated by HaplotypeCaller |
| `Homo_sapiens_assembly38.fasta` | GRCh38 reference genome |

### 8.3 Execution

The following command was executed:

```bash
export JAVA_TOOL_OPTIONS="-Xmx6g"

"$GATK" GenotypeGVCFs \
  -R "$REF" \
  -V "$DATA/results/SRR1611184.g.vcf.gz" \
  -O "$DATA/results/SRR1611184.genotyped.vcf.gz"
```

### 8.4 Execution Results

GenotypeGVCFs completed successfully.

| Metric | Result |
|---|---:|
| GVCF records/regions processed | 4,125,508 |
| Execution time | Approximately 1.70 minutes |
| Output file | `SRR1611184.genotyped.vcf.gz` |
| Output size | Approximately 2.9 MB |
| Sample | NA12878 |

The output VCF was compressed and indexed successfully.

File integrity was checked using gzip validation.

### 8.5 Genotyped VCF Inspection

The resulting VCF was inspected using BCFtools.

The sample name was confirmed as NA12878.

The VCF contained genotype information and variant-level annotations, including:

- QUAL: Variant confidence score.
- DP: Read depth.
- AD: Allelic depths.
- GQ: Genotype quality.
- QD: Quality by depth.
- FS: Fisher strand-bias statistic.
- SOR: Symmetric odds ratio.
- MQ: Root mean square mapping quality.
- MQRankSum: Mapping-quality rank-sum statistic.
- ReadPosRankSum: Read-position rank-sum statistic.

The original genotyped VCF contained **56,744 variant records**.

The variant-type distribution was:

| Variant type | Number of records |
|---|---:|
| SNP | 49,256 |
| INDEL | 7,361 |
| SNP,OVERLAP | 71 |
| INDEL,OVERLAP | 35 |
| SNP,INDEL | 21 |
| **Total** | **56,744** |

The `SNP,INDEL` category represents records containing both SNP and indel alternate alleles. The `OVERLAP` categories include complex representations such as spanning-deletion alleles.

### 8.6 Interpretation

The GenotypeGVCFs output represents the genotyped variant callset used for subsequent quality filtering and functional annotation.

The resulting VCF was retained as the original, unfiltered genotyped callset. All subsequent filtering operations were performed on derived files, preserving the original output for comparison and reproducibility.

**Stage 8 status: Completed — Genotype assignment and generation of the genotyped VCF.**

---

## Stage 9 — Variant Quality Filtering Using GATK VariantFiltration

### 9.1 Objective

The objective of this stage was to evaluate the quality of the called variants and identify records that did not satisfy selected quality criteria.

Hard filtering was performed using GATK VariantFiltration.

Separate filtering criteria were applied to SNPs and indels because the quality characteristics and commonly used filtering thresholds differ between these variant classes.

Complex multiallelic records were also evaluated separately to ensure that records omitted by strict SNP and indel extraction were not lost from the final dataset.

### 9.2 Initial VCF Inspection

The genotyped VCF contained 56,744 records.

Before applying filters, the distribution of variant types and available annotations was examined using BCFtools.

The original VCF did not contain assigned record-level filtering labels. Therefore, quality filtering was performed on separate derived VCF files.

The following annotations were examined:

| Annotation | Description |
|---|---|
| QD | Variant confidence normalized by depth |
| FS | Phred-scaled Fisher strand-bias statistic |
| SOR | Symmetric odds ratio for strand bias |
| MQ | Root mean square mapping quality |
| MQRankSum | Difference in mapping quality between reference- and alternate-supporting reads |
| ReadPosRankSum | Difference in read-position distributions between reference- and alternate-supporting reads |

### 9.3 Hard-Filtering Criteria

The following threshold sets were selected as starting points for hard filtering.

#### SNP filtering

| Annotation | Filter condition | Filter label |
|---|---|---|
| QD | QD < 2.0 | LowQD |
| FS | FS > 60.0 | HighFS |
| SOR | SOR > 3.0 | HighSOR |
| MQ | MQ < 40.0 | LowMQ |
| MQRankSum | MQRankSum < -12.5 | LowMQRankSum |
| ReadPosRankSum | ReadPosRankSum < -8.0 | LowReadPosRankSum |

#### Indel filtering

| Annotation | Filter condition | Filter label |
|---|---|---|
| QD | QD < 2.0 | LowQD |
| FS | FS > 200.0 | HighFS |
| SOR | SOR > 10.0 | HighSOR |
| ReadPosRankSum | ReadPosRankSum < -20.0 | LowReadPosRankSum |

The mapping-quality threshold was not applied to indels.

These thresholds were used as an initial hard-filtering strategy and should not be interpreted as universally validated cut-offs for every sequencing dataset.

The InbreedingCoeff annotation was not used because the dataset contained only one sample and the statistic could not be reliably calculated.

### 9.4 SNP Extraction and Filtering

SNP-containing records were extracted from the original genotyped VCF using GATK SelectVariants.

The resulting SNP VCF contained:

**49,327 records**, consisting of:

- 49,256 SNP records.
- 71 SNP,OVERLAP records.

GATK VariantFiltration was then applied using the SNP thresholds described in Section 9.3.

#### SNP filtering results

| Metric | Number |
|---|---:|
| Total SNP records | 49,327 |
| PASS | 43,298 |
| Flagged | 6,029 |
| Percentage PASS | 87.78% |
| Percentage flagged | 12.22% |

The most frequent filter labels were HighSOR and LowMQ.

Missing rank-sum annotations were investigated separately. Records without MQRankSum or ReadPosRankSum were not automatically treated as failures of those respective filters.

The validation checks found no records with missing rank-sum annotations that had been labelled as failures by the corresponding rank-sum filters.

### 9.5 Indel Extraction and Filtering

Indel-containing records were extracted from the original genotyped VCF using GATK SelectVariants.

The extracted VCF contained:

**7,387 records**, consisting of:

- 7,361 INDEL records.
- 26 INDEL,OVERLAP records.

GATK VariantFiltration was applied using the indel thresholds described in Section 9.3.

#### Indel filtering results

| Metric | Number |
|---|---:|
| Total indel records | 7,387 |
| PASS | 6,751 |
| Flagged | 636 |
| Percentage PASS | 91.39% |
| Percentage flagged | 8.61% |

The filtering results showed:

- 635 records labelled LowQD.
- 1 record labelled HighFS.
- No records labelled HighSOR.
- No records labelled LowReadPosRankSum.

Missing ReadPosRankSum annotations were examined separately. A total of 1,132 extracted indel records lacked this annotation, but none were labelled as LowReadPosRankSum because of a missing value.

### 9.6 Handling of Complex and Mixed Variant Records

During variant-type inspection, it was observed that strict SNP and indel extraction did not preserve all records from the original VCF.

Two additional categories were identified:

1. Mixed SNP/INDEL records.
2. INDEL,OVERLAP records containing spanning-deletion alleles.

These records were extracted separately and evaluated to ensure that all original variant records were retained.

#### 9.6.1 Mixed SNP/INDEL Records

A total of 21 records were classified as `SNP,INDEL`.

These records contained multiple alternate alleles, with both SNP and indel representations present at the same variant position.

They were extracted into:

`SRR1611184.mixed_variants.vcf.gz`

Since these records contained both SNP and indel alleles, the SNP filtering criteria were applied provisionally as a screening strategy.

The resulting distribution was:

| Metric | Number |
|---|---:|
| Total mixed records | 21 |
| PASS | 16 |
| HighSOR | 5 |

All five flagged records exceeded the SOR threshold of 3.0.

The five positions were:

- chr1:85072972
- chr3:108383739
- chr4:9383469
- chr5:132395231
- chr7:113082223

None of the five records failed the other available SNP filtering criteria.

All 21 records were retained in the filtered output, with the five records carrying their HighSOR label.

#### 9.6.2 Spanning-Deletion Records

Nine additional INDEL,OVERLAP records were identified as missing from the strict GATK indel extraction.

These records contained `*` as one of their alternate alleles.

In VCF representation, the `*` allele denotes a spanning deletion, indicating that a deletion represented at an earlier position overlaps the current variant position.

These records were extracted separately into:

`SRR1611184.spanning_deletions.vcf.gz`

The indel filtering thresholds were applied provisionally to these records.

All nine records were retained and labelled PASS.

This separate handling ensured that complex spanning-deletion representations were preserved in the comprehensive callset.

### 9.7 Construction of the Comprehensive Filtered VCF

After filtering the four record groups separately, the outputs were combined into a single VCF.

The four input files were:

| Input file | Number of records |
|---|---:|
| `SRR1611184.snps.filtered.vcf.gz` | 49,327 |
| `SRR1611184.indels.filtered.vcf.gz` | 7,387 |
| `SRR1611184.mixed_variants.filtered.vcf.gz` | 21 |
| `SRR1611184.spanning_deletions.filtered.vcf.gz` | 9 |
| **Total** | **56,744** |

The files were combined using BCFtools concat:

```bash
bcftools concat -a -Oz \
  -o "$DATA/results/SRR1611184.combined.unsorted.vcf.gz" \
  "$FILTERED" \
  "$FILTERED_INDELS" \
  "$DATA/results/SRR1611184.mixed_variants.filtered.vcf.gz" \
  "$DATA/results/SRR1611184.spanning_deletions.filtered.vcf.gz"
```

The combined VCF was then sorted by genomic coordinates:

```bash
bcftools sort \
  -Oz \
  -o "$DATA/results/SRR1611184.combined.filtered.vcf.gz" \
  "$DATA/results/SRR1611184.combined.unsorted.vcf.gz"
```

A Tabix index was generated using:

```bash
bcftools index -t \
  "$DATA/results/SRR1611184.combined.filtered.vcf.gz"
```

### 9.8 Final Filtering Results

The comprehensive filtered VCF contained all 56,744 original variant records.

The overall filtering distribution was:

| Metric | Number | Percentage |
|---|---:|---:|
| PASS | 50,074 | 88.25% |
| Flagged | 6,670 | 11.75% |
| **Total** | **56,744** | **100%** |

The records were retained regardless of their FILTER status. A flagged record was not automatically removed from the final VCF.

The final dataset therefore contains both records that passed the selected quality criteria and records that require further evaluation.

### 9.9 Final VCF Validation

The comprehensive filtered VCF was validated using BCFtools.

The following checks were performed:

1. Total record count.
2. FILTER label distribution.
3. Duplicate record detection.
4. Presence of the compressed VCF and its index.

The final record count was:

**56,744 records.**

Duplicate records were checked using chromosome, position, reference allele and alternate allele.

The duplicate check returned:

**0 duplicate records.**

This confirmed that the four extracted record groups were combined without introducing duplicate variant records.

The final output file was:

`SRR1611184.combined.filtered.vcf.gz`

### 9.10 Interpretation and Limitations

The hard-filtering stage identified 6,670 records that failed at least one of the selected quality criteria, while 50,074 records passed.

The SNP dataset had a lower pass percentage than the indel dataset. However, this difference should not be interpreted as evidence that indels were inherently more reliable, since the two variant classes were evaluated using different thresholds.

The mixed and spanning-deletion records required separate handling because their complex representations were not fully captured by strict SNP and indel extraction.

An important limitation is that hard-filter thresholds are heuristic screening criteria. A flagged record is not necessarily a false variant, and a PASS record is not necessarily a true biological variant.

Further evaluation using functional annotation and an appropriate benchmark dataset is required to assess the biological relevance and accuracy of the called variants.

### 9.11 Stage 9 Outputs

| File | Description |
|---|---|
| `SRR1611184.genotyped.vcf.gz` | Original genotyped VCF |
| `SRR1611184.snps.filtered.vcf.gz` | Filtered SNP records |
| `SRR1611184.indels.filtered.vcf.gz` | Filtered indel records |
| `SRR1611184.mixed_variants.filtered.vcf.gz` | Filtered mixed SNP/INDEL records |
| `SRR1611184.spanning_deletions.filtered.vcf.gz` | Filtered spanning-deletion records |
| `SRR1611184.combined.filtered.vcf.gz` | Comprehensive sorted and filtered VCF |
| `SRR1611184.combined.filtered.vcf.gz.tbi` | Tabix index for the comprehensive filtered VCF |

### 9.12 Stage 9 Status

**Variant extraction, hard filtering, handling of complex variant records, construction of the comprehensive filtered VCF, sorting, indexing and validation: Completed.**

The comprehensive filtered VCF contains all 56,744 records from the original genotyped callset, with 50,074 records labelled PASS and 6,670 records carrying one or more filter labels.

The next stage will involve functional annotation of the filtered variant callset using SnpEff.

**Next stage: Stage 10 — Functional Variant Annotation Using SnpEff.**
---

## Stage 10 — Functional Variant Annotation Using SnpEff

### 10.1 Objective

The objective of this stage was to annotate the filtered germline variant callset to predict the potential functional consequences of the identified variants.

Functional annotation provides information about the genomic regions and transcripts affected by variants, including whether a variant is located in an intron, untranslated region, coding sequence or splice region.

SnpEff was used to assign predicted variant consequences and impact categories to the comprehensive filtered VCF generated in Stage 9.

### 10.2 Input Files and Tool

| Parameter | Value |
|---|---|
| Input VCF | `SRR1611184.combined.filtered.vcf.gz` |
| Reference assembly | GRCh38 |
| Annotation tool | SnpEff |
| SnpEff version | 5.3a |
| Selected database | `GRCh38.mane.1.2.ensembl` |

The selected database corresponds to the GRCh38 reference assembly and uses MANE v1.2 transcript information with Ensembl identifiers.

The database was inspected using SnpEff's database validation functionality. The inspection reported:

- 19,252 genes
- 19,316 transcripts
- 19,252 protein-coding genes
- 19,316 protein-coding transcripts

The database passed the reported sequence and transcript consistency checks.

### 10.3 Functional Annotation

SnpEff was executed using the following command:

```bash
set -o pipefail

snpEff -v \
  -stats "$DATA/results/SRR1611184.snpeff_summary.html" \
  GRCh38.mane.1.2.ensembl \
  "$DATA/results/SRR1611184.combined.filtered.vcf.gz" \
  | bgzip -c > "$DATA/results/SRR1611184.annotated.vcf.gz"
```

The `-stats` option generated an HTML summary report containing the annotation statistics.

The annotated VCF was subsequently indexed using:

```bash
bcftools index -t "$DATA/results/SRR1611184.annotated.vcf.gz"
```

The output retained all 56,744 records from the input filtered VCF.

### 10.4 Annotation Impact Distribution

SnpEff assigned predicted impact categories to the variant annotations.

The resulting distribution was:

| Impact category | Annotation entries |
|---|---:|
| MODIFIER | 43,867 |
| LOW | 13,070 |
| MODERATE | 9,638 |
| HIGH | 265 |
| **Total** | **66,840** |

The total number of annotation entries exceeds the number of VCF records because a single variant can affect multiple transcripts or produce multiple consequence annotations.

The MODIFIER category represented the largest proportion of annotations. These commonly include non-coding and other variants without a predicted high-impact protein consequence.

A smaller number of annotations were classified as HIGH impact. These were selected for further exploratory investigation.

Importantly, SnpEff impact categories represent predicted molecular consequences. They do not establish clinical pathogenicity or prove that a variant causes a disease.

### 10.5 Predicted Variant Consequences

The most frequent predicted consequences included:

| Predicted consequence | Annotation entries |
|---|---:|
| intron_variant | 21,047 |
| synonymous_variant | 10,331 |
| missense_variant | 9,157 |
| intergenic_region | 8,018 |
| 3_prime_UTR_variant | 5,807 |
| downstream_gene_variant | 4,890 |
| upstream_gene_variant | 3,142 |
| splice_region_variant & intron_variant | 2,361 |
| 5_prime_UTR_variant | 954 |
| splice_region_variant & synonymous_variant | 223 |
| missense_variant & splice_region_variant | 189 |
| disruptive_inframe_deletion | 124 |
| frameshift_variant | 114 |
| stop_gained | 57 |

These counts represent annotation entries rather than unique variants.

The results indicate that the callset contains a mixture of non-coding, synonymous, missense and predicted protein-altering variants.

### 10.6 High-Impact Consequence Analysis

The HIGH-impact annotation entries were examined separately.

The principal predicted consequences included:

| Consequence | Annotation entries |
|---|---:|
| frameshift_variant | 114 |
| stop_gained | 57 |
| splice_acceptor_variant & intron_variant | 45 |
| splice_donor_variant & intron_variant | 21 |
| stop_lost | 5 |
| Other HIGH-impact combinations | 23 |
| **Total** | **265** |

The presence of frameshift, stop-gained and splice-site annotations indicates potential disruption of protein-coding transcripts.

These annotations were used to prioritise genes and loci for further investigation.

However, a HIGH-impact annotation should be treated as a computational prediction rather than a confirmed damaging or pathogenic variant.

### 10.7 Genes with Multiple HIGH-Impact Annotations

Genes with multiple HIGH-impact annotation entries were examined to identify candidates for exploratory review.

Some of the genes with the highest annotation counts were:

| Gene | HIGH-impact annotation entries |
|---|---:|
| ZNF717 | 8 |
| CELA1 | 4 |
| ZAN | 3 |
| SKA3 | 3 |
| PRPF3 | 3 |
| HRNR | 3 |
| GOLGA6L2 | 3 |
| CRYBG2 | 3 |

The counts represent annotation entries, not necessarily distinct variant positions.

For example, a single multiallelic position may generate more than one annotation entry. Similarly, one genomic variant can affect multiple transcripts.

Three genes — ZNF717, PRPF3 and CELA1 — were selected for additional exploratory investigation based on their HIGH-impact annotations and the availability of read-level evidence for further inspection.

### 10.8 Interpretation and Limitations

The SnpEff analysis provided functional predictions for all 56,744 records in the comprehensive filtered VCF.

The annotation results enabled prioritisation of variants based on their predicted molecular consequences.

However, several limitations must be considered:

1. SnpEff annotations depend on the selected reference assembly and transcript database.
2. A variant may have different predicted consequences across different transcripts.
3. Multiple annotation entries may correspond to the same genomic variant.
4. HIGH-impact annotations do not establish clinical pathogenicity.
5. The analysis was performed on a single sample and was not designed to identify disease-associated variants.
6. No clinical classification was performed using curated pathogenicity databases.

Consequently, the HIGH-impact candidates were treated as exploratory findings requiring additional read-level and biological evaluation.

### 10.9 Stage 10 Outputs

| File | Description |
|---|---|
| `SRR1611184.annotated.vcf.gz` | SnpEff-annotated comprehensive VCF |
| `SRR1611184.annotated.vcf.gz.tbi` | Tabix index for annotated VCF |
| `SRR1611184.snpeff_summary.html` | SnpEff annotation summary |
| `SRR1611184.snpeff_summary.genes.txt` | Gene-level annotation summary |

**Stage 10 status: Completed — Functional annotation of the comprehensive filtered germline variant callset using SnpEff.**

---

## Stage 11 — Exploratory Candidate Variant Investigation

### 11.1 Objective

The objective of this stage was to investigate selected HIGH-impact variant annotations beyond their initial computational predictions.

The analysis focused on three genes:

- ZNF717
- PRPF3
- CELA1

The purpose was to examine genotype information, read depth, allelic support, mapping characteristics and local alignment patterns.

The investigation was exploratory and was not intended to establish clinical pathogenicity.

### 11.2 Approach

Candidate variants were evaluated using a combination of:

- SnpEff consequence annotations.
- VCF genotype and quality fields.
- Allelic depth (AD) and total read depth (DP).
- GATK filtering labels.
- IGV visual inspection.
- BCFtools pileup statistics.
- Pysam-based read-level examination.
- Alignment characteristics, including CIGAR strings, mapping quality and supplementary alignments.

The BAM file used for read-level investigation was the recalibrated alignment file:

`SRR1611184.recal.bam`

The candidate-level investigation was used to assess whether the observed variant calls had supporting sequencing-read evidence and to identify potential alignment-related limitations.

### 11.3 ZNF717

#### 11.3.1 Initial Annotation

ZNF717 contained eight HIGH-impact annotation entries affecting the transcript `ENST00000652011.2`.

The annotations included:

- Stop-lost consequences.
- Stop-gained consequences.
- Frameshift insertions and deletions.

The eight entries were concentrated within a genomic interval on chromosome 3, approximately 1.8 kb in length.

A total of 84 variant records were observed within the investigated interval.

This unusually dense cluster warranted additional examination because repetitive or homologous genomic regions can complicate short-read alignment and variant interpretation.

#### 11.3.2 Read-Level Investigation

One of the investigated stop-gained variants was:

`chr3:75737024 C>A`

The GATK VCF record reported:

| Metric | Result |
|---|---:|
| QUAL | 2008.64 |
| FILTER | PASS |
| Genotype | 0/1 |
| DP | 306 |
| AD | 223, 83 |
| GQ | 99 |

IGV inspection showed alternate-supporting reads on both read orientations.

A BCFtools pileup examination reported:

| Metric | Result |
|---|---:|
| Reference-supporting reads | 191 |
| Alternate-supporting reads | 71 |
| Total depth used for genotype | 262 |
| Alternate forward reads | 35 |
| Alternate reverse reads | 36 |
| Mapping quality | 43 |

The alternate allele was therefore supported by reads from both orientations.

However, additional read-level analysis identified a difference in base quality between reference- and alternate-supporting reads.

Pysam-based examination reported:

| Allele | Mean base quality |
|---|---:|
| Reference C | 35.48 |
| Alternate A | 31.08 |

The alternate-supporting reads had a lower mean base quality than the reference-supporting reads.

The BCFtools pileup also showed a negative base-quality bias statistic, indicating that the quality distributions differed between the two allele groups.

#### 11.3.3 Interpretation

The investigated ZNF717 variant had substantial alternate-read support and support from both read orientations.

However, the lower base quality of alternate-supporting reads and the dense local variant cluster introduce uncertainty.

The evidence supports treating this as a credible candidate call requiring further examination rather than considering it fully validated.

The possibility of local mapping ambiguity or sequence similarity with related genomic regions cannot be excluded.

---

### 11.4 PRPF3

#### 11.4.1 Initial Annotation

PRPF3 contained three HIGH-impact annotation entries across two genomic positions.

The annotations included:

- Two splice-acceptor-related entries at chromosome 1 position 150324880.
- One frameshift and stop-gained entry at chromosome 1 position 150343283.

The first position was multiallelic, explaining why two annotation entries were associated with the same genomic position.

#### 11.4.2 Multiallelic Splice-Related Position

At `chr1:150324880`, the GATK record reported:

| Metric | Result |
|---|---:|
| QUAL | 1986.02 |
| FILTER | PASS |
| Genotype | 1/2 |
| DP | 51 |
| AD | 0, 10, 19 |
| GQ | 99 |

The genotype indicates that both alternate alleles were represented in the diploid genotype.

IGV inspection showed insertion-supporting reads for the two alternate alleles.

Individual read inspection identified the inserted sequences and their associated base qualities.

This provided read-level evidence supporting the presence of both alternate alleles at the multiallelic position.

#### 11.4.3 Candidate 31-bp Insertion

A second HIGH-impact annotation was observed at:

`chr1:150343283`

The reference and alternate alleles represented an insertion of 31 bases.

The GATK record reported:

| Metric | Result |
|---|---:|
| QUAL | 1544.6 |
| FILTER | PASS |
| Genotype | 0/1 |
| DP | 76 |
| AD | 29, 47 |
| GQ | 99 |

The annotated consequence was a frameshift associated with a predicted change in the PRPF3 protein.

#### 11.4.4 Read-Level Investigation

The local alignment pattern was complex.

Some reads represented the candidate insertion through soft-clipped segments and supplementary alignments rather than a conventional insertion operation in the primary alignment CIGAR string.

A targeted sequence search identified 29 unique primary reads containing the exact 31-base inserted sequence in terminal soft-clipped segments.

A further examination of supplementary-alignment tags identified 31 unique primary reads containing the sequence and associated supplementary alignments.

All 31 reads had MAPQ 60.

The supplementary alignment positions varied across a short region near the candidate breakpoint, with 14 reads reporting an alignment start at chromosome 1 position 150343284.

The reference sequence examination showed that the inserted sequence occurred adjacent to the candidate position in the reference region.

These observations are consistent with a candidate tandem-duplication representation.

However, the precise breakpoint representation was not completely reconciled across all reads.

#### 11.4.5 Interpretation

The PRPF3 candidate has substantial supporting read-level evidence.

The presence of the exact inserted sequence in multiple primary reads, together with supplementary alignments near the expected breakpoint, supports the existence of the inserted sequence in the sequencing data.

Nevertheless, the local sequence context and variation in supplementary alignment positions introduce uncertainty in the exact breakpoint representation.

The candidate is therefore best described as a **supported candidate 31-bp tandem duplication requiring further breakpoint and biological validation**.

The SnpEff consequence alone does not establish that the variant is pathogenic.

---

### 11.5 CELA1

#### 11.5.1 Initial Annotation

CELA1 contained four HIGH-impact annotation entries.

Three of these were concentrated within a short region on chromosome 12, while another was located at a more distant position in the gene.

The three clustered records were:

| Position | Reference | Alternate | Predicted consequence |
|---|---|---|---|
| chr12:51346623 | CATAA | C | Frameshift |
| chr12:51346631 | A | AAG | Frameshift |
| chr12:51346632 | C | CG | Frameshift |

The three positions were located within approximately 9 bp of one another.

#### 11.5.2 Genotype and Read Support

The three clustered records had the following GATK metrics:

| Position | FILTER | Genotype | DP | AD | GQ |
|---|---|---|---:|---|---:|
| chr12:51346623 | PASS | 1\|1 | 50 | 2, 48 | 61 |
| chr12:51346631 | PASS | 1\|1 | 52 | 1, 51 | 99 |
| chr12:51346632 | PASS | 1\|1 | 52 | 1, 51 | 99 |

The calls were also present in the original HaplotypeCaller GVCF.

This established that the records were already represented in the original variant-calling output rather than being introduced during subsequent VCF filtering or functional annotation.

#### 11.5.3 Local Alignment Investigation

IGV inspection showed a complex alignment pattern in the region.

Some reads contained multiple insertions, deletions and mismatches in close proximity.

Pysam examination identified several reads with complex CIGAR strings, including patterns containing multiple deletion and insertion operations.

One representative alignment contained:

- A 13-base deletion.
- A 2-base deletion.
- A 1-base insertion.
- A further 2-base deletion.

The same read also contained mismatches relative to the reference sequence.

Although the read had MAPQ 60, its local alignment pattern was complex.

Importantly, these CIGAR events did not directly correspond to the three candidate VCF records.

Consequently, the read could not be used as direct confirmation of the three predicted frameshift variants.

#### 11.5.4 Interpretation

The three CELA1 records were present in the original HaplotypeCaller GVCF and had substantial alternate-allele support in the genotype fields.

However, the local alignment evidence was complicated and did not directly reconcile with the individual VCF representations.

The region therefore requires additional investigation before the three records can be interpreted as independently validated frameshift events.

The candidate calls were retained as exploratory findings, with local alignment complexity documented as an important limitation.

---

### 11.6 Comparative Summary of Candidate Investigation

| Gene | Main observation | Remaining uncertainty |
|---|---|---|
| ZNF717 | Alternate-read support on both orientations | Lower alternate base quality and dense local variant cluster |
| PRPF3 | Multiple reads containing the candidate inserted sequence and supporting supplementary alignments | Exact breakpoint representation and biological interpretation |
| CELA1 | Candidate records present in the original HaplotypeCaller GVCF with substantial alternate-read support | Complex local alignments that do not directly reconcile with individual VCF calls |

The three genes demonstrate why predicted functional consequences should not be interpreted independently of the underlying sequencing evidence.

A variant can receive a HIGH-impact annotation and still require further examination of read quality, local alignment, allele representation and transcript context.

### 11.7 Limitations of Candidate-Level Investigation

The candidate-level investigation was limited to exploratory computational and read-level analyses.

The following limitations apply:

1. The dataset represents a single individual.
2. The analysis was based on whole-exome sequencing, so genomic regions outside the capture targets were not comprehensively evaluated.
3. Short-read alignment can be difficult in repetitive or highly similar genomic regions.
4. Complex insertions and deletions may have different alignment representations across reads.
5. Read-level support does not establish clinical pathogenicity.
6. No orthogonal experimental validation, such as Sanger sequencing, was performed.
7. No clinical classification or disease-association assessment was undertaken.

Therefore, the candidate variants should not be described as confirmed pathogenic variants.

**Stage 11 status: Completed — Exploratory investigation of selected HIGH-impact candidate annotations using VCF metrics, IGV, BCFtools and Pysam.**

---

## Stage 12 — Final Pipeline Validation and Overall Results

### 12.1 Objective

The objective of this stage was to verify the integrity and completeness of the principal outputs generated during the variant-calling workflow.

The final recalibrated BAM, GVCF, genotyped VCF, comprehensive filtered VCF and annotated VCF were inspected.

File presence, readability, indexing and record counts were checked.

### 12.2 BAM Validation

The final recalibrated BAM file was:

`SRR1611184.recal.bam`

Its index was:

`SRR1611184.recal.bam.bai`

The files were confirmed to be present.

The BAM file had a size of approximately 9.8 GB, and its index was approximately 4.0 MB.

SAMtools quickcheck completed without reporting any integrity errors.

This confirmed that the recalibrated BAM passed the structural integrity check performed by SAMtools.

### 12.3 VCF Validation

The following VCF outputs were checked:

| File | Records |
|---|---:|
| `SRR1611184.g.vcf.gz` | 4,125,508 |
| `SRR1611184.genotyped.vcf.gz` | 56,744 |
| `SRR1611184.combined.filtered.vcf.gz` | 56,744 |
| `SRR1611184.annotated.vcf.gz` | 56,744 |

The VCF headers were successfully read using BCFtools.

The compressed VCF files and their Tabix indexes were confirmed to be present.

The matching record counts of the combined filtered and annotated VCFs demonstrate that functional annotation retained all records from the filtered callset.

### 12.4 Final Variant Filtering Summary

The comprehensive filtered VCF contained:

| Metric | Result |
|---|---:|
| Total records | 56,744 |
| PASS records | 50,074 |
| Flagged records | 6,670 |
| PASS percentage | 88.25% |
| Flagged percentage | 11.75% |

Flagged records were retained in the final VCF with their corresponding FILTER labels.

The final callset therefore preserves both records that passed the selected hard-filtering criteria and records requiring additional evaluation.

### 12.5 Overall Pipeline Outputs

The principal outputs generated during the workflow included:

| Stage | Principal output |
|---|---|
| Raw quality assessment | FastQC reports |
| Read preprocessing | Trimmed paired-end FASTQ files |
| Reference preparation | GRCh38 FASTA and index files |
| Read alignment | Coordinate-sorted BAM |
| Duplicate marking | Duplicate-marked BAM and metrics |
| BQSR | Recalibrated BAM and recalibration table |
| Variant discovery | HaplotypeCaller GVCF |
| Genotyping | Genotyped VCF |
| Variant filtering | Comprehensive filtered VCF |
| Functional annotation | SnpEff-annotated VCF |
| Candidate investigation | Read-level candidate analyses |

### 12.6 Final Validation Status

The final validation checks established that:

- The recalibrated BAM passed the SAMtools integrity check.
- The principal VCF files were readable.
- The final filtered and annotated VCFs each contained 56,744 records.
- The annotated VCF retained the records from the comprehensive filtered callset.
- The corresponding VCF indexes were present.

**Stage 12 status: Completed — Final output integrity and record-count validation.**

---

## Overall Conclusion

This project implemented a germline whole-exome sequencing variant-calling workflow using the NA12878 dataset, accession SRR1611184.

The workflow began with raw sequencing quality assessment and proceeded through read preprocessing, GRCh38 reference preparation, read alignment, duplicate marking, base quality score recalibration, variant discovery, genotype assignment, hard filtering and functional annotation.

The initial sequencing dataset contained 63,635,601 paired-end read pairs. Following quality-based preprocessing using fastp, 60,390,667 read pairs were retained, corresponding to approximately 94.90% of the original reads.

The retained reads were aligned against the Broad Institute GRCh38 reference genome using BWA-MEM. The primary mapping rate was 99.88%, and 98.76% of reads were classified as properly paired.

Picard MarkDuplicates identified a duplication estimate of approximately 19.48%. Duplicate records were marked rather than physically removed.

Base Quality Score Recalibration was performed using GATK with dbSNP and Mills known-sites resources. The recalibrated BAM was subsequently used for variant discovery with GATK HaplotypeCaller.

GenotypeGVCFs generated a genotyped VCF containing 56,744 variant records.

Hard filtering was performed separately for SNPs, indels and complex variant representations. The resulting comprehensive filtered callset retained all 56,744 records, of which 50,074 passed the selected filtering criteria and 6,670 were flagged.

SnpEff functional annotation assigned predicted consequences to the filtered callset. The analysis identified 265 HIGH-impact annotation entries, which were used to prioritise selected genes for exploratory investigation.

The candidate-level investigation of ZNF717, PRPF3 and CELA1 demonstrated the importance of examining read-level evidence alongside computational consequence predictions. The investigated candidates showed varying degrees of supporting evidence and alignment-related uncertainty.

Overall, the project demonstrates an end-to-end computational workflow for germline WES variant discovery, quality assessment, filtering and functional annotation.

## Limitations and Future Work

Several limitations should be considered when interpreting the results:

1. **Single-sample analysis:** The workflow was performed on one individual and does not provide population-level evidence or comparative genotype analysis.

2. **Whole-exome coverage:** The analysis was restricted to the capture regions and does not provide comprehensive coverage of non-targeted genomic regions.

3. **Hard-filtering strategy:** The filtering thresholds were heuristic starting points and were not calibrated against a benchmark truth set.

4. **Alignment ambiguity:** Repetitive and complex genomic regions may produce uncertain short-read alignments and variant representations.

5. **Functional annotation:** SnpEff predictions describe potential molecular consequences and do not establish clinical pathogenicity.

6. **Lack of orthogonal validation:** Candidate variants were not confirmed using an independent experimental method.

Potential future extensions include:

- Benchmarking the callset against the Genome in a Bottle (GIAB) NA12878/HG001 truth set [19].
- Evaluating duplicate-adjusted coverage across the exome targets.
- Normalising and left-aligning complex variant representations before downstream comparison.
- Investigating candidate variants using additional transcript and population-frequency resources.
- Performing orthogonal validation of selected candidate variants.
- Extending the workflow to additional samples to enable comparative or population-level analyses.

The final outputs provide a reproducible starting point for further germline variant analysis, while the documented limitations distinguish computational predictions from experimentally established biological findings.

**Overall project status: Completed — Germline WES variant-calling, quality filtering, functional annotation and exploratory candidate investigation.**


## References

1. Andrews, S. (2010). *FastQC: A Quality Control Tool for High Throughput Sequence Data*. Babraham Bioinformatics. https://www.bioinformatics.babraham.ac.uk/projects/fastqc/

2. Chen, S., Zhou, Y., Chen, Y., & Gu, J. (2018). fastp: An ultra-fast all-in-one FASTQ preprocessor. *Bioinformatics, 34*(17), i884–i890. https://doi.org/10.1093/bioinformatics/bty560

3. Li, H., & Durbin, R. (2009). Fast and accurate short read alignment with Burrows–Wheeler transform. *Bioinformatics, 25*(14), 1754–1760. https://doi.org/10.1093/bioinformatics/btp324

4. Li, H., Handsaker, B., Wysoker, A., et al. (2009). The Sequence Alignment/Map format and SAMtools. *Bioinformatics, 25*(16), 2078–2079. https://doi.org/10.1093/bioinformatics/btp352

5. Danecek, P., Bonfield, J. K., Liddle, J., et al. (2021). Twelve years of SAMtools and BCFtools. *GigaScience, 10*(2), giab008. https://doi.org/10.1093/gigascience/giab008

6. Pedersen, B. S., & Quinlan, A. R. (2018). Mosdepth: Quick coverage calculation for genomes and exomes. *Bioinformatics, 34*(5), 867–868. https://doi.org/10.1093/bioinformatics/btx699

7. Broad Institute. (n.d.). *Picard Toolkit*. https://broadinstitute.github.io/picard/

8. McKenna, A., Hanna, M., Banks, E., et al. (2010). The Genome Analysis Toolkit: A MapReduce framework for analyzing next-generation DNA sequencing data. *Genome Research, 20*(9), 1297–1303. https://doi.org/10.1101/gr.107524.110

9. DePristo, M. A., Banks, E., Poplin, R., et al. (2011). A framework for variation discovery and genotyping using next-generation DNA sequencing data. *Nature Genetics, 43*, 491–498. https://doi.org/10.1038/ng.806

10. Van der Auwera, G. A., Carneiro, M. O., Hartl, C., et al. (2013). From FastQ data to high-confidence variant calls: The Genome Analysis Toolkit Best Practices pipeline. *Current Protocols in Bioinformatics, 43*, 11.10.1–11.10.33. https://doi.org/10.1002/0471250953.bi1110s43

11. Cingolani, P., Platts, A., Wang, L. L., et al. (2012). A program for annotating and predicting the effects of single nucleotide polymorphisms, SnpEff. *Fly, 6*(2), 80–92. https://doi.org/10.4161/fly.19695

12. Sherry, S. T., Ward, M. H., Kholodov, M., et al. (2001). dbSNP: The NCBI database of genetic variation. *Nucleic Acids Research, 29*(1), 308–311. https://doi.org/10.1093/nar/29.1.308

13. Mills, R. E., Luttig, C. T., Larkins, C. E., et al. (2006). An initial map of insertion and deletion (INDEL) variation in the human genome. *Genome Research, 16*(9), 1182–1190. https://doi.org/10.1101/gr.4565806

14. Li, H. (2013). Aligning sequence reads, clone sequences and assembly contigs with BWA-MEM. *arXiv*. https://arxiv.org/abs/1303.3997

15. Broad Institute. (n.d.). *Human reference genome GRCh38: Homo_sapiens_assembly38.fasta*. https://storage.googleapis.com/gcp-public-data--broad-references/hg38/v0/Homo_sapiens_assembly38.fasta

16. National Center for Biotechnology Information. (n.d.). *Sequence Read Archive: SRR1611184*. https://www.ncbi.nlm.nih.gov/sra/SRR1611184

17. Morales, J., Pujar, S., Loveland, J. E., et al. (2022). A joint NCBI and EMBL-EBI transcript set for clinical genomics and research. *Nature, 604*, 310–315. https://doi.org/10.1038/s41586-022-04558-8

18. Ensembl. (n.d.). *MANE: Matched Annotation from NCBI and EMBL-EBI*. https://www.ensembl.org/info/genome/genebuild/mane.html

19. National Institute of Standards and Technology (NIST). Genome in a Bottle: NA12878/HG001 benchmark variant calls and high-confidence regions. https://www.nist.gov/programs-projects/genome-bottle

20. Cabanski, C. R., et al. (2014). cDNA Hybrid Capture Improves Transcriptome Analysis on Low-Input and Archived Samples. Journal of Molecular Diagnostics, 16(4), 440–451. https://doi.org/10.1016/j.jmoldx.2014.03.004
