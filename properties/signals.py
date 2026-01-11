from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.core.cache import cache
from .models import Property
import logging

logger = logging.getLogger(__name__)

@receiver(post_save, sender=Property)
def invalidate_cache_on_save(sender, instance, **kwargs):
    """
    Signal handler to invalidate cache when a Property is saved (created or updated).
    """
    cache_key = 'all_properties'
    
    # Delete the cached properties
    cache.delete(cache_key)
    
    # Also delete the view-level cache key pattern
    # This is important because @cache_page uses a different key structure
    # We need to clear all view cache keys related to properties
    try:
        # django-redis supports delete_pattern
        cache.delete_pattern('*properties*')
    except AttributeError:
        # If delete_pattern is not supported, we'll just delete the specific key
        pass
    
    logger.info(f"Cache invalidated due to save operation on Property: {instance.id} - {instance.title}")

@receiver(post_delete, sender=Property)
def invalidate_cache_on_delete(sender, instance, **kwargs):
    """
    Signal handler to invalidate cache when a Property is deleted.
    """
    cache_key = 'all_properties'
    
    # Delete the cached properties
    cache.delete(cache_key)
    
    # Also delete the view-level cache key pattern
    try:
        cache.delete_pattern('*properties*')
    except AttributeError:
        pass
    
    logger.info(f"Cache invalidated due to delete operation on Property: {instance.id} - {instance.title}")