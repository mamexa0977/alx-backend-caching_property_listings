from django.shortcuts import render
from django.http import JsonResponse
from django.views.decorators.cache import cache_page
from .utils import get_all_properties, get_redis_cache_metrics
import logging

logger = logging.getLogger(__name__)

# Cache the entire view response for 15 minutes (900 seconds)
@cache_page(60 * 15)
def property_list(request):
    """
    View to list all properties with view-level caching.
    This caches the entire HTTP response for 15 minutes.
    """
    try:
        # Get properties using our utility function (which also does low-level caching)
        properties = get_all_properties()
        
        # Convert QuerySet to list of dictionaries for JSON response
        properties_data = [
            {
                'id': property.id,
                'title': property.title,
                'description': property.description,
                'price': str(property.price),  # Convert Decimal to string
                'location': property.location,
                'created_at': property.created_at.isoformat(),
            }
            for property in properties
        ]
        
        logger.info(f"Fetched {len(properties_data)} properties for listing")
        return JsonResponse({
            'status': 'success',
            'count': len(properties_data),
            'properties': properties_data,
            'cache_type': 'view_level'
        })
    
    except Exception as e:
        logger.error(f"Error in property_list view: {str(e)}")
        return JsonResponse({
            'status': 'error',
            'message': str(e)
        }, status=500)

def cache_metrics(request):
    """
    View to display Redis cache metrics.
    """
    metrics = get_redis_cache_metrics()
    
    return JsonResponse({
        'status': 'success',
        'cache_metrics': metrics,
        'description': 'Redis cache performance metrics'
    })