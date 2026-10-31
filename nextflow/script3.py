from Bio import SeqIO
import glob
import os
import logging
import subprocess


def count_sequences(fasta_file):
    """
    Count the number of sequences in the FASTA file.
    """
    count = 0

    for record in SeqIO.parse(fasta_file, "fasta"):
        count += 1

    return count


def main():

    fasta_files = glob.glob("*.fasta")

    output_file = "script3.txt"

    with open(output_file, "w") as outfile:

        for fasta_file in fasta_files:


            number_of_sequences = count_sequences(fasta_file)


            outfile.write("================================\n")
            outfile.write(f"File: {os.path.basename(fasta_file)}\n")
            outfile.write("================================\n")
            outfile.write(
                f"Number of Sequences: {number_of_sequences}\n"
            )
            outfile.write("\n")

    print(f"Analysis completed. Results saved to {output_file}")

if __name__ == "__main__":
    main()





