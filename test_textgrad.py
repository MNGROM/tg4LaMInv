"""
A/B Test: Original LaM4Inv vs TextGrad-enhanced LaM4Inv.
Runs the same benchmarks with USE_TEXTGRAD=False first, then True, and compares.
"""
import sys
import time

TEST_BENCHMARKS = [1]
TIME_LIMIT = 600  # seconds per benchmark

from Config import config


def run_benchmarks(label, use_textgrad):
    """Run a set of benchmarks and return results."""
    config.USE_TEXTGRAD = use_textgrad
    config.Limited_time = TIME_LIMIT
    config.resultpath = "test"

    # Re-import main to pick up any config changes
    from main import main

    benchmarks_c = r"Benchmarks/Linear/c/"
    benchmarks_g = r"Benchmarks/Linear/c_graph/"
    benchmarks_s = r"Benchmarks/Linear/c_smt2/"

    results = []
    print(f"\n{'='*60}")
    print(f"  {label}")
    print(f"  USE_TEXTGRAD = {use_textgrad}")
    print(f"{'='*60}")

    for i in TEST_BENCHMARKS:
        path_c = benchmarks_c + f"{i}.c"
        path_g = benchmarks_g + f"{i}.c.json"
        path_s = benchmarks_s + f"{i}.c.smt"

        print(f"\n--- Benchmark {i}.c ---")
        try:
            t, answer, gpt_answers, iterations = main(path_c, path_g, path_s, i)
            if answer is not None:
                print(f"  => SOLVED | time={t:.1f}s | proposals={iterations}")
            else:
                print(f"  => FAILED (timeout or exhausted)")
            results.append({
                "id": i,
                "solved": answer is not None,
                "time": t,
                "answer": answer,
                "proposals": iterations,
            })
        except Exception as e:
            print(f"  => ERROR: {e}")
            results.append({"id": i, "solved": False, "time": None, "answer": None, "proposals": None})

    return results


if __name__ == "__main__":
    print("=" * 60)
    print("  A/B TEST: Original vs TextGrad")
    print(f"  Benchmarks: {TEST_BENCHMARKS}")
    print(f"  Time limit: {TIME_LIMIT}s each")
    print("=" * 60)

    # ── Round 1: Original (no TextGrad) ──
    results_orig = run_benchmarks("Round 1: ORIGINAL (fixed prompts)", use_textgrad=False)

    # ── Round 2: TextGrad ──
    results_tg = run_benchmarks("Round 2: TEXTGRAD", use_textgrad=True)

    # ── Comparison ──
    print(f"\n{'='*60}")
    print("  COMPARISON")
    print(f"{'='*60}")
    print(f"{'ID':<6} {'Original':<22} {'TextGrad':<22} {'Delta':<10}")
    print(f"{'':<6} {'time/proposals/solved':<22} {'time/proposals/solved':<22}")
    print("-" * 60)

    for r_orig, r_tg in zip(results_orig, results_tg):
        i = r_orig["id"]

        o_time = f"{r_orig['time']:.1f}s" if r_orig["time"] else "N/A"
        o_prop = r_orig["proposals"] if r_orig["proposals"] else "-"
        o_solved = "WIN" if r_orig["solved"] else "FAIL"

        t_time = f"{r_tg['time']:.1f}s" if r_tg["time"] else "N/A"
        t_prop = r_tg["proposals"] if r_tg["proposals"] else "-"
        t_solved = "WIN" if r_tg["solved"] else "FAIL"

        # Delta
        delta = ""
        if r_orig["solved"] and not r_tg["solved"]:
            delta = "REGRESS"
        elif not r_orig["solved"] and r_tg["solved"]:
            delta = "IMPROVE"
        elif r_orig["solved"] and r_tg["solved"]:
            if r_orig["proposals"] and r_tg["proposals"]:
                d = r_tg["proposals"] - r_orig["proposals"]
                delta = f"props {d:+d}"
            else:
                delta = "both ok"

        print(f"{i:<6} {o_time}/{o_prop}/{o_solved:<4}     {t_time}/{t_prop}/{t_solved:<4}     {delta}")

    # Summary stats
    orig_solved = sum(1 for r in results_orig if r["solved"])
    tg_solved = sum(1 for r in results_tg if r["solved"])
    print(f"\nSummary: Original solved {orig_solved}/{len(TEST_BENCHMARKS)}, TextGrad solved {tg_solved}/{len(TEST_BENCHMARKS)}")
