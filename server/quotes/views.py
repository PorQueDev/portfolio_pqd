from datetime import date
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status

from .models import DailyQuote
from .serializers import DailyQuoteSerializer

class TodayQuoteView(APIView):
  def get(self, request):
    today = date.today()
    quote_obj = DailyQuote.objects.filter(created_at=today).first()

    # Se por algum motivo extremo não houver frase de hoje, busca a última do banco
    if not quote_obj:
      quote_obj = DailyQuote.objects.order_by('-created_at').first()

    if quote_obj:
      serializer = DailyQuoteSerializer(quote_obj)
      return Response(serializer.data, status=status.HTTP_200_OK)
        
    return Response({"error": "Nenhuma frase disponível."}, status=status.HTTP_404_NOT_FOUND)