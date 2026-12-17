"""
Q2: Do Django signals run in the same thread as the caller?

Proof: compare threading.get_ident() in the caller and in the receiver.
To rule out coincidence, we also call save() from a brand-new worker
thread: the receiver then reports the worker thread's id, not the main
thread's, so it always follows whichever thread sent the signal.
"""
import threading

from django.core.management.base import BaseCommand
from django.db import connections

from signals_demo.models import Order
from signals_demo.signals import probe, reset_probe


class Command(BaseCommand):
    help = "Q2: prove that Django signals run in the caller's thread."

    def handle(self, *args, **options):
        # 1) Caller is the main thread.
        reset_probe()
        caller_id = threading.get_ident()
        Order.objects.create(item="Q2 order (main thread)")
        self.stdout.write(f"Main thread    caller id: {caller_id}  ({threading.current_thread().name})")
        self.stdout.write(
            f"               receiver id: {probe['receiver_thread_id']}  ({probe['receiver_thread_name']})"
        )
        same_main = caller_id == probe["receiver_thread_id"]

        # 2) Caller is a separate worker thread.
        result = {}

        def worker():
            reset_probe()
            result["caller_id"] = threading.get_ident()
            Order.objects.create(item="Q2 order (worker thread)")
            result["receiver_id"] = probe["receiver_thread_id"]
            connections.close_all()  # each thread has its own DB connection

        t = threading.Thread(target=worker, name="WorkerThread")
        t.start()
        t.join()

        self.stdout.write(f"Worker thread  caller id: {result['caller_id']}  (WorkerThread)")
        self.stdout.write(f"               receiver id: {result['receiver_id']}")
        same_worker = result["caller_id"] == result["receiver_id"]

        if same_main and same_worker and result["caller_id"] != caller_id:
            self.stdout.write(self.style.SUCCESS(
                "Result: SAME THREAD. The receiver always runs in the thread that called save()."
            ))
        else:
            self.stdout.write(self.style.ERROR("Result: the receiver ran in a different thread."))
