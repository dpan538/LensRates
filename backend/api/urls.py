from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import LensViewSet, ScoreViewSet, SourceViewSet


router = DefaultRouter()
router.register("lenses", LensViewSet, basename="lens")
router.register("sources", SourceViewSet, basename="source")
router.register("scores", ScoreViewSet, basename="score")

urlpatterns = [
    path("", include(router.urls)),
]
