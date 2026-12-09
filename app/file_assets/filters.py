import base64

import django_filters
from django.utils.http import urlsafe_base64_decode
from rest_framework.exceptions import ValidationError

from . import models


class FileAssetFilterSet(django_filters.FilterSet):
    sha256sum = django_filters.CharFilter(method='filter_sha256sum')

    class Meta:
        model = models.FileAsset
        fields = ['title', 'virtual_lab']

    def filter_sha256sum(self, queryset, name, value):
        """ Filter by base64url-encoded SHA256 checksum (padding optional)

        Values are stored in standard base64 (as returned by S3), but the
        filter takes base64url (RFC 4648 §5) so that clients don't need to
        percent-encode them in the query string.
        """
        try:
            digest = urlsafe_base64_decode(value)
        except ValueError:
            digest = None
        if digest is None or len(digest) != 32:
            raise ValidationError({
                'sha256sum': 'must be a base64url-encoded SHA256 checksum',
                })
        return queryset.filter(sha256sum=base64.b64encode(digest).decode())
