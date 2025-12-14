import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

username = 'John'
email = 'john@example.com'
password = 'John123!'

try:
    if User.objects.filter(username=username).exists():
        u = User.objects.get(username=username)
        u.set_password(password)
        u.is_superuser = True
        u.is_staff = True
        if not u.email:
            u.email = email
        u.save()
        print(f"Updated existing user '{username}' and set superuser/staff.")
    else:
        su = User.objects.filter(is_superuser=True).first()
        if su:
            # rename existing superuser to desired username
            su.username = username
            su.set_password(password)
            su.email = email
            su.is_staff = True
            su.save()
            print(f"Renamed existing superuser to '{username}' and updated password.")
        else:
            User.objects.create_superuser(username, email, password)
            print(f"Created new superuser '{username}'.")
except Exception as e:
    print('Error updating/creating superuser:', e)
