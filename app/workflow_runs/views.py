from base_assets.views import BaseAssetViewSet

from . import models
from . import serializers


class ArgoWorkflowRunViewSet(BaseAssetViewSet):
    serializer_class = serializers.ArgoWorkflowRunSerializer
    model_class = models.ArgoWorkflowRun
    filterset_fields = BaseAssetViewSet.filterset_fields + ['workflow_file', 'phase']
