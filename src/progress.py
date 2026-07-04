from __future__ import annotations

import datetime as dt
import os
import time


def enabled() -> bool:
    return os.getenv("CODEDEMO_PROGRESS", "1") != "0"


def log(message: str) -> None:
    if enabled():
        now = dt.datetime.now().strftime("%H:%M:%S")
        print(f"[{now}] {message}", flush=True)


def timer() -> float:
    return time.perf_counter()


def elapsed(start: float) -> str:
    return f"{time.perf_counter() - start:.1f}s"
