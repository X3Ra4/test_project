import os
import sys
import django


def setup_django():
    BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))

    if BASE_DIR not in sys.path:
        sys.path.insert(0, BASE_DIR)

    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "_project.settings")

    django.setup()
