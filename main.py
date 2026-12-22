import threading
import time
from concurrent.futures import ProcessPoolExecutor, ThreadPoolExecutor
from contextlib import nullcontext

import requests


def measure(func):
    """უშვებს ფუნქციას და აბრუნებს (შედეგი, დრო წამებში)."""
    start = time.perf_counter()
    result = func()
    return result, time.perf_counter() - start


# ამოცანა 1: თანმიმდევრული და პარალელური მოთხოვნები

thread_data = threading.local()


def fetch_post(post_id):
    # თითოეულ thread-ს საკუთარი Session აქვს და კავშირს ხელახლა იყენებს
    if not hasattr(thread_data, "session"):
        thread_data.session = requests.Session()

    url = f"https://jsonplaceholder.typicode.com/posts/{post_id}"
    response = thread_data.session.get(url, timeout=10)
    response.raise_for_status()
    return response.json()["title"]


def fetch_sequential(ids):
    titles = []
    for post_id in ids:
        titles.append(fetch_post(post_id))
    return titles


def fetch_threaded(ids, workers):
    with ThreadPoolExecutor(max_workers=workers) as executor:
        return list(executor.map(fetch_post, ids))


def task1():
    print("\n=== ამოცანა 1 ===")
    ids = range(1, 51)

    print("მოთხოვნები იგზავნება, დაელოდეთ...", flush=True)
    print(f"{'ვარიანტი':<28}{'დრო (წმ)':>10}", flush=True)
    try:
        expected, elapsed = measure(lambda: fetch_sequential(ids))
        print(f"{'თანმიმდევრული':<28}{elapsed:>10.2f}", flush=True)

        for workers in (1, 5, 10, 25):
            titles, elapsed = measure(lambda: fetch_threaded(ids, workers))
            assert titles == expected, f"განსხვავებული შედეგი: workers={workers}"
            name = f"ThreadPool, workers={workers}"
            print(f"{name:<28}{elapsed:>10.2f}", flush=True)
    except requests.RequestException as error:
        print(f"მოთხოვნა ვერ შესრულდა: {error}", flush=True)


#  ამოცანა 2: Lock და საბანკო ანგარიში 
class BankAccount:
    def __init__(self, balance=0, use_lock=True):
        self.balance = balance
        # nullcontext არაფერს აკეთებს, ანუ ეს არის "Lock-ის გარეშე" ვარიანტი
        self._lock = threading.Lock() if use_lock else nullcontext()

    def deposit(self, amount):
        with self._lock:
            current = self.balance
            time.sleep(0.0001)
            self.balance = current + amount

    def withdraw(self, amount):
        # შემოწმებაც Lock-ის შიგნით უნდა იყოს
        with self._lock:
            current = self.balance
            if amount > current:
                raise ValueError("ანგარიშზე არ არის საკმარისი თანხა")
            time.sleep(0.0001)
            self.balance = current - amount


def repeat(operation, amount, times=100):
    for _ in range(times):
        operation(amount)


def run_threads(operations):
    threads = [threading.Thread(target=repeat, args=(op, 10)) for op in operations]
    for thread in threads:
        thread.start()
    for thread in threads:
        thread.join()


def task2():
    print("\n=== ამოცანა 2 ===")

    for label, use_lock in (("Lock-ის გარეშე", False), ("Lock-ით", True)):
        account = BankAccount(0, use_lock=use_lock)
        run_threads([account.deposit] * 10)
        print(f"{label}: მოსალოდნელი 10000, მივიღეთ {account.balance}")

    account = BankAccount(5000)
    run_threads([account.deposit] * 5 + [account.withdraw] * 5)
    print(f"შეტანა + გატანა: საბოლოო ბალანსი {account.balance}")


#ამოცანა 3: CPU ამოცანა 

def is_prime(n):
    if n < 2:
        return False
    for i in range(2, int(n ** 0.5) + 1):
        if n % i == 0:
            return False
    return True


def count_primes(start, end):
    return sum(1 for n in range(start, end) if is_prime(n))


def primes_sequential(starts, ends):
    total = 0
    for start, end in zip(starts, ends):
        total += count_primes(start, end)
    return total


def primes_parallel(executor_class, starts, ends):
    with executor_class(max_workers=4) as executor:
        return sum(executor.map(count_primes, starts, ends))


def task3():
    print("\n=== ამოცანა 3 ===")
    ranges = [(i, i + 500_000) for i in range(0, 2_000_000, 500_000)]
    starts = [start for start, _ in ranges]
    ends = [end for _, end in ranges]

    variants = [
        ("თანმიმდევრული", lambda: primes_sequential(starts, ends)),
        ("Threads (4)", lambda: primes_parallel(ThreadPoolExecutor, starts, ends)),
        ("Processes (4)", lambda: primes_parallel(ProcessPoolExecutor, starts, ends)),
    ]

    print(f"{'ვარიანტი':<20}{'დრო (წმ)':>10}{'მარტივი რიცხვები':>20}")
    for name, func in variants:
        total, elapsed = measure(func)
        assert total == 148933, f"არასწორი შედეგი: {total}"
        print(f"{name:<20}{elapsed:>10.2f}{total:>20}")


if __name__ == "__main__":
    task1()
    task2()
    task3()