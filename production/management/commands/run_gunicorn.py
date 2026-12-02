import os
import sys

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.core.wsgi import get_wsgi_application
from gunicorn import debug
from gunicorn.app.base import BaseApplication


class DjangoApplication(BaseApplication):
    def load_config(self):
        pass

    def add_arguments(self, parser):
        keys = sorted(self.cfg.settings, key=self.cfg.settings.__getitem__)
        keys.remove("check_config")
        keys.remove("config")
        keys.remove("paste")
        keys.remove("pythonpath")
        keys.remove("daemon")
        keys.remove("reload")
        keys.remove("reload_engine")
        keys.remove("reload_extra_files")

        for key in keys:
            self.cfg.settings[key].add_option(parser)

    def load_config_from_args(self, args):
        for key, value in args.items():
            if key in self.cfg.settings and value:
                self.cfg.set(key.lower(), value)

    def load(self):
        module_name = settings.SETTINGS_MODULE.split(".")[0]
        os.environ.setdefault("DJANGO_SETTINGS_MODULE", f"{module_name}.settings")
        return get_wsgi_application()

    def run(self):
        if self.cfg.spew:
            debug.spew()
        os.chdir(self.cfg.chdir)
        super().run()


class Command(BaseCommand):
    help = "Runs the web application using Gunicorn"

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._app = DjangoApplication()

    def add_arguments(self, parser):
        self._app.add_arguments(parser)

    def handle(self, *args, **options):
        try:
            self._app.load_config_from_args(options)
            sys.exit(self._app.run())
        except Exception as exc:
            raise CommandError(f"Failed to start Gunicorn: {exc}") from exc
