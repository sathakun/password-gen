import string
import secrets


class PasswordGenerator:
    """
    Simple secure password generator using the secrets module.
    Call generate_password(length) to get a password (default 20).
    """

    def __init__(self, allow_ambiguous=False):
        all_chars = string.ascii_letters + string.digits + string.punctuation
        if allow_ambiguous:
            self.alphabet = all_chars
        else:
            # remove commonly ambiguous characters
            ambiguous = set("lI1O0")
            self.alphabet = ''.join(ch for ch in all_chars if ch not in ambiguous)

    def generate_password(self, length=20):
        if not isinstance(length, int) or length < 1:
            raise ValueError("length must be a positive integer")
        return ''.join(secrets.choice(self.alphabet) for _ in range(length))