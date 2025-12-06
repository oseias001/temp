import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'blacklist_project.settings')
django.setup()

from django.contrib.auth import get_user_model
from allauth.socialaccount.models import SocialApp
from django.contrib.sites.models import Site

User = get_user_model()

# Set admin password
# Create or update admin user
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("[OK] Superuser 'admin' created with password 'admin123'")
else:
    admin = User.objects.get(username='admin')
    admin.set_password('admin123')
    admin.save()
    print("[OK] Admin password set to 'admin123'")

# Get or create the default site
site, created = Site.objects.get_or_create(pk=1)
site.domain = '127.0.0.1:8000'
site.name = 'BlackList Local'
site.save()
print(f"[OK] Site configured: {site.domain}")

# Create Google Social App
google_app, created = SocialApp.objects.get_or_create(
    provider='google',
    defaults={
        'name': 'Google',
        'client_id': os.getenv('GOOGLE_CLIENT_ID'),
        'secret': os.getenv('GOOGLE_CLIENT_SECRET'),
    }
)

if not created:
    google_app.client_id = os.getenv('GOOGLE_CLIENT_ID')
    google_app.secret = os.getenv('GOOGLE_CLIENT_SECRET')
    google_app.save()

google_app.sites.add(site)
print(f"[OK] Google Social App configured {'(created)' if created else '(updated)'}")

print("\n[SUCCESS] Setup complete! You can now:")
print("   1. Run: python manage.py runserver")
print("   2. Visit: http://127.0.0.1:8000/accounts/login/")
print("   3. Click 'Google' to test social login")
