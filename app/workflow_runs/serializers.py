from django.db.models import Q
from rest_framework import serializers

from base_assets.serializers import BaseAssetSerializer
from workflow_files.models import WorkflowFile
from . import models


class VisibleWorkflowFileField(serializers.HyperlinkedRelatedField):
    """ Workflow files that the requesting user can retrieve """
    view_name = 'workflowfile-detail'

    def get_queryset(self):
        user = self.context['request'].user
        return WorkflowFile.objects.filter(
            Q(owner=user)
            | Q(shared_with_users=user)
            | Q(shared_with_scopes__isnull=False)
            ).distinct()


class BaseWorkflowRunSerializer(BaseAssetSerializer):
    workflow_file = VisibleWorkflowFileField()

    class Meta(BaseAssetSerializer.Meta):
        model = models.BaseWorkflowRun


class ArgoWorkflowRunSerializer(BaseWorkflowRunSerializer):

    class Meta(BaseWorkflowRunSerializer.Meta):
        model = models.ArgoWorkflowRun
