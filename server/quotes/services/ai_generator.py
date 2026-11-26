from datetime import date
from decouple import config
from google import genai
from ..models import DailyQuote

def buscar_frase_inedita():
	"""Tenta buscar uma frase na IA que nunca tenha sido usada no banco."""
	api_key = config('GEMINI_API_KEY')
	client = genai.Client(api_key=api_key)
	today_str = date.today().strftime("%d/%m/%Y")
	
	prompt = (
		f"Hoje é dia {today_str}. Gere uma frase inspiradora e motivacional inédita "
		f"sobre programação, tecnologia e desenvolvimento de software. "
		f"Retorne apenas o texto da frase, sem aspas ou introduções."
	)
	
	# Tenta até 5 vezes obter uma frase inédita no banco
	for _ in range(5):
		response = client.models.generate_content(
			model='gemini-3.8-flash',
			contents=prompt,
		)
		texto = response.text.strip()
		
		# Se a frase NÃO existe no banco de dados, ela é inédita
		if not DailyQuote.objects.filter(quote=texto).exists():
			return texto
					
	return texto  # Caso passe de 5 tentativas, retorna a última


def processar_frase_do_dia():
	"""
	Função principal executada à meia-noite e a cada 30min em caso de erro.
	"""
	today = date.today()
	frase_hoje = DailyQuote.objects.filter(created_at=today).first()
	
	try:
		# Tenta buscar na IA uma frase inédita
		nova_frase_texto = buscar_frase_inedita()
		
		if frase_hoje:
			# Se já existia (ex: fallback copiado do dia anterior), atualiza com a frase real da IA
			frase_hoje.quote = nova_frase_texto
			frase_hoje.is_fallback = False
			frase_hoje.save()
		else:
			# Cria o registro do dia com a frase inédita da IA
			DailyQuote.objects.create(quote=nova_frase_texto, created_at=today, is_fallback=False)
				
		print(f"[{today}] Frase atualizada com sucesso via IA!")
		return True

	except Exception as e:
		print(f"[{today}] Erro ao consultar a IA: {e}")
		
		# Se ainda não existe frase para hoje, copia a do dia anterior como precaução
		if not frase_hoje:
			ultima_frase = DailyQuote.objects.order_by('-created_at').first()
			texto_fallback = ultima_frase.quote if ultima_frase else "Código limpo é a base de um software sustentável."
			
			DailyQuote.objects.create(
				quote=texto_fallback,
				created_at=today,
				is_fallback=True  # Campo para identificar que precisa tentar de novo em 30 min
			)
			print(f"[{today}] Usada frase do dia anterior como fallback.")
					
		return False