from django.db.models import OuterRef, Q, Subquery
from rest_framework import decorators, response, viewsets

from catalog.models import Lens
from scoring.models import LensScore
from sources.models import Source

from .serializers import (
    ExtractedFeatureSerializer,
    LensDetailSerializer,
    LensListSerializer,
    LensScoreSerializer,
    SourceItemSerializer,
    SourceSerializer,
)


class LensViewSet(viewsets.ReadOnlyModelViewSet):
    serializer_class = LensListSerializer

    def get_queryset(self):
        latest = LensScore.objects.filter(lens=OuterRef("pk")).order_by("-computed_at")
        qs = Lens.objects.all().prefetch_related("aliases", "specs", "price_snapshots", "source_items", "features", "scores", "use_case_scores", "score_explanations")
        qs = qs.annotate(
            overall_score=Subquery(latest.values("overall_score")[:1]),
            value_score=Subquery(latest.values("value_score")[:1]),
            optical_score=Subquery(latest.values("optical_score")[:1]),
            data_confidence_score=Subquery(latest.values("data_confidence_score")[:1]),
        )
        for field in ["brand", "mount", "sensor_format", "lens_type"]:
            value = self.request.query_params.get(field)
            if value:
                qs = qs.filter(**{field: value})
        search = self.request.query_params.get("search")
        if search:
            qs = qs.filter(Q(model_name__icontains=search) | Q(brand__icontains=search) | Q(normalized_name__icontains=search) | Q(aliases__alias_text__icontains=search)).distinct()
        ordering = self.request.query_params.get("ordering")
        allowed = {"overall_score", "value_score", "optical_score", "data_confidence_score"}
        if ordering:
            desc = ordering.startswith("-")
            key = ordering[1:] if desc else ordering
            if key in allowed:
                qs = qs.order_by(ordering)
        return qs

    def get_serializer_class(self):
        if self.action == "retrieve":
            return LensDetailSerializer
        return LensListSerializer

    @decorators.action(detail=True, methods=["get"])
    def features(self, request, pk=None):
        lens = self.get_object()
        return response.Response(ExtractedFeatureSerializer(lens.features.select_related("source_item"), many=True).data)

    @decorators.action(detail=True, methods=["get"])
    def sources(self, request, pk=None):
        lens = self.get_object()
        return response.Response(SourceItemSerializer(lens.source_items.select_related("source"), many=True).data)

    @decorators.action(detail=True, methods=["get"])
    def scores(self, request, pk=None):
        lens = self.get_object()
        return response.Response(LensScoreSerializer(lens.scores.order_by("-computed_at"), many=True).data)


class SourceViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = Source.objects.all().prefetch_related("policies")
    serializer_class = SourceSerializer


class ScoreViewSet(viewsets.ReadOnlyModelViewSet):
    queryset = LensScore.objects.select_related("lens").order_by("-overall_score")
    serializer_class = LensScoreSerializer

    @decorators.action(detail=False, methods=["get"])
    def leaderboard(self, request):
        rows = self.get_queryset()[:50]
        payload = [
            {
                **LensScoreSerializer(score).data,
                "lens": {
                    "id": score.lens_id,
                    "brand": score.lens.brand,
                    "model_name": score.lens.model_name,
                    "mount": score.lens.mount,
                    "sensor_format": score.lens.sensor_format,
                },
            }
            for score in rows
        ]
        return response.Response(payload)
