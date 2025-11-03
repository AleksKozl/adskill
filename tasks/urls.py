from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import TaskViewSet, api_root

router = DefaultRouter()
router.register(r'tasks', TaskViewSet, basename='task')

urlpatterns = [
    path('', api_root, name='api-root'),
    path('', include(router.urls)),
]
