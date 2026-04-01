from django.core.management.base import BaseCommand


class Command(BaseCommand):
    help = 'Create a demo staff user and print an auth token (for development only)'

    def add_arguments(self, parser):
        parser.add_argument('--username', default='demo_staff')
        parser.add_argument('--email', default='demo@local')
        parser.add_argument('--password', default='demo123')

    def handle(self, *args, **options):
        username = options['username']
        email = options['email']
        password = options['password']

        from django.contrib.auth import get_user_model
        User = get_user_model()
        user, created = User.objects.get_or_create(username=username, defaults={'email': email})
        if created:
            user.set_password(password)
            user.is_staff = True
            user.is_superuser = True
            user.save()
            self.stdout.write(self.style.SUCCESS(f'Created staff user {username}'))
        else:
            # ensure staff privileges
            if not user.is_staff:
                user.is_staff = True
                user.save()
            self.stdout.write(self.style.WARNING(f'User {username} already exists'))

        try:
            from rest_framework.authtoken.models import Token
            token, _ = Token.objects.get_or_create(user=user)
            self.stdout.write(self.style.SUCCESS(f'Token: {token.key}'))
        except Exception as e:
            self.stdout.write(self.style.ERROR(f'Could not create token: {e}'))
