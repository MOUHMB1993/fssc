import unittest

import fssc


class SmokeTest(unittest.TestCase):
    def test_package_imports(self):
        self.assertEqual(fssc.__version__, "0.1.0")


if __name__ == "__main__":
    unittest.main()
