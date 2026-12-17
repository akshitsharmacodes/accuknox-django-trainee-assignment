"""
Q3: By default, do Django signals run in the same database transaction
as the caller?

Proof: inside transaction.atomic(), the caller saves an Order. The
receiver writes an AuditLog row. The caller then raises an error, so the
atomic block rolls back. If the receiver had its own transaction, its
AuditLog row would survive. It does not: both rows are gone, so they
were in one transaction. The receiver also reports that it was running
inside the caller's atomic block.
"""
from django.core.management.base import BaseCommand
from django.db import transaction

from signals_demo.models import AuditLog, Order
from signals_demo.signals import probe, reset_probe


class Command(BaseCommand):
    help = "Q3: prove that Django signals run in the caller's database transaction."

    def handle(self, *args, **options):
        reset_probe(write_audit_log=True)
        orders_before = Order.objects.count()
        logs_before = AuditLog.objects.count()

        try:
            with transaction.atomic():
                Order.objects.create(item="Q3 order")
                self.stdout.write(
                    f"Inside atomic block: AuditLog rows = {AuditLog.objects.count()} "
                    f"(receiver already wrote one)"
                )
                raise RuntimeError("force a rollback")
        except RuntimeError:
            self.stdout.write("Caller raised an error, so the atomic block rolled back.")

        orders_after = Order.objects.count()
        logs_after = AuditLog.objects.count()
        self.stdout.write(f"Receiver ran inside the caller's atomic block? {probe['receiver_in_atomic_block']}")
        self.stdout.write(f"Order rows:    before {orders_before}, after {orders_after}")
        self.stdout.write(f"AuditLog rows: before {logs_before}, after {logs_after}")

        if logs_after == logs_before and orders_after == orders_before and probe["receiver_in_atomic_block"]:
            self.stdout.write(self.style.SUCCESS(
                "Result: SAME TRANSACTION. Rolling back the caller also undid the receiver's write."
            ))
        else:
            self.stdout.write(self.style.ERROR("Result: the receiver's write survived the rollback."))
