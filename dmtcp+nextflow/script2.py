from Bio import SeqIO
import glob
import os
import logging
import subprocess

def calculate_gc_content(fasta_file):
    """
    Calculate the overall GC content of all sequences
    in the FASTA file.
    """
    total_gc = 0
    total_bases = 0

    for record in SeqIO.parse(fasta_file, "fasta"):
        sequence = str(record.seq).upper()

        total_gc += sequence.count("G") + sequence.count("C")
        total_bases += (
            sequence.count("A")
            + sequence.count("T")
            + sequence.count("G")
            + sequence.count("C")
        )

    if total_bases == 0:
        return 0

    gc_content = (total_gc / total_bases) * 100

    return gc_content

def main():

    fasta_files = glob.glob("*.fasta")

    output_file = "script2.txt"

    with open(output_file, "w") as outfile:

        for fasta_file in fasta_files:

            gc_content = calculate_gc_content(fasta_file)

            outfile.write("================================\n")
            outfile.write(f"File: {os.path.basename(fasta_file)}\n")
            outfile.write("================================\n")
            outfile.write(f"GC Content: {gc_content:.2f}%\n")

            outfile.write("\n")

    print(f"Analysis completed. Results saved to {output_file}")

if __name__ == "__main__":
    main()





