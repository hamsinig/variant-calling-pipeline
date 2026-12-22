import zipfile
from pathlib import Path

import matplotlib.pyplot as plt
from PIL import Image


# Resolve project directories relative to this script
PROJECT = Path(__file__).resolve().parents[1]

RAW_DIR = PROJECT / "results" / "qc" / "raw"
TRIMMED_DIR = PROJECT / "results" / "qc" / "trimmed"
OUTPUT_DIR = PROJECT / "reports" / "figures"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# FastQC graph filenames
METRICS = {
    "Per-base sequence quality": "per_base_quality.png",
    "Per-sequence quality scores": "per_sequence_quality.png",
    "Per-base sequence content": "per_base_sequence_content.png",
    "Per-sequence GC content": "per_sequence_gc_content.png",
    "Per-base N content": "per_base_n_content.png",
    "Sequence length distribution": "sequence_length_distribution.png",
    "Sequence duplication levels": "duplication_levels.png",
    "Adapter content": "adapter_content.png",
}


def extract_graph(zip_path, graph_name):
    """Extract and return one FastQC graph as an RGB image."""

    with zipfile.ZipFile(zip_path, "r") as archive:
        matching_files = [
            name
            for name in archive.namelist()
            if name.endswith(f"/Images/{graph_name}")
        ]

        if not matching_files:
            raise FileNotFoundError(
                f"{graph_name} not found inside {zip_path}"
            )

        with archive.open(matching_files[0]) as file:
            return Image.open(file).convert("RGB")


def main():
    # Validate all expected input files before processing
    input_files = []

    for mate in (1, 2):
        input_files.extend([
            RAW_DIR / f"SRR1611184_{mate}_fastqc.zip",
            TRIMMED_DIR / f"SRR1611184_{mate}.trimmed_fastqc.zip",
        ])

    missing_files = [path for path in input_files if not path.is_file()]

    if missing_files:
        raise FileNotFoundError(
            "The following FastQC input files are missing:\n"
            + "\n".join(str(path) for path in missing_files)
        )

    # Generate one comparison figure per read pair
    for mate in (1, 2):
        raw_zip = RAW_DIR / f"SRR1611184_{mate}_fastqc.zip"
        trimmed_zip = (
            TRIMMED_DIR / f"SRR1611184_{mate}.trimmed_fastqc.zip"
        )

        fig, axes = plt.subplots(
            nrows=len(METRICS),
            ncols=2,
            figsize=(16, 36),
        )

        fig.suptitle(
            f"FastQC Comparison: Raw vs Trimmed R{mate}",
            fontsize=20,
            fontweight="bold",
            y=0.995,
        )

        for row, (metric, filename) in enumerate(METRICS.items()):
            raw_image = extract_graph(raw_zip, filename)
            trimmed_image = extract_graph(trimmed_zip, filename)

            axes[row, 0].imshow(raw_image)
            axes[row, 0].set_title(f"Raw R{mate}", fontsize=12)
            axes[row, 0].axis("off")

            axes[row, 1].imshow(trimmed_image)
            axes[row, 1].set_title(f"Trimmed R{mate}", fontsize=12)
            axes[row, 1].axis("off")

            axes[row, 0].text(
                -0.05,
                0.5,
                metric,
                transform=axes[row, 0].transAxes,
                rotation=90,
                va="center",
                ha="right",
                fontsize=10,
            )

        plt.tight_layout(rect=[0.04, 0, 1, 0.985])

        output_file = OUTPUT_DIR / f"fastqc_comparison_R{mate}.png"
        fig.savefig(output_file, dpi=200, bbox_inches="tight")
        plt.close(fig)

        print(f"Saved: {output_file}")

    print("FastQC comparison figures generated successfully!")


if __name__ == "__main__":
    main()
