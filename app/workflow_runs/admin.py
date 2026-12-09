from django.contrib import admin

from base_assets.admin import BaseAssetAdmin
from . import models


@admin.register(models.ArgoWorkflowRun)
class ArgoWorkflowRunAdmin(BaseAssetAdmin):
    list_display = [
        "__str__",
        "owner",
        "virtual_lab",
        "created",
        "modified",
        "workflow_file",
        "phase",
        "progress",
        ]
    list_filter = BaseAssetAdmin.list_filter + ["phase"]
