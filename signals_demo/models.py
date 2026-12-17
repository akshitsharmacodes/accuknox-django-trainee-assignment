from django.db import models


class Order(models.Model):
    """A simple model whose save() fires Django's built-in post_save signal."""

    item = models.CharField(max_length=100)

    def __str__(self):
        return self.item


class AuditLog(models.Model):
    """Rows written by the signal receiver. Used to prove the transaction question."""

    message = models.CharField(max_length=255)

    def __str__(self):
        return self.message
