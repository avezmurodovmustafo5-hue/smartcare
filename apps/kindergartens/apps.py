from django.apps import AppConfig


class KindergartensConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'apps.kindergartens'
    verbose_name = 'Детские сады'
    
    def ready(self):
        import apps.kindergartens.signals  # noqa