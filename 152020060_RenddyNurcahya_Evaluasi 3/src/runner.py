from concurrent.futures import ProcessPoolExecutor
import time

from controller import simulate_channel
from distribution import split_even


def summarize(method: str, elapsed_time: float, channel_results: list[dict]) -> dict:
    return {
        "method": method,
        "events": sum(item["events"] for item in channel_results),
        "pump_on": sum(item["pump_on"] for item in channel_results),
        "valve_a_open": sum(item["valve_a_open"] for item in channel_results),
        "valve_b_open": sum(item["valve_b_open"] for item in channel_results),
        "alarms": sum(item["alarms"] for item in channel_results),
        "time": elapsed_time,
        "details": sorted(channel_results, key=lambda item: item["channel_id"]),
    }


def run_sequential(channels: list) -> dict:
    start_time = time.perf_counter()
    results = [simulate_channel(channel) for channel in channels]
    elapsed_time = time.perf_counter() - start_time

    return summarize("Sequential Control", elapsed_time, results)


def _run_group(group: list) -> list[dict]:
    return [simulate_channel(channel) for channel in group]


def run_parallel_static(channels: list, workers: int) -> dict:
    groups = split_even(channels, workers)

    start_time = time.perf_counter()
    results = []

    with ProcessPoolExecutor(max_workers=workers) as executor:
        futures = [executor.submit(_run_group, group) for group in groups if group]
        for future in futures:
            results.extend(future.result())

    elapsed_time = time.perf_counter() - start_time

    return summarize("Parallel Static", elapsed_time, results)


def run_parallel_dynamic(channels: list, workers: int) -> dict:
    start_time = time.perf_counter()

    with ProcessPoolExecutor(max_workers=workers) as executor:
        results = list(executor.map(simulate_channel, channels, chunksize=1))

    elapsed_time = time.perf_counter() - start_time

    return summarize("Parallel Dynamic", elapsed_time, results)
