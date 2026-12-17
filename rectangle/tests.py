from django.test import SimpleTestCase

from .shapes import Rectangle


class RectangleTests(SimpleTestCase):
    def test_iteration_order_and_format(self):
        self.assertEqual(list(Rectangle(10, 5)), [{"length": 10}, {"width": 5}])

    def test_can_iterate_more_than_once(self):
        rect = Rectangle(3, 4)
        self.assertEqual(list(rect), list(rect))

    def test_unpacking(self):
        length, width = Rectangle(7, 2)
        self.assertEqual(length, {"length": 7})
        self.assertEqual(width, {"width": 2})

    def test_requires_ints(self):
        for bad in [(1.5, 2), (2, "3"), (True, 2)]:
            with self.assertRaises(TypeError):
                Rectangle(*bad)

    def test_requires_both_arguments(self):
        with self.assertRaises(TypeError):
            Rectangle(5)
