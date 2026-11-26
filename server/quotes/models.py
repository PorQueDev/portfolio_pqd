from django.db import models

class DailyQuote(models.Model):
  quote = models.TextField(verbose_name="Frase")
  created_at = models.DateField(auto_now_add=True, verbose_name="Data de Criação")
  is_fallback = models.BooleanField(default=False, verbose_name="É frase temporária (fallback)?")

  def __str__(self):
    return f"Frase {self.created_at} {'(Fallback)' if self.is_fallback else ''}"