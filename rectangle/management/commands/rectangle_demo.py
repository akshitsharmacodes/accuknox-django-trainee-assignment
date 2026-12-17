from django.core.management.base import BaseCommand

from rectangle.shapes import Rectangle


class Command(BaseCommand):
    help = "Show iteration over a Rectangle instance."

    def add_arguments(self, parser):
        parser.add_argument("length", type=int, nargs="?", default=10)
        parser.add_argument("width", type=int, nargs="?", default=5)

    def handle(self, *args, **options):
        rect = Rectangle(options["length"], options["width"])
        self.stdout.write(f"{rect}")
        for part in rect:
            self.stdout.write(str(part))
        self.stdout.write(f"list(rect) -> {list(rect)}")
