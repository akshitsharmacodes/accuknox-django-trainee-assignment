# AccuKnox Django Trainee assignment

A Django project with two apps:

- `signals_demo`: answers the three Django Signals questions, each with a runnable proof.
- `rectangle`: the `Rectangle` custom class.

## Setup

```bash
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
python manage.py migrate
```

## Run the proofs

```bash
python manage.py q1_signals_sync         # Question 1
python manage.py q2_signals_thread       # Question 2
python manage.py q3_signals_transaction  # Question 3
python manage.py rectangle_demo 10 5     # Rectangle class
python manage.py test                    # all 10 automated checks
```

## Answers

### Question 1: Are Django signals synchronous or asynchronous by default?

**Synchronous.** `Signal.send()` calls every connected receiver one after another, in
the same call stack, and only returns when the last one has finished.

Proof (`signals_demo/signals.py` and `signals_demo/management/commands/q1_signals_sync.py`):
the `post_save` receiver sleeps for 3 seconds. `Order.objects.create()` takes about
3 seconds to return, and the receiver has already finished by the next line of the caller.
If signals were asynchronous, `save()` would return immediately.

```
Caller: save() returned after 3.05 seconds
Caller: receiver already done? True
Result: SYNCHRONOUS. The caller waited for the receiver to finish.
```

### Question 2: Do Django signals run in the same thread as the caller?

**Yes.** The receiver is an ordinary function call made from inside `save()`, so it runs
in whatever thread called `save()`.

Proof (`q2_signals_thread.py`): the command compares `threading.get_ident()` in the caller
and in the receiver, first from the main thread and then from a new worker thread. In both
cases the ids match, and the worker case shows the receiver follows the caller rather than
always running in the main thread.

```
Main thread    caller id: 140340243394688  (MainThread)
               receiver id: 140340243394688  (MainThread)
Worker thread  caller id: 140340207150784  (WorkerThread)
               receiver id: 140340207150784
Result: SAME THREAD.
```

### Question 3: Do Django signals run in the same database transaction as the caller?

**Yes.** Because the receiver runs synchronously in the same thread, it uses the same
database connection, and so it is inside whatever transaction the caller has open.

Proof (`q3_signals_transaction.py`): inside `transaction.atomic()` the caller saves an
`Order`, and the receiver writes an `AuditLog` row. The caller then raises an error so the
block rolls back. The receiver's `AuditLog` row is rolled back too, which can only happen
if it was in the caller's transaction. The receiver also reports
`connection.in_atomic_block == True`.

```
Inside atomic block: AuditLog rows = 1 (receiver already wrote one)
Caller raised an error, so the atomic block rolled back.
Receiver ran inside the caller's atomic block? True
AuditLog rows: before 0, after 0
Result: SAME TRANSACTION.
```

If the caller is not inside `atomic()` (Django's default autocommit mode), each query
commits on its own, so the receiver's write is not tied to the caller's. To run code only
after the caller's transaction commits, use `transaction.on_commit()`.

## Custom Classes in Python: `Rectangle`

`rectangle/shapes.py`:

```python
class Rectangle:
    def __init__(self, length: int, width: int):
        for name, value in (("length", length), ("width", width)):
            if not isinstance(value, int) or isinstance(value, bool):
                raise TypeError(f"{name} must be an int, got {type(value).__name__}")
        self.length = length
        self.width = width

    def __iter__(self):
        yield {"length": self.length}
        yield {"width": self.width}
```

```
>>> list(Rectangle(10, 5))
[{'length': 10}, {'width': 5}]
```

`__iter__` is a generator, so every `for` loop gets a fresh iterator and the rectangle can
be iterated more than once.
