from django.db import models

from base_assets.models import BaseAsset
from workflow_files.models import WorkflowFile


class BaseWorkflowRun(BaseAsset):
    workflow_file = models.ForeignKey(
        WorkflowFile,
        related_name='workflow_runs',
        on_delete=models.CASCADE,
        help_text='Workflow file from which the run was submitted',
        )
    parameters = models.JSONField(
        default=list, blank=True,
        help_text='Parameters with which the workflow was submitted',
        )


class ArgoWorkflowRun(BaseWorkflowRun):
    class Phase(models.TextChoices):
        UNKNOWN = '', 'Unknown'
        PENDING = 'Pending', 'Pending'
        RUNNING = 'Running', 'Running'
        SUCCEEDED = 'Succeeded', 'Succeeded'
        FAILED = 'Failed', 'Failed'
        ERROR = 'Error', 'Error'

    run_url = models.URLField(
        blank=True, verbose_name='run URL',
        help_text='URL of the workflow run on Argo',
        )
    phase = models.CharField(
        max_length=9, choices=Phase, default=Phase.UNKNOWN, blank=True,
        help_text='Argo workflow phase',
        )
    progress = models.CharField(
        max_length=50, blank=True,
        help_text='Argo workflow progress (example: 3/5)',
        )
    nodes = models.JSONField(
        default=dict, blank=True,
        help_text='Argo workflow nodes status',
        )
