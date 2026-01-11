from django.apps import AppConfig

class PropertiesConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'properties'
    
    def ready(self):
        """
        Override ready() method to import signals when the app is ready.
        """
        # Import signals module
        import properties.signals