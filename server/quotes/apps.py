import os
from django.apps import AppConfig

class QuotesConfig(AppConfig):
	default_auto_field = 'django.db.models.BigAutoField'
	name = 'quotes'

	def ready(self):
		# O RUN_MAIN impede que o scheduler rode 2 vezes no modo reload do Django
		if os.environ.get('RUN_MAIN', None) == 'true':
			from . import scheduler
			scheduler.start()