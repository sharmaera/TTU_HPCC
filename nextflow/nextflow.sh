#!/bin/bash
#SBATCH -J nextflow
#SBATCH -N 1
#SBATCH --ntasks-per-node=20
#SBATCH -o %x.%j.out
#SBATCH -e %x.%j.err
#SBATCH -p nocona
#SBATCH --export=ALL
#SBATCH --mail-user=ersharma@ttu.edu


/home/ersharma/nextflow run nextflow.nf --base_dir "$PWD"
