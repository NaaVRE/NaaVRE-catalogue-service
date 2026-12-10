from django.contrib import admin

SECTIONS = {
    "Auth": [
        "auth.User",
        "auth.Group",
        "oidc_jwt_auth.OIDCUser",
        "authtoken.TokenProxy",
        ],
    "PaaS": [
        "paas_configuration.PaasConfiguration",
        ],
    "Virtual Labs": [
        "virtual_labs.VirtualLab",
        "virtual_labs.VirtualLabLabel",
        "virtual_lab_instances.VirtualLabInstance",
        "binder_environments.BinderEnvironment",
        ],
    "Assets commons": [
        "base_assets.SharingScope",
        "file_assets.FileAssetCreationRequest",
        ],
    "Notebooks": [
        "notebook_files.NotebookFile",
        "notebook_files.NotebookFileVersionsCollection",
        ],
    "Workflow components": [
        "workflow_cells.Cell",
        "workflow_cells.CellVersionsCollection",
        "workflow_cells.CellContainerizationJob",
        "workflow_cells.BaseImage",
        "workflow_cells.Dependency",
        "workflow_cells.Input",
        "workflow_cells.Output",
        "workflow_cells.Conf",
        "workflow_cells.Param",
        "workflow_cells.Secret",
        ],
    "Workflows": [
        "workflow_files.WorkflowFile",
        "workflow_files.WorkflowFileVersionsCollection",
        "workflow_runs.ArgoWorkflowRun",
        ],
    }


class MyAdminSite(admin.AdminSite):
    def get_app_list(self, request, app_label=None):
        apps = super().get_app_list(request, app_label)
        if app_label:
            return apps
        models = {f'{a["app_label"]}.{m["object_name"]}': m
                  for a in apps for m in a["models"]}
        sections = [
            {
                "name": name, "app_label": name.lower(),
                "models": [models[k] for k in keys if k in models]
                }
            for name, keys in SECTIONS.items()
            if any(k in models for k in keys)
            ]
        assigned = {k for keys in SECTIONS.values() for k in keys}
        other = [m for k, m in models.items() if k not in assigned]
        if other:
            sections.append(
                {"name": "Other", "app_label": "other", "models": other}
                )
        return sections
