import unittest

class TestSimple(unittest.TestCase):
    def test_addition(self):
        """Test that 1 + 1 equals 2."""
        self.assertEqual(1 + 1, 2)

if __name__ == '__main__':
    unittest.main()
