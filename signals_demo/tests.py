"""
Automated versions of the three proofs. Run with: python manage.py test

TransactionTestCase is used (not TestCase) because TestCase wraps every
test in its own transaction, which would hide the Q3 behaviour.
"""
import threading
import time

from django.db import connections, transaction
from django.test import TransactionTestCase

from .models import AuditLog, Order
from .signals import probe, reset_probe


class Q1SignalsAreSynchronous(TransactionTestCase):
    def test_save_waits_for_slow_receiver(self):
        reset_probe(sleep_seconds=1)
        start = time.perf_counter()
        Order.objects.create(item="sync test")
        elapsed = time.perf_counter() - start

        self.assertTrue(probe.get("receiver_done"), "receiver had not finished when save() returned")
        self.assertGreaterEqual(elapsed, 1.0)
        self.assertLessEqual(probe["receiver_finished_at"], start + elapsed)


class Q2SignalsRunInCallerThread(TransactionTestCase):
    def test_main_thread(self):
        reset_probe()
        Order.objects.create(item="main thread")
        self.assertEqual(probe["receiver_thread_id"], threading.get_ident())

    def test_worker_thread(self):
        result = {}

        def worker():
            reset_probe()
            result["caller"] = threading.get_ident()
            Order.objects.create(item="worker thread")
            result["receiver"] = probe["receiver_thread_id"]
            connections.close_all()

        t = threading.Thread(target=worker)
        t.start()
        t.join()

        self.assertEqual(result["caller"], result["receiver"])
        self.assertNotEqual(result["caller"], threading.get_ident())


class Q3SignalsShareCallerTransaction(TransactionTestCase):
    def test_rollback_undoes_receiver_write(self):
        reset_probe(write_audit_log=True)
        with self.assertRaises(RuntimeError):
            with transaction.atomic():
                Order.objects.create(item="rolled back")
                self.assertEqual(AuditLog.objects.count(), 1)
                raise RuntimeError("force rollback")

        self.assertTrue(probe["receiver_in_atomic_block"])
        self.assertEqual(Order.objects.count(), 0)
        self.assertEqual(AuditLog.objects.count(), 0)

    def test_commit_keeps_receiver_write(self):
        reset_probe(write_audit_log=True)
        with transaction.atomic():
            Order.objects.create(item="committed")
        self.assertEqual(AuditLog.objects.count(), 1)
