"""
One post_save receiver that records everything the three answers need.

`probe` is a plain dict that the caller can read after save() returns.
The receiver writes into it: which thread it ran in, when it started and
finished, and whether it was inside the caller's atomic block.
"""
import threading
import time

from django.db import transaction
from django.db.models.signals import post_save
from django.dispatch import receiver

from .models import AuditLog, Order

probe = {
    "sleep_seconds": 0,       # set by a demo to make the receiver slow
    "write_audit_log": False,  # set by the Q3 demo
}


def reset_probe(**settings):
    probe.clear()
    probe.update({"sleep_seconds": 0, "write_audit_log": False})
    probe.update(settings)


@receiver(post_save, sender=Order)
def order_saved(sender, instance, created, **kwargs):
    probe["receiver_started_at"] = time.perf_counter()
    probe["receiver_thread_id"] = threading.get_ident()
    probe["receiver_thread_name"] = threading.current_thread().name
    probe["receiver_in_atomic_block"] = transaction.get_connection().in_atomic_block

    if probe.get("sleep_seconds"):
        time.sleep(probe["sleep_seconds"])

    if probe.get("write_audit_log"):
        AuditLog.objects.create(message=f"Order {instance.pk} saved")

    probe["receiver_finished_at"] = time.perf_counter()
    probe["receiver_done"] = True
