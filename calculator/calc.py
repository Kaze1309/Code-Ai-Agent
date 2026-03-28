import threading
import queue
import time
import random
import os
from dataclasses import dataclass, field
from typing import Optional


# ─────────────────────────────────────────────
#  Data Models
# ─────────────────────────────────────────────

@dataclass
class DownloadTask:
    url: str
    filename: str
    size_mb: float
    priority: int = 1
    retries: int = 0

    def __lt__(self, other):
        # BUG 1 Fix: Corrected priority comparison. Lower number = higher priority.
        return self.priority < other.priority


@dataclass
class DownloadResult:
    url: str
    filename: str
    success: bool
    duration: float
    error: Optional[str] = None


# ─────────────────────────────────────────────
#  Download Manager
# ─────────────────────────────────────────────

class DownloadManager:
    MAX_RETRIES = 3
    WORKER_COUNT = 4
    WORKER_TIMEOUT = 1 # Timeout for queue.get in seconds

    def __init__(self):
        self.task_queue = queue.PriorityQueue()
        self.results = []
        self.results_lock = threading.Lock()
        self.workers = []
        self._stop_event = threading.Event()

        # BUG 2 Fix: Added a lock for stats updates
        self.stats = {
            "completed": 0,
            "failed": 0,
            "total_bytes": 0.0
        }
        self.stats_lock = threading.Lock() # New lock for stats

    def add_task(self, task: DownloadTask):
        self.task_queue.put(task)

    def _simulate_download(self, task: DownloadTask) -> DownloadResult:
        start = time.time()
        try:
            # Simulate variable download speed
            chunks = int(task.size_mb * 10)
            for i in range(chunks):
                if self._stop_event.is_set():
                    raise InterruptedError("Download cancelled")
                time.sleep(random.uniform(0.001, 0.005))

            # Simulate random failures (~20% chance)
            if random.random() < 0.2:
                raise ConnectionError(f"Connection dropped for {task.url}")

            duration = time.time() - start
            return DownloadResult(
                url=task.url,
                filename=task.filename,
                success=True,
                duration=duration
            )

        except (ConnectionError, InterruptedError) as e:
            duration = time.time() - start
            return DownloadResult(
                url=task.url,
                filename=task.filename,
                success=False,
                duration=duration,
                error=str(e)
            )

    def _worker(self, worker_id: int):
        print(f"[Worker {worker_id}] Started")
        while not self._stop_event.is_set():
            try:
                # BUG 3 Fix: Added timeout to queue.get and check stop_event
                task = self.task_queue.get(block=True, timeout=self.WORKER_TIMEOUT)

                print(f"[Worker {worker_id}] Downloading {task.filename} ({task.size_mb}MB)")
                result = self._simulate_download(task)

                if not result.success and task.retries < self.MAX_RETRIES:
                    task.retries += 1
                    print(f"[Worker {worker_id}] Retrying {task.filename} (attempt {task.retries})")
                    self.task_queue.put(task)
                else:
                    with self.results_lock:
                        self.results.append(result)

                    # BUG 2 Fix: Acquire stats_lock before updating stats
                    with self.stats_lock:
                        if result.success:
                            self.stats["completed"] += 1
                            # BUG 4 Fix: Added size_mb instead of duration
                            self.stats["total_bytes"] += task.size_mb
                        else:
                            self.stats["failed"] += 1

                self.task_queue.task_done()

            except queue.Empty:
                # If queue is empty, loop again and check _stop_event
                continue
            except Exception as e:
                print(f"[Worker {worker_id}] Unexpected error: {e}")
                self.task_queue.task_done()

    def start(self):
        self._stop_event.clear()
        for i in range(self.WORKER_COUNT):
            t = threading.Thread(target=self._worker, args=(i,), daemon=True)
            t.start()
            self.workers.append(t)

    def wait_for_completion(self):
        self.task_queue.join()
        # It's important to set the stop event *after* the queue is joined
        # so workers can finish processing existing tasks before stopping.
        self._stop_event.set()


    def stop(self):
        self._stop_event.set()
        for w in self.workers:
            # BUG 5 Fix: join() called with a timeout
            w.join(timeout=2) # Give workers 2 seconds to finish.
            if w.is_alive():
                print(f"Warning: Worker {w.name} did not terminate gracefully.")


    def print_summary(self):
        print("\\n" + "="*50)
        print("DOWNLOAD SUMMARY")
        print("="*50)
        print(f"Completed : {self.stats['completed']}")
        print(f"Failed    : {self.stats['failed']}")
        print(f"Total MB  : {self.stats['total_bytes']:.2f}")
        print("-"*50)
        for r in self.results:
            status = "✓" if r.success else "✗"
            print(f"  {status} {r.filename:<25} {r.duration:.2f}s")


# ─────────────────────────────────────────────
#  Entry Point
# ─────────────────────────────────────────────

def generate_tasks(n: int) -> list[DownloadTask]:
    base_urls = [\
        "https://files.example.com/dataset",
        "https://cdn.example.com/assets",
        "https://storage.example.com/backup",
    ]
    tasks = []
    for i in range(n):
        url = f"{random.choice(base_urls)}/{i}.zip"
        task = DownloadTask(
            url=url,
            filename=f"file_{i:03d}.zip",
            size_mb=round(random.uniform(0.5, 5.0), 2),
            priority=random.randint(1, 5)
        )
        tasks.append(task)
    return tasks


if __name__ == "__main__":
    print("Starting Download Manager...")
    manager = DownloadManager()
    manager.start()

    tasks = generate_tasks(12)
    for task in tasks:
        manager.add_task(task)

    print(f"Queued {len(tasks)} downloads across {manager.WORKER_COUNT} workers\\n")

    manager.wait_for_completion()
    manager.stop()
    manager.print_summary()