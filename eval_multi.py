"""
Multi-run evaluation: Original vs TextGrad LaM4Inv.
Runs both versions N times on each benchmark for statistical comparison.
"""
import os
import sys
import time

N_RUNS = 3          # runs per benchmark per mode
TIME_LIMIT = 600    # seconds per run
BENCHMARKS = [1, 2, 3]

PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
BENCHMARKS_C = os.path.join(PROJECT_DIR, "Benchmarks", "Linear", "c")
BENCHMARKS_G = os.path.join(PROJECT_DIR, "Benchmarks", "Linear", "c_graph")
BENCHMARKS_S = os.path.join(PROJECT_DIR, "Benchmarks", "Linear", "c_smt2")
RESULT_DIR = os.path.join(PROJECT_DIR, "Result", "eval_multi")


def reset_state():
    """Reset module-level state between runs."""
    from GPT_chat import GPT
    GPT._tg_optimizers.clear()
    GPT._tg_refine_count.clear()


def run_one(mode_label, use_textgrad, benchmark_id, run_idx):
    """Run a single benchmark once. Returns {solved, time, proposals, error}."""
    from Config import config
    from GPT_chat import GPT
    from main import main

    cwd = os.getcwd()

    config.USE_TEXTGRAD = use_textgrad
    config.Limited_time = TIME_LIMIT
    config.resultpath = "eval_multi"

    reset_state()

    path_c = os.path.join(BENCHMARKS_C, f"{benchmark_id}.c")
    path_g = os.path.join(BENCHMARKS_G, f"{benchmark_id}.c.json")
    path_s = os.path.join(BENCHMARKS_S, f"{benchmark_id}.c.smt")
    file_tag = f"{benchmark_id}_{mode_label}_r{run_idx}"

    print(f"  [{mode_label}] #{run_idx} benchmark {benchmark_id} ... ", end="", flush=True)

    try:
        t, answer, gpt_answers, proposals = main(path_c, path_g, path_s, file_tag)
        os.chdir(cwd)  # main() may have chdir'd into Result/
        solved = answer is not None
        if solved:
            print(f"SOLVED ({t:.1f}s, {proposals} proposals)")
        else:
            print("FAILED (timeout or exhausted)")
        return {"solved": solved, "time": t, "proposals": proposals, "error": None}
    except Exception as e:
        os.chdir(cwd)
        print(f"ERROR: {e}")
        return {"solved": False, "time": None, "proposals": None, "error": str(e)}


def run_all():
    all_results = {"orig": {}, "tg": {}}

    total_runs = len(BENCHMARKS) * N_RUNS * 2
    print("=" * 70)
    print(f"  MULTI-RUN EVALUATION")
    print(f"  Benchmarks: {BENCHMARKS}")
    print(f"  Runs per benchmark per mode: {N_RUNS}")
    print(f"  Time limit per run: {TIME_LIMIT}s")
    print(f"  Total max runtime: ~{total_runs * TIME_LIMIT // 60} min")
    print("=" * 70)

    os.makedirs(RESULT_DIR, exist_ok=True)

    for bid in BENCHMARKS:
        all_results["orig"][bid] = []
        all_results["tg"][bid] = []

        for run_idx in range(1, N_RUNS + 1):
            print(f"\n--- Benchmark {bid}, Run {run_idx}/{N_RUNS} ---")

            r_orig = run_one("ORIG", False, bid, run_idx)
            all_results["orig"][bid].append(r_orig)

            r_tg = run_one("TG", True, bid, run_idx)
            all_results["tg"][bid].append(r_tg)

    # ── Summary ──
    print("\n" + "=" * 70)
    print("  SUMMARY")
    print("=" * 70)
    print(f"{'ID':<6} {'Mode':<10} {'Solved':<10} {'Avg Time':<12} {'Avg Props':<12} {'Details'}")
    print("-" * 70)

    for bid in BENCHMARKS:
        for mode_label, mode_key in [("Original", "orig"), ("TextGrad", "tg")]:
            runs = all_results[mode_key][bid]
            solved_count = sum(1 for r in runs if r["solved"])
            times = [r["time"] for r in runs if r.get("time") is not None]
            props = [r["proposals"] for r in runs if r.get("proposals") is not None]
            errors = [r.get("error") for r in runs if r.get("error")]

            avg_time = f"{sum(times)/len(times):.1f}s" if times else "N/A"
            avg_props = f"{sum(props)/len(props):.1f}" if props else "N/A"
            detail = f"{solved_count}/{N_RUNS}"
            if errors:
                detail += f" ({len(errors)} err)"

            print(f"{bid:<6} {mode_label:<10} {detail:<10} {avg_time:<12} {avg_props:<12}")

    # ── Aggregate ──
    print("-" * 70)
    for mode_label, mode_key in [("Original", "orig"), ("TextGrad", "tg")]:
        all_runs = []
        for bid in BENCHMARKS:
            all_runs.extend(all_results[mode_key][bid])
        solved = sum(1 for r in all_runs if r["solved"])
        total = len(all_runs)
        times = [r["time"] for r in all_runs if r.get("time") is not None]
        avg_time = f"{sum(times)/len(times):.1f}s" if times else "N/A"
        print(f"{'':<6} {mode_label:<10} {solved}/{total}     {avg_time:<12}")

    return all_results


if __name__ == "__main__":
    run_all()
