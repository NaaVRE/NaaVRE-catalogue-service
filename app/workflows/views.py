from rest_framework.reverse import reverse

from base_assets.views import BaseAssetViewSet

from . import models
from . import serializers


class WorkflowViewSet(BaseAssetViewSet):
    """ Deprecated: use /workflow-runs/argo/ instead """
    serializer_class = serializers.WorkflowSerializer
    model_class = models.Workflow

    def finalize_response(self, request, response, *args, **kwargs):
        response = super().finalize_response(request, response, *args, **kwargs)
        # https://www.rfc-editor.org/rfc/rfc9745
        response['Deprecation'] = 'true'
        response['Link'] = (
            f'<{reverse("argoworkflowrun-list", request=request)}>;'
            f' rel="successor-version"'
            )
        return response
