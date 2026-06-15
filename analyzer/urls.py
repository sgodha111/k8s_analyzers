from django.urls import path

from . import views

app_name = 'analyzer'

urlpatterns = [
    path('', views.index, name='index'),
    path('system-test/sample-result/', views.sample_result, name='sample_result'),
]
