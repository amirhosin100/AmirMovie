import random
import string


def random_string(length=8):
    letters = string.ascii_letters + string.digits
    return ''.join(random.choices(letters, k=length))
