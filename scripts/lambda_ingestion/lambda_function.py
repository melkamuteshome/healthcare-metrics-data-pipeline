
import os
import json
import hashlib
import logging
import tempfile
from pathlib import Path
from datetime import datetime, timezone

import boto3
import google.auth
from googleapiclient.discovery import build
from googleapiclient.http import MediaIoBaseDownload
from botocore.exceptions import ClientError

logger = logging.getLogger()
logger.setLevel(logging.INFO)

BASE_DIR = Path(__file__).resolve().parent

CONFIG_PATH = Path(
    os.environ.get(
        "DRIVE_CONFIG_PATH",
        str(BASE_DIR / "google_drive_config.json")
    )
)

CREDENTIALS_PATH = Path(
    os.environ.get(
        "GOOGLE_APPLICATION_CREDENTIALS",
        str(BASE_DIR / "google_wif_credentials.json")
    )
)

SCOPES = [
    "https://www.googleapis.com/auth/drive.readonly"
]


def load_config():
    with CONFIG_PATH.open(encoding="utf-8-sig") as f:
        return json.load(f)


def create_drive_client():
    credentials, _ = google.auth.load_credentials_from_file(
        str(CREDENTIALS_PATH),
        scopes=SCOPES
    )

    return build(
        "drive",
        "v3",
        credentials=credentials,
        cache_discovery=False
    )


def list_drive_files(service, folder_id, recursive=True):
    files = []
    folders = [folder_id]
    visited = set()

    while folders:
        current_folder = folders.pop()

        if current_folder in visited:
            continue

        visited.add(current_folder)
        page_token = None

        while True:
            response = service.files().list(
                q=(
                    f"'{current_folder}' in parents "
                    "and trashed = false"
                ),
                fields=(
                    "nextPageToken,"
                    "files(id,name,mimeType,"
                    "modifiedTime,size,md5Checksum,version)"
                ),
                pageSize=100,
                pageToken=page_token,
                supportsAllDrives=True,
                includeItemsFromAllDrives=True
            ).execute(num_retries=3)

            for item in response.get("files", []):
                if item["mimeType"] == (
                    "application/vnd.google-apps.folder"
                ):
                    if recursive:
                        folders.append(item["id"])

                elif item["name"].lower().endswith(".csv"):
                    files.append(item)

            page_token = response.get("nextPageToken")

            if not page_token:
                break

    return list({f["id"]: f for f in files}.values())


def load_manifest(s3, bucket, key):
    # Prefix-scoped listing avoids relying on a missing
    # GetObject returning 404 under restricted IAM.
    response = s3.list_objects_v2(
        Bucket=bucket,
        Prefix=key
    )

    exists = any(
        obj["Key"] == key
        for obj in response.get("Contents", [])
    )

    if not exists:
        return {"files": {}}

    response = s3.get_object(
        Bucket=bucket,
        Key=key
    )

    return json.loads(response["Body"].read())


def save_manifest(s3, bucket, key, manifest):
    manifest["updated_at"] = datetime.now(
        timezone.utc
    ).isoformat()

    s3.put_object(
        Bucket=bucket,
        Key=key,
        Body=json.dumps(manifest, indent=2).encode("utf-8"),
        ContentType="application/json"
    )


def file_signature(file):
    return (
        file.get("md5Checksum")
        or file.get("version")
        or file["modifiedTime"]
    )


def download_and_upload(service, s3, file, bucket, key):
    with tempfile.TemporaryFile() as temp_file:
        request = service.files().get_media(
            fileId=file["id"],
            supportsAllDrives=True
        )

        downloader = MediaIoBaseDownload(
            temp_file,
            request,
            chunksize=8 * 1024 * 1024
        )

        done = False

        while not done:
            _, done = downloader.next_chunk(
                num_retries=3
            )

        downloaded_size = temp_file.tell()

        if file.get("size") is not None:
            if downloaded_size != int(file["size"]):
                raise ValueError("File size mismatch")

        temp_file.seek(0)
        checksum = hashlib.md5()

        while True:
            chunk = temp_file.read(8 * 1024 * 1024)

            if not chunk:
                break

            checksum.update(chunk)

        actual_md5 = checksum.hexdigest()
        expected_md5 = file.get("md5Checksum")

        if expected_md5 and actual_md5 != expected_md5:
            raise ValueError("File checksum mismatch")

        temp_file.seek(0)

        s3.upload_fileobj(
            temp_file,
            bucket,
            key,
            ExtraArgs={
                "ContentType": "text/csv",
                "Metadata": {
                    "drive-file-id": file["id"],
                    "source-md5": actual_md5
                }
            }
        )

    return downloaded_size


def lambda_handler(event, context):
    config = load_config()
    service = create_drive_client()

    s3 = boto3.client(
        "s3",
        region_name=config["aws_region"]
    )

    bucket = config["s3_bucket"]
    manifest_key = config["manifest_key"]

    files = list_drive_files(
        service,
        config["folder_id"],
        config.get("recursive", True)
    )

    logger.info("Discovered %s CSV files", len(files))

    if event.get("mode") == "discover":
        return {
            "status": "success",
            "files_discovered": len(files),
            "file_names": [f["name"] for f in files]
        }

    master_files = [
        f for f in files
        if f["name"] == config["master_file"]
    ]

    if len(master_files) != 1:
        raise ValueError(
            "Expected exactly one master staffing file"
        )

    manifest = load_manifest(
        s3, bucket, manifest_key
    )

    uploaded = 0
    skipped = 0
    failed = 0

    for file in files:
        file_id = file["id"]
        signature = file_signature(file)

        previous = manifest["files"].get(file_id)

        if (
            previous
            and previous["signature"] == signature
            and previous["name"] == file["name"]
        ):
            skipped += 1
            continue

        prefix = (
            config["staffing_prefix"]
            if file["name"] == config["master_file"]
            else config["supporting_prefix"]
        )

        key = (
            f"{prefix}{file_id}/"
            f"{signature}/{file['name']}"
        )

        try:
            size = download_and_upload(
                service, s3, file, bucket, key
            )

            manifest["files"][file_id] = {
                "name": file["name"],
                "signature": signature,
                "modified_time": file["modifiedTime"],
                "size": size,
                "s3_key": key,
                "ingested_at": datetime.now(
                    timezone.utc
                ).isoformat()
            }

            save_manifest(
                s3, bucket, manifest_key, manifest
            )

            uploaded += 1

            logger.info("Uploaded: %s", file["name"])

        except Exception:
            failed += 1
            logger.exception(
                "Ingestion failed: %s", file["name"]
            )
            raise

    return {
        "status": "success",
        "files_discovered": len(files),
        "files_uploaded": uploaded,
        "files_skipped": skipped,
        "files_failed": failed
    }
