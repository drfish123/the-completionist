from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    """Extended user profile for artists."""
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    specialty = models.CharField(max_length=100, blank=True, help_text="e.g., Character Art, Concept Art")
    
    # Settings
    reflection_seconds = models.IntegerField(default=60, help_text="Commit reflection period in seconds")
    
    created_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.user.username}'s Profile"
