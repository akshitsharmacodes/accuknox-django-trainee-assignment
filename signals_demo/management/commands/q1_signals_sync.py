"""
Q1: Are Django signals synchronous or asynchronous by default?

Proof: the receiver sleeps for 3 seconds. If signals were asynchronous,
save() would return at once and the receiver would still be running.
Instead, save() blocks for the whole 3 seconds and the receiver has
already finished by the time the next line of the caller runs.
"""
import time

from django.core.management.base import BaseCommand

from signals_demo.models import Order
from signals_demo.signals import probe, reset_probe


class Command(BaseCommand):
    help = "Q1: prove that Django signals run synchronously by default."

    def handle(self, *args, **options):
        reset_probe(sleep_seconds=3)

        self.stdout.write("Caller: calling Order.save() ...")
        start = time.perf_counter()
        Order.objects.create(item="Q1 order")
        elapsed = time.perf_counter() - start

        self.stdout.write(f"Caller: save() returned after {elapsed:.2f} seconds")
        self.stdout.write(f"Caller: receiver already done? {probe.get('receiver_done', False)}")
        self.stdout.write(
            f"Caller: receiver finished {probe['receiver_finished_at'] - start:.2f}s after save() began, "
            f"i.e. before save() returned"
        )

        if elapsed >= 3 and probe.get("receiver_done"):
            self.stdout.write(self.style.SUCCESS(
                "Result: SYNCHRONOUS. The caller waited for the receiver to finish."
            ))
        else:
            self.stdout.write(self.style.ERROR("Result: the receiver ran asynchronously."))
