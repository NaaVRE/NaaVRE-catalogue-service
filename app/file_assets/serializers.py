import base64
import binascii

from rest_framework import serializers

from base_assets.serializers import BaseAssetSerializer
from . import models
from .services.s3storage import S3StorageService


def key_exists_in_s3(key):
    if not S3StorageService().exists(key):
        raise serializers.ValidationError(
            'no object with this key exists in the bucket'
            )


def key_does_not_exist_in_db(key):
    qs = models.FileAsset.objects.filter(file=key)
    if qs.exists():
        raise serializers.ValidationError(
            'a record with this key already exists in the database'
            )


def is_base64_sha256sum(value):
    """ Check that value is a base64-encoded SHA256 checksum """
    try:
        decoded = base64.b64decode(value, validate=True)
    except (binascii.Error, ValueError):
        decoded = None
    # Re-encoding ensures that the value is in canonical form, so that it can
    # be compared to the value returned by S3.
    if decoded is None or len(decoded) != 32 or base64.b64encode(decoded).decode() != value:
        raise serializers.ValidationError(
            'must be a base64-encoded SHA256 checksum'
            )


class FileAssetSerializer(BaseAssetSerializer):
    key = serializers.CharField(
        write_only=True,
        validators=[key_exists_in_s3, key_does_not_exist_in_db],
        )

    class Meta(BaseAssetSerializer.Meta):
        read_only_fields = ['file', 'sha256sum']

    def create(self, validated_data):
        key = validated_data.pop('key')
        # Retrieved before creating the record, so that S3 errors don't leave
        # a record without its checksum.
        sha256sum = S3StorageService().get_sha256sum(key)
        file = super().create(validated_data)
        file.file.name = key
        file.sha256sum = sha256sum
        file.save()
        return file


class PresignRequestSerializer(serializers.Serializer):
    filename = serializers.CharField()
    content_type = serializers.RegexField(r'^\w+/[-+.\w]+$')
    sha256sum = serializers.CharField(
        required=False,
        validators=[is_base64_sha256sum],
        help_text=(
            'Base64-encoded SHA256 checksum of the file. If set, the upload '
            'request must include the same value in the '
            '`x-amz-checksum-sha256` header.'
            ),
        )
