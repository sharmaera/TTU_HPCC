from Bio import SeqIO
import glob
import os
import logging
import subprocess

def count_nucleotides(fasta_file):
    """
    Count the total number of A, T, G, and C nucleotides
    in all sequences in a FASTA file.
    """

    counts = {
	"A": 0,
        "T": 0,
        "G": 0,
        "C": 0,
    }

    for record in SeqIO.parse(fasta_file, "fasta"):

        sequence = str(record.seq).upper()

        counts["A"] += sequence.count("A")
        counts["T"] += sequence.count("T")
        counts["G"] += sequence.count("G")
        counts["C"] += sequence.count("C")

    return counts

def main():

    fasta_files = glob.glob("*.fasta")

    output_file = "script1.txt"

    with open(output_file, "w") as outfile:

        for fasta_file in fasta_files:

            nucleotide_counts = count_nucleotides(fasta_file)

            outfile.write("================================\n")
            outfile.write(f"File: {os.path.basename(fasta_file)}\n")
            outfile.write("================================\n")
            outfile.write(f"A: {nucleotide_counts['A']}\n")
            outfile.write(f"T: {nucleotide_counts['T']}\n")
            outfile.write(f"G: {nucleotide_counts['G']}\n")
            outfile.write(f"C: {nucleotide_counts['C']}\n")
            outfile.write("\n")

    print(f"Analysis completed. Results saved to {output_file}")

if __name__ == "__main__":
    main()

