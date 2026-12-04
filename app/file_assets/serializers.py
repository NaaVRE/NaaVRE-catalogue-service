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
    # TODO: must be b64 encoded
    sha256sum = serializers.RegexField(
        r'^[0-9a-fA-F]{64}$',
        required=False,
        help_text=(
            'Hex-encoded SHA256 checksum of the file. If set, the upload '
            'request must include the base64-encoded checksum in the '
            '`x-amz-checksum-sha256` header.'
            ),
        )

    def validate_sha256sum(self, value):
        return value.lower()
