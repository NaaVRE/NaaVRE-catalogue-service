import base64

from django.core.exceptions import ImproperlyConfigured
from django.core.files.storage import default_storage
from storages.backends.s3 import S3Storage


class S3StorageService:
    storage: S3Storage

    def __init__(self):
        if not isinstance(default_storage, S3Storage):
            raise ImproperlyConfigured(
                f'unsupported storage: {default_storage.__class__.__name__}. '
                'Use storages.backends.s3.S3Storage as the default storage to '
                'enable presigned upload.'
                )
        self.storage = default_storage

    def generate_presigned_upload_url(
            self, filename, content_type, expire=None, sha256sum=None
            ):
        """ Generate a presigned upload URL

        If `sha256sum` (hex-encoded) is set, the checksum is included in the
        signed URL. The client must then send it (base64-encoded) in the
        `x-amz-checksum-sha256` header of the upload request. S3 verifies the
        uploaded content against it, and stores it with the object.
        """
        key = self.storage.get_available_name(filename)

        if expire is None:
            expire = self.storage.querystring_expire

        params = {
            "Bucket": self.storage.bucket.name,
            "Key": key,
            "ContentType": content_type,
            }
        if sha256sum is not None:
            # TODO: receive the sha256 sum already base64-encoded to avoid this circus
            params["ChecksumSHA256"] = base64.b64encode(bytes.fromhex(sha256sum)).decode()

        url = self.storage.connection.meta.client.generate_presigned_url(
            "put_object",
            Params=params,
            ExpiresIn=expire,
            HttpMethod='PUT',
            )
        return key, url

    def exists(self, key):
        return self.storage.exists(key)

    def get_sha256sum(self, key):
        """ Get the hex-encoded SHA256 checksum of an object

        The checksum is retrieved from the object attributes, without
        downloading the object. Returns None if the object was uploaded without
        a SHA256 checksum.
        """
        response = self.storage.connection.meta.client.get_object_attributes(
            Bucket=self.storage.bucket.name,
            Key=key,
            ObjectAttributes=['Checksum'],
            )
        checksum = response.get('Checksum', {}).get('ChecksumSHA256')
        if checksum is None:
            return None
        # TODO: return b64 encoded
        return base64.b64decode(checksum).hex()

    def check_connection(self):
        self.storage.connection.meta.client.head_bucket(Bucket=self.storage.bucket.name)
