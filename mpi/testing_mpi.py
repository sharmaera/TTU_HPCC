#!/usr/bin/env python3
"""Count nucleotides in every FASTA file in the current folder, in parallel with MPI."""
import os
import glob
from collections import Counter

from mpi_util import (get_mpi_info, setup_rank_logging, run_on_rank0,
                      distribute_tasks, run_tasks, gather_results, atomic_write)

OUT_DIR = "results"


def output_path(fasta_file):
    name = os.path.basename(fasta_file)
    return os.path.join(OUT_DIR, f"{name}.counts.txt")


def prepare():
    """Serial setup: make the output folder and list the input files."""
    os.makedirs(OUT_DIR, exist_ok=True)
    return sorted(glob.glob("*.fasta"))


def count_nucleotides(fasta_file):
    """One task: count A, C, G, T in one FASTA file and write a one-line result."""
    counts = Counter()
    with open(fasta_file) as f:
        for line in f:
            if not line.startswith(">"):
                counts.update(line.strip().upper())
    total = sum(counts.values())
    gc = 100 * (counts["G"] + counts["C"]) / total if total else 0.0
    line = (f"{os.path.basename(fasta_file)}\t{total}\t"
            + "\t".join(str(counts[b]) for b in "ACGT") + f"\t{gc:.2f}\n")
    atomic_write(output_path(fasta_file), line)
    return total


def main():
    comm, rank, size = get_mpi_info()
    setup_rank_logging()

    fasta_files = run_on_rank0(prepare)
    my_files = distribute_tasks(fasta_files)
    my_results = run_tasks(count_nucleotides, my_files, output_of=output_path)
    all_results = gather_results(my_results)

    if rank == 0:
        with open("fasta_analysis.txt", "w") as out:
            out.write("file\tlength\tA\tC\tG\tT\tGC%\n")
            for fasta_file in fasta_files:
                p = output_path(fasta_file)
                if os.path.exists(p):
                    with open(p) as f:
                        out.write(f.read())
        print(f"Finished {len(all_results)} tasks on {size} ranks; see fasta_analysis.txt")


if __name__ == "__main__":
    main()
