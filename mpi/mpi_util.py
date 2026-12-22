"""mpi_util.py - helper functions for running a Python script in parallel with MPI (mpi4py).
    from mpi_util import (get_mpi_info, setup_rank_logging, run_on_rank0,
                          distribute_tasks, run_tasks, gather_results, atomic_write)
"""
import os
import time
import random
import logging
from mpi4py import MPI


def get_mpi_info():
    """Return (comm, rank, size) for this process."""

    # Default communicator that contains all the processes
    comm = MPI.COMM_WORLD
    #process's unique ID, total number of processes in comm 
    return comm, comm.Get_rank(), comm.Get_size()


def setup_rank_logging(log_dir="logs", level=logging.INFO):
    """Give every rank its own log file: logs/rank000.log, logs/rank001.log, ..."""

    # Get this process's rank and the total process count
    comm, rank, size = get_mpi_info()
    # Create the log directory
    os.makedirs(log_dir, exist_ok=True)
    # One file per rank, with the rank zero-padded to 3 digits
    logging.basicConfig(
        filename=os.path.join(log_dir, f"rank{rank:03d}.log"),
        level=level,
        # {rank} and {size} once, right now, and logging fills in the
        # %(...)s fields (time, level, message) for each record
        format=f"%(asctime)s [rank {rank}/{size}] %(levelname)s %(message)s",
        force=True,
    )


def run_on_rank0(func, *args, **kwargs):
    """Run func on rank 0 only, make every rank wait, and return func's result to all ranks.
    """
    comm, rank, size = get_mpi_info()
    result, error = None, None
    if rank == 0:
        try:
            result = func(*args, **kwargs)
        except Exception as e:
            logging.exception(f"{func.__name__} failed on rank 0")
            error = repr(e)
    result, error = comm.bcast((result, error), root=0) # all ranks wait for rank 0
    if error:
        raise RuntimeError(f"{func.__name__} failed on rank 0: {error}")
    return result


def distribute_tasks(tasks, shuffle=True, seed=42):
    """Send rank 0's task list to every rank and return this rank's share.
    """
    comm, rank, size = get_mpi_info()
    # Only rank 0 prepares the list. 
    if rank == 0:
        tasks = list(tasks)
        if shuffle:
            # A private Random with a fixed seed gives the same order on every
            # run and doesn't touch the global random state
            random.Random(seed).shuffle(tasks)

        logging.info(f"{len(tasks)} tasks across {size} ranks")

    tasks = comm.bcast(tasks if rank == 0 else None, root=0)

    #start at this rank's index and take every size-th
    return tasks[rank::size]


def run_tasks(func, my_tasks, output_of=None):
    """Run func(task) for each task in my_tasks.
    Returns a list of (task, status, value) with status "done", "skipped" or "failed".
    """
    results = []
    for task in my_tasks:
        out = output_of(task) if output_of else None
        if out and os.path.exists(out) and os.path.getsize(out) > 0:
            logging.info(f"skipped (already done): {task}")
            results.append((task, "skipped", None)) #skip already done files
            continue
        t0 = time.time()
        try:
            value = func(task) # actual work
            logging.info(f"done: {task} ({time.time() - t0:.1f}s)")
            results.append((task, "done", value))
        except Exception as e:
            logging.exception(f"failed: {task}")
            results.append((task, f"failed: {e}", None))
    return results


def gather_results(my_results):
    """Collect every rank's results on rank 0.
    """
    comm, rank, size = get_mpi_info()
    # Collective call: every rank sends its results list to rank 0.
    parts = comm.gather(my_results, root=0)
    # Only rank 0 has the data, so the other ranks stop here
    if rank != 0:
        return None
    # Count each kind of outcome
    combined = [r for part in parts for r in part]
    n_done = sum(1 for _, s, _ in combined if s == "done")
    n_skip = sum(1 for _, s, _ in combined if s == "skipped")
    failed = [t for t, s, _ in combined if s.startswith("failed")]
    # Write a one-line summary to rank 0's log
    logging.info(f"{len(combined)} tasks: {n_done} done, {n_skip} skipped, {len(failed)} failed")

    for t in failed:
        logging.error(f"FAILED: {t}")
    return combined  # the full report, on rank 0 only


def atomic_write(path, text):
    """Write text to path so the file is either complete or absent, never half-written."""
    # Write everything to the temporary file first
    tmp = f"{path}.tmp{os.getpid()}"
    with open(tmp, "w") as f:
        f.write(text)
   # replace with original file
    os.replace(tmp, path)
