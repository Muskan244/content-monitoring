from django.urls import path

from .views import FlagListView, FlagUpdateView, KeywordListCreateView, ScanView

urlpatterns = [
    path('keywords/', KeywordListCreateView.as_view()),
    path('scan/', ScanView.as_view()),
    path('flags/', FlagListView.as_view()),
    path('flags/<int:pk>/', FlagUpdateView.as_view()),
]
