# NaaVRE-catalogue-service



## Running locally

Install dependencies

```shell
virtualenv venv
. venv/bin/activate
pip install -r requirements.txt
```

Start the dev database and object store:

```shell
docker compose -f dev/docker-compose.yaml up
```

Run the dev server (this also populates the dev database and loads fixtures):

```shell
while read env; do export $env; done < dev/catalogue-service.env
bash app/entrypoint.sh
```

API testing is done with [bruno](https://github.com/usebruno/bruno), and the collection in the [./bruno](./bruno) folder.

To run the API test from the command line:

```shell
npm install
cd bruno
bru run --env localhost
```

(Optional) To reset the dev database, run `docker stop naavre-catalogue-db` and `docker rm naavre-catalogue-db`, then
follow the steps starting from “Start the dev database”.


## Deploying with Helm

### Prerequisite

Create a bucket in a S3-compatible object storage. Generate an access- and secret key with the following policy (replace `"BUCKET_NAME"` with the actual value):

```json
  {
    "Version": "2012-10-17",
    "Statement": [
      {
        "Action": [
          "s3:GetObject",
          "s3:GetObjectAttributes",
          "s3:PutObject",
          "s3:DeleteObject",
          "s3:ListBucket"
        ],
        "Effect": "Allow",
        "Resource": [
          "arn:aws:s3:::BUCKET_NAME",
          "arn:aws:s3:::BUCKET_NAME/*"
        ]
      }
    ]
  }
```

### Deployment

Create a custom `values.yaml` file (example: [helm/naavre-catalogue-service/values-example.yaml](./helm/naavre-catalogue-service/values-example.yaml); default values: [helm/naavre-catalogue-service/values.yaml](./helm/naavre-catalogue-service/values.yaml)).

Deploy:

```shell
helm -n my-ns upgrade --install naavre-catalogue-service oci://ghcr.io/naavre/charts/naavre-catalogue-service --version v0.1.1 -f values.yaml
```

## Operation

### Cleaning up dangling S3 objects

To create a new file asset, clients should perform three queries:

1. Generate a pre-signed upload URL from `POST /{asset}/presign/`
2. Upload the file to the bucket using the pre-signed URL
3. Create the asset record `POST /{asset}/`

To allow deduplication, clients can pass the base64-encoded SHA256 checksum of the file to step 1
(`{"filename": "...", "content_type": "...", "sha256sum": "WJG1tS..."}`). In that
case, step 2 must include the same value in the `x-amz-checksum-sha256` header, and S3 rejects the upload if the content
doesn't match. The checksum is then exposed as the read-only `sha256sum` field of the record created in step 3 (it is
`null` for files uploaded without a checksum). Existing records with the same content can be found with
`GET /{asset}/?sha256sum=...`, where the checksum is base64url-encoded.

If clients don't perform step 3, unreferenced files are left in the bucket. These files can be deleted by running the following command

```shell
python app/manage.py cleanup_fileassetcreationrequests
```
