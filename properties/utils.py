from django.core.cache import cache
from django.db import connection
from .models import Property
import logging
from django_redis import get_redis_connection

logger = logging.getLogger(__name__)

def get_all_properties():
    """
    Utility function to get all properties with low-level caching.
    Cache duration: 1 hour (3600 seconds)
    """
    cache_key = 'all_properties'
    
    # Try to get data from cache
    cached_data = cache.get(cache_key)
    
    if cached_data is not None:
        logger.info("Cache HIT: Retrieved properties from Redis cache")
        return cached_data
    
    # Cache miss - fetch from database
    logger.info("Cache MISS: Fetching properties from database")
    
    # Fetch properties from database
    properties = Property.objects.all()
    
    # Cache the queryset for 1 hour (3600 seconds)
    cache.set(cache_key, properties, 3600)
    
    # Log database query info
    logger.debug(f"Database queries executed: {len(connection.queries)}")
    
    return properties

def get_redis_cache_metrics():
    """
    Retrieve and analyze Redis cache metrics.
    Returns hit ratio and raw metrics.
    """
    try:
        # Get Redis connection
        redis_conn = get_redis_connection("default")
        
        # Get Redis INFO command output
        info = redis_conn.info()
        
        # Extract cache statistics
        hits = info.get('keyspace_hits', 0)
        misses = info.get('keyspace_misses', 0)
        
        # Calculate hit ratio
        total_operations = hits + misses
        hit_ratio = hits / total_operations if total_operations > 0 else 0
        
        metrics = {
            'keyspace_hits': hits,
            'keyspace_misses': misses,
            'total_operations': total_operations,
            'hit_ratio': round(hit_ratio, 4),
            'hit_percentage': round(hit_ratio * 100, 2),
            'redis_version': info.get('redis_version', 'N/A'),
            'used_memory_human': info.get('used_memory_human', 'N/A'),
            'connected_clients': info.get('connected_clients', 0),
        }
        
        # Log the metrics
        logger.info(f"Cache Metrics - Hits: {hits}, Misses: {misses}, "
                   f"Hit Ratio: {hit_ratio:.2%}, Total Operations: {total_operations}")
        
        return metrics
    
    except Exception as e:
        logger.error(f"Error fetching Redis cache metrics: {str(e)}")
        return {
            'error': str(e),
            'keyspace_hits': 0,
            'keyspace_misses': 0,
            'hit_ratio': 0
        }