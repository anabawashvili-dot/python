import asyncio
import time

import aiohttp

BASE_URL = "https://jsonplaceholder.typicode.com/posts"


# ამოცანა 1: await, create_task და gather

async def download(name, seconds):
    print(f"{name} START")
    await asyncio.sleep(seconds)
    print(f"{name} DONE")
    return f"{name} done"


async def with_await():
    start = time.perf_counter()
    result_a = await download("file_a", 3)
    result_b = await download("file_b", 1)
    result_c = await download("file_c", 2)
    elapsed = time.perf_counter() - start
    print([result_a, result_b, result_c])
    print(f"ჯამური დრო: {elapsed:.2f} წმ")
    return elapsed


async def with_create_task():
    start = time.perf_counter()
    task_a = asyncio.create_task(download("file_a", 3))
    task_b = asyncio.create_task(download("file_b", 1))
    task_c = asyncio.create_task(download("file_c", 2))
    results = [await task_a, await task_b, await task_c]
    elapsed = time.perf_counter() - start
    print(results)
    print(f"ჯამური დრო: {elapsed:.2f} წმ")
    return elapsed


async def with_gather():
    start = time.perf_counter()
    results = await asyncio.gather(
        download("file_a", 3),
        download("file_b", 1),
        download("file_c", 2),
    )
    elapsed = time.perf_counter() - start
    print(results)
    print(f"ჯამური დრო: {elapsed:.2f} წმ")
    return elapsed


async def task1():
    print("\n=== ამოცანა 1 ===")
    variants = [
        ("await, სათითაოდ", with_await),
        ("create_task", with_create_task),
        ("gather", with_gather),
    ]
    rows = []
    for name, func in variants:
        print(f"\n--- {name} ---")
        rows.append((name, await func()))

    print(f"\n{'ვარიანტი':<20}{'დრო (წმ)':>10}")
    for name, elapsed in rows:
        print(f"{name:<20}{elapsed:>10.2f}")


# ამოცანა 2: შეცდომების დამუშავება 

async def parse_age(value):
    await asyncio.sleep(0.5)
    if not value.isdigit():
        raise ValueError(f"'{value}' არ არის რიცხვი")
    return int(value)


async def task2():
    print("\n=== ამოცანა 2 ===")
    values = ["25", "abc", "31", "-", "40"]

    # return_exceptions გარეშე: პირველივე შეცდომა გადმოდის except-ში
    try:
        await asyncio.gather(*(parse_age(v) for v in values))
    except ValueError as error:
        print(f"gather (return_exceptions=False): დაიჭირა ValueError: {error}")

    # return_exceptions=True: შეცდომები შედეგების სიაში ხვდება
    results = await asyncio.gather(
        *(parse_age(v) for v in values), return_exceptions=True
    )
    successful = [r for r in results if not isinstance(r, Exception)]
    errors_count = len(results) - len(successful)

    print(f"\nშედეგები: {results}")
    print(f"წარმატებული: {successful}")
    print(f"შეცდომების რაოდენობა: {errors_count}")

    # შედეგების რიგი values-ის რიგს ემთხვევა
    print("\nჩავარდნილი მნიშვნელობები:")
    for value, result in zip(values, results):
        if isinstance(result, Exception):
            print(f"'{value}' -> {type(result).__name__}")


#  ამოცანა 3: aiohttp 

async def fetch_post(session, post_id):
    async with session.get(f"{BASE_URL}/{post_id}") as response:
        response.raise_for_status()
        data = await response.json()
        return data["title"]


async def fetch_sequential(session, ids):
    titles = []
    for post_id in ids:
        titles.append(await fetch_post(session, post_id))
    return titles


async def task3():
    print("\n=== ამოცანა 3 ===")
    ids = list(range(1, 51))
    timeout = aiohttp.ClientTimeout(total=10)

    async with aiohttp.ClientSession(timeout=timeout) as session:
        start = time.perf_counter()
        sequential = await fetch_sequential(session, ids)
        sequential_time = time.perf_counter() - start

        start = time.perf_counter()
        concurrent = await asyncio.gather(*(fetch_post(session, i) for i in ids))
        gather_time = time.perf_counter() - start

        assert sequential == concurrent, "შედეგები განსხვავდება"

        print(f"{'ვარიანტი':<20}{'დრო (წმ)':>10}")
        print(f"{'თანმიმდევრული':<20}{sequential_time:>10.2f}")
        print(f"{'gather':<20}{gather_time:>10.2f}")

        # ჩავარდნილი მოთხოვნები
        all_ids = ids + [9999, 10000]
        results = await asyncio.gather(
            *(fetch_post(session, i) for i in all_ids), return_exceptions=True
        )

    failed = [
        (post_id, result)
        for post_id, result in zip(all_ids, results)
        if isinstance(result, Exception)
    ]
    print(f"წარმატებული: {len(results) - len(failed)}")
    print(f"ჩავარდა: {len(failed)}")
    for post_id, error in failed:
        if isinstance(error, aiohttp.ClientResponseError):
            print(f"post {post_id} -> {error.status}")
        else:
            print(f"post {post_id} -> {type(error).__name__}")


async def main():
    await task1()
    await task2()
    await task3()


if __name__ == "__main__":
    asyncio.run(main())