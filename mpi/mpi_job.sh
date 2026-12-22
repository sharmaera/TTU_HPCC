#!/bin/bash

#SBATCH -J mpi_job
#SBATCH -N 1
#SBATCH --ntasks=4
#SBATCH -o %x.%j.out
#SBATCH -e %x.%j.err
#SBATCH -p nocona

source home/ersharma/anaconda3/bin/activate

# One thread per MPI rank
export OMP_NUM_THREADS=1
export OPENBLAS_NUM_THREADS=1
export MKL_NUM_THREADS=1

echo "Nodes: $SLURM_JOB_NODELIST"
echo "MPI ranks: $SLURM_NTASKS"
echo "mpiexec: $(which mpiexec)"

mpiexec -n $SLURM_NTASKS python testing_mpi.py



