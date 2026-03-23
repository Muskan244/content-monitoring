from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView

from .models import Flag, Keyword
from .serializers import FlagSerializer, FlagStatusUpdateSerializer, KeywordSerializer
from .services import run_scan


class KeywordListCreateView(generics.ListCreateAPIView):
    queryset = Keyword.objects.all().order_by('id')
    serializer_class = KeywordSerializer


class ScanView(APIView):
    def post(self, request):
        result = run_scan()
        return Response(result, status=status.HTTP_200_OK)


class FlagListView(generics.ListAPIView):
    queryset = Flag.objects.select_related('keyword', 'content_item').all().order_by('id')
    serializer_class = FlagSerializer


class FlagUpdateView(generics.UpdateAPIView):
    queryset = Flag.objects.select_related('content_item').all()
    serializer_class = FlagStatusUpdateSerializer
    http_method_names = ['patch']
