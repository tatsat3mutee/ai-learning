"""Creates the small broken project our agent has to fix."""
import pathlib, tempfile

FILES = {
"pricing.py": '''def total(prices, discount_percent=0):
    """Add up prices, then take discount_percent off the sum."""
    subtotal = sum(prices)
    return round(subtotal - discount_percent, 2)
''',
"test_pricing.py": '''import unittest
from pricing import total

class TestTotal(unittest.TestCase):
    def test_no_discount(self):
        self.assertEqual(total([100, 50]), 150)

    def test_ten_percent_off(self):
        self.assertEqual(total([100, 50], 10), 135)

if __name__ == "__main__":
    unittest.main()
''',
"README.md": "# Shop\nPrices are in rupees.\n",
}

def make_repo():
    root = pathlib.Path(tempfile.mkdtemp(prefix="shop_"))
    for name, text in FILES.items():
        (root / name).write_text(text)
    return root
