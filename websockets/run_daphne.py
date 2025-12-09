import sys
import os
from pathlib import Path
import django


if __name__ == "__main__":
    try:
        # insert here whatever commands you use to run daphne
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
        os.environ.setdefault("DJANGO_WEBSOCKETS", "1")

        sys.argv = ["daphne", "-b", "127.0.0.1", "-p", "6378", "core.asgi_daphne:application"]
        os.chdir(str(Path(os.getcwd()).parent))
        sys.path.insert(0, os.getcwd())
        print("Current path", os.getcwd())
        from daphne.cli import CommandLineInterface

        print("django daphne setup")
        django.setup()
        CommandLineInterface.entrypoint()
    except Exception as e:
        print(str(e))
        raise
