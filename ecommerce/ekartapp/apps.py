from django.apps import AppConfig


class EkartappConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'ekartapp'
    
    def ready(self):
        """
        Import signals when the app is ready.
        
        This ensures signal handlers are connected before any database operations.
        """
        import ekartapp.signals
