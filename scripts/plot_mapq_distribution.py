import argparse
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt


PROJECT = Path(__file__).resolve().parents[1]
DEFAULT_OUTPUT = (
    PROJECT / "reports" / "figures" / "SRR1611184_mapq_distribution.png"
)


def main():
    parser = argparse.ArgumentParser(
        description="Plot the MAPQ distribution of aligned reads."
    )

    parser.add_argument(
        "input_csv",
        type=Path,
        help="Path to the MAPQ distribution CSV file."
    )

    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_OUTPUT,
        help="Output figure path."
    )

    args = parser.parse_args()

    if not args.input_csv.is_file():
        raise FileNotFoundError(
            f"MAPQ input CSV not found: {args.input_csv}"
        )

    df = pd.read_csv(
        args.input_csv,
        header=None,
        names=["MAPQ", "Read_Count"]
    )

    if df.empty:
        raise ValueError("The MAPQ CSV file is empty.")

    df["MAPQ"] = pd.to_numeric(df["MAPQ"], errors="raise")
    df["Read_Count"] = pd.to_numeric(
        df["Read_Count"], errors="raise"
    )

    if (df["Read_Count"] < 0).any():
        raise ValueError("Read counts cannot be negative.")

    args.output.parent.mkdir(parents=True, exist_ok=True)

    plt.figure(figsize=(12, 6))
    plt.bar(df["MAPQ"], df["Read_Count"], width=0.85)
    plt.yscale("log")
    plt.xlabel("Mapping Quality (MAPQ)")
    plt.ylabel("Number of Reads (log scale)")
    plt.title("Mapping Quality Distribution - SRR1611184")
    plt.xticks(range(0, 61, 5))
    plt.grid(axis="y", alpha=0.3)
    plt.tight_layout()

    plt.savefig(args.output, dpi=300)
    plt.close()

    print(f"Saved: {args.output}")


if __name__ == "__main__":
    main()
