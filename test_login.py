import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.test import Client
from django.contrib.auth import get_user_model, authenticate
from django.conf import settings

User = get_user_model()

username = 'John'
password = 'John123!'

try:
    # allow the default test client host so admin page requests don't raise DisallowedHost
    settings.ALLOWED_HOSTS = list(getattr(settings, 'ALLOWED_HOSTS', []))
    if 'testserver' not in settings.ALLOWED_HOSTS:
        settings.ALLOWED_HOSTS.append('testserver')

    print('Checking user existence...')
    exists = User.objects.filter(username=username).exists()
    print('user exists:', exists)

    client = Client()
    logged_in = client.login(username=username, password=password)
    print('client.login returned:', logged_in)

    if logged_in:
        resp = client.get('/admin/')
        print('GET /admin/ status_code:', resp.status_code)
        if resp.status_code == 200:
            print('Admin access OK')
        else:
            loc = resp.get('Location') or (resp.headers.get('Location') if hasattr(resp, 'headers') else None)
            print('Admin access not OK, possibly redirected. Location:', loc)
    else:
        user = authenticate(username=username, password=password)
        print('authenticate returned:', user)
        if user:
            print('User authenticated; is_staff:', user.is_staff, 'is_superuser:', user.is_superuser)
        else:
            print('Authentication failed for provided credentials.')
except Exception as e:
    print('Error during test:', e)
