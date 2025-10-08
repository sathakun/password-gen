class PasswordPolicy:
    def __init__(self, min_length=8, require_uppercase=True, require_lowercase=True, require_numbers=True, require_special=True):
        self.min_length = min_length
        self.require_uppercase = require_uppercase
        self.require_lowercase = require_lowercase
        self.require_numbers = require_numbers
        self.require_special = require_special

    def validate(self, password):
        if len(password) < self.min_length:
            return False
        if self.require_uppercase and not any(c.isupper() for c in password):
            return False
        if self.require_lowercase and not any(c.islower() for c in password):
            return False
        if self.require_numbers and not any(c.isdigit() for c in password):
            return False
        if self.require_special and not any(c in "!@#$%^&*()-_=+[]{}|;:,.<>?/" for c in password):
            return False
        return True