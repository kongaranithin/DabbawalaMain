try:
	from .celery import app as celery_app
except Exception:
	# Celery is optional for local development. If it's not installed,
	# avoid raising on import so Django can run without Celery/redis.
	celery_app = None

__all__ = ('celery_app',)
