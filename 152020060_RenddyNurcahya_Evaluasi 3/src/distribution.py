def split_even(items: list, workers: int) -> list[list]:
    groups = [[] for _ in range(workers)]

    for index, item in enumerate(items):
        groups[index % workers].append(item)

    return groups
