import argparse
import csv
from pathlib import Path

from controller import generate_channels
from runner import run_parallel_dynamic, run_parallel_static, run_sequential


def parse_arguments() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Parallel Pump-Valve Controller Simulation"
    )

    parser.add_argument(
        "--channels",
        type=int,
        default=16,
        help="Jumlah channel pump-valve",
    )

    parser.add_argument(
        "--cycles",
        type=int,
        default=8,
        help="Jumlah siklus kontrol pada setiap channel",
    )

    parser.add_argument(
        "--workers",
        type=int,
        default=4,
        help="Jumlah worker parallel",
    )

    parser.add_argument(
        "--delay-ms",
        type=int,
        default=25,
        help="Delay aktuasi per siklus dalam milidetik",
    )

    return parser.parse_args()


def save_csv(results: list[dict], output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)

    sequential_time = results[0]["time"]

    with output_path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        writer.writerow(
            [
                "method",
                "events",
                "pump_on",
                "valve_a_open",
                "valve_b_open",
                "alarms",
                "time_seconds",
                "speedup",
            ]
        )

        for result in results:
            speedup = sequential_time / result["time"] if result["time"] > 0 else 0

            writer.writerow(
                [
                    result["method"],
                    result["events"],
                    result["pump_on"],
                    result["valve_a_open"],
                    result["valve_b_open"],
                    result["alarms"],
                    f"{result['time']:.6f}",
                    f"{speedup:.2f}",
                ]
            )


def save_chart(results: list[dict], output_path: Path) -> None:
    # Matplotlib di-import di dalam fungsi agar tidak ikut terbawa saat
    # worker parallel dibuat pada Windows.
    import matplotlib.pyplot as plt

    output_path.parent.mkdir(parents=True, exist_ok=True)

    methods = [result["method"] for result in results]
    times = [result["time"] for result in results]

    plt.figure(figsize=(8, 5))
    plt.bar(methods, times)
    plt.title("Pump-Valve Control Execution Time")
    plt.xlabel("Method")
    plt.ylabel("Time (seconds)")
    plt.tight_layout()
    plt.savefig(output_path, dpi=150)
    plt.close()


def print_header(args: argparse.Namespace) -> None:
    print("=" * 72)
    print("PARALLEL PUMP-VALVE CONTROLLER SIMULATION")
    print(f"Channels : {args.channels}")
    print(f"Cycles   : {args.cycles}")
    print(f"Workers  : {args.workers}")
    print(f"Delay    : {args.delay_ms} ms")
    print("=" * 72)


def print_summary(results: list[dict]) -> None:
    sequential_time = results[0]["time"]

    print()
    print(
        f"{'Method':<22} "
        f"{'Events':<10} "
        f"{'Pump ON':<10} "
        f"{'Alarms':<10} "
        f"{'Time (s)':<12} "
        f"{'Speedup':<10}"
    )
    print("-" * 72)

    for result in results:
        speedup = sequential_time / result["time"] if result["time"] > 0 else 0

        print(
            f"{result['method']:<22} "
            f"{result['events']:<10} "
            f"{result['pump_on']:<10} "
            f"{result['alarms']:<10} "
            f"{result['time']:<12.6f} "
            f"{speedup:<10.2f}"
        )


def print_details(results: list[dict]) -> None:
    print()
    print("=" * 72)
    print("CHANNEL DETAILS")
    print("=" * 72)

    for result in results:
        print(f"\n{result['method']}")

        for detail in result["details"]:
            print(
                f"  Channel {detail['channel_id']:02d} | "
                f"events={detail['events']:<2} | "
                f"pump_on={detail['pump_on']:<2} | "
                f"valve_a={detail['valve_a_open']:<2} | "
                f"valve_b={detail['valve_b_open']:<2} | "
                f"alarms={detail['alarms']:<2}"
            )


def validate_arguments(args: argparse.Namespace) -> None:
    if args.channels < 1:
        raise ValueError("Jumlah channel minimal 1.")

    if args.cycles < 1:
        raise ValueError("Jumlah cycle minimal 1.")

    if args.workers < 1:
        raise ValueError("Jumlah worker minimal 1.")

    if args.delay_ms < 0:
        raise ValueError("Delay tidak boleh negatif.")


def main() -> None:
    args = parse_arguments()
    validate_arguments(args)

    channels = generate_channels(
        total_channels=args.channels,
        cycles=args.cycles,
        delay_ms=args.delay_ms,
    )

    print_header(args)

    results = [
        run_sequential(channels),
        run_parallel_static(channels, args.workers),
        run_parallel_dynamic(channels, args.workers),
    ]

    print_summary(results)
    print_details(results)

    output_dir = Path("results")

    save_csv(results, output_dir / "pump_valve_results.csv")
    save_chart(results, output_dir / "pump_valve_chart.png")

    print()
    print("File hasil telah disimpan:")
    print("- results/pump_valve_results.csv")
    print("- results/pump_valve_chart.png")


if __name__ == "__main__":
    main()