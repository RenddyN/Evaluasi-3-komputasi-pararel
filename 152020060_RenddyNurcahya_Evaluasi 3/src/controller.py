from dataclasses import dataclass
import time


@dataclass
class ChannelConfig:
    channel_id: int
    cycles: int
    delay_ms: int
    moisture_threshold: float
    max_pressure: float


def generate_channels(total_channels: int, cycles: int, delay_ms: int) -> list[ChannelConfig]:
    channels = []

    for channel_id in range(1, total_channels + 1):
        threshold = 0.42 + ((channel_id % 4) * 0.03)
        max_pressure = 100.0 + ((channel_id % 3) * 10.0)

        channels.append(
            ChannelConfig(
                channel_id=channel_id,
                cycles=cycles,
                delay_ms=delay_ms,
                moisture_threshold=threshold,
                max_pressure=max_pressure,
            )
        )

    return channels


def read_sensor(channel_id: int, cycle: int) -> tuple[float, float]:
    moisture_raw = (channel_id * 37 + cycle * 17) % 100
    pressure_raw = 45 + ((channel_id * 13 + cycle * 11) % 45)

    moisture = moisture_raw / 100
    pressure = float(pressure_raw)

    return moisture, pressure


def decide_control(config: ChannelConfig, moisture: float, pressure: float) -> tuple[bool, bool, bool, bool]:
    alarm = pressure > config.max_pressure
    pump_on = moisture < config.moisture_threshold and not alarm

    valve_a_open = pump_on and config.channel_id % 2 == 1
    valve_b_open = pump_on and config.channel_id % 2 == 0

    return pump_on, valve_a_open, valve_b_open, alarm


def simulate_channel(config: ChannelConfig) -> dict:
    start_time = time.perf_counter()

    pump_on_count = 0
    valve_a_count = 0
    valve_b_count = 0
    alarm_count = 0

    for cycle in range(1, config.cycles + 1):
        moisture, pressure = read_sensor(config.channel_id, cycle)
        pump_on, valve_a_open, valve_b_open, alarm = decide_control(config, moisture, pressure)

        if pump_on:
            pump_on_count += 1
        if valve_a_open:
            valve_a_count += 1
        if valve_b_open:
            valve_b_count += 1
        if alarm:
            alarm_count += 1

        time.sleep(config.delay_ms / 1000)

    elapsed_time = time.perf_counter() - start_time

    return {
        "channel_id": config.channel_id,
        "cycles": config.cycles,
        "events": config.cycles,
        "pump_on": pump_on_count,
        "valve_a_open": valve_a_count,
        "valve_b_open": valve_b_count,
        "alarms": alarm_count,
        "time": elapsed_time,
    }
