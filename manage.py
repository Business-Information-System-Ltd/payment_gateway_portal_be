
#!/usr/bin/env python

import os
import sys


def main():
    os.environ.setdefault(
        "DJANGO_SETTINGS_MODULE",
        "payment_gateway_be.settings"
    )

    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError(
            "Django could not be imported. "
            "Activate your virtual environment and install requirements."
        ) from exc

    execute_from_command_line(sys.argv)


if __name__ == "__main__":
    main()
