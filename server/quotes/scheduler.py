from apscheduler.schedulers.background import BackgroundScheduler
from django_apscheduler.jobstores import DjangoJobStore
from datetime import date
from .models import DailyQuote
from .services.ai_generator import processar_frase_do_dia

def verificar_e_executar():
  today = date.today()
  frase_hoje = DailyQuote.objects.filter(created_at=today).first()

  # Se ainda não tem frase hoje OU se a frase atual é fallback (temporária), tenta a IA
  if not frase_hoje or frase_hoje.is_fallback:
    print("⏰ APScheduler: A executar tentativa de busca da frase na IA...")
    processar_frase_do_dia()

def start():
  scheduler = BackgroundScheduler()
  scheduler.add_jobstore(DjangoJobStore(), "default")

  # 1. Roda todos os dias exatamente às 00:00 (Meia-noite)
  scheduler.add_job(
    verificar_e_executar,
    'cron',
    hour=0,
    minute=0,
    id='gerar_frase_meia_noite',
    replace_existing=True
  )

  # 2. Roda a cada 30 minutos (caso a frase da meia-noite tenha caído no fallback de erro)
  scheduler.add_job(
    verificar_e_executar,
    'interval',
    minutes=30,
    id='retentativa_frase_fallback',
    replace_existing=True
  )

  scheduler.start()
  print("🚀 Agendador de tarefas (APScheduler) iniciado com sucesso!")