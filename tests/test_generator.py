import unittest
from src.core.generator import PasswordGenerator
from src.core.policies import PasswordPolicy

class TestPasswordGenerator(unittest.TestCase):
    def setUp(self):
        self.generator = PasswordGenerator()
        self.policy = PasswordPolicy()

    def test_generate_password_length(self):
        password = self.generator.generate_password(20)
        self.assertEqual(len(password), 20)

    def test_generate_password_characters(self):
        password = self.generator.generate_password(20)
        self.assertTrue(any(c.islower() for c in password))
        self.assertTrue(any(c.isupper() for c in password))
        self.assertTrue(any(c.isdigit() for c in password))
        self.assertTrue(any(c in '!@#$%^&*()-_=+[]{}|;:,.<>?/' for c in password))

    def test_password_policy(self):
        password = self.generator.generate_password(20)
        self.assertTrue(self.policy.validate(password))

if __name__ == '__main__':
    unittest.main()