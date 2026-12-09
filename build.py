"""
Runs on Vercel during each deploy, after packages are installed.

For production deploys it creates/updates the database tables (migrate),
so you never have to run migrations from your laptop against the live database.
Static files (collectstatic) are handled by Vercel automatically.
"""
import os

import django
from django.core.management import call_command


def main():
    os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")
    django.setup()
    if os.environ.get("VERCEL_ENV") == "production":
        print("Production deploy: running database migrations...")
        call_command("migrate", interactive=False)
    else:
        print("Preview deploy: skipping migrations.")


if __name__ == "__main__":
    main()
