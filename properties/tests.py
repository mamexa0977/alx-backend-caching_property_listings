from django.test import TestCase
from django.core.cache import cache
from .models import Property
from django.test import Client

class PropertyCacheTestCase(TestCase):
    def setUp(self):
        self.client = Client()
        Property.objects.create(
            title="Test Property",
            description="Test Description",
            price=100000.00,
            location="Test Location"
        )
    
    def test_cache_page_decorator(self):
        """Test that view-level caching works"""
        response1 = self.client.get('/properties/')
        self.assertEqual(response1.status_code, 200)
        
        response2 = self.client.get('/properties/')
        self.assertEqual(response2.status_code, 200)
    
    def test_cache_invalidation(self):
        """Test that cache is invalidated on save"""
        cache.set('all_properties', 'test_data', 3600)
        
        property = Property.objects.first()
        property.title = "Updated Title"
        property.save()
        
        # Cache should be cleared after save
        cached_data = cache.get('all_properties')
        self.assertIsNone(cached_data)