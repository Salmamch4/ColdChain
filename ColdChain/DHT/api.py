from rest_framework import generics
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from .models import Dht11
from .serializers import DHT11serialize
from .services import traiter_mesure


@api_view(["GET"])
@permission_classes([IsAuthenticated])
def Dlist(request):
    return Response({"data": DHT11serialize(Dht11.objects.all(), many=True).data})


class Dhtviews(generics.CreateAPIView):
    queryset = Dht11.objects.all()
    serializer_class = DHT11serialize

    def perform_create(self, serializer):
        traiter_mesure(serializer.save())
