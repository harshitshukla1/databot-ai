import io
import json
from minio import Minio
from src.config import config

client = Minio(
    config.MINIO_ENDPOINT,
    access_key=config.MINIO_ACCESS_KEY,
    secret_key=config.MINIO_SECRET_KEY,
    secure=False
)

BUCKETS = ['raw-data', 'processed-data', 'documents']

def setup_buckets():
    for bucket in BUCKETS:
        if not client.bucket_exists(bucket):
            client.make_bucket(bucket)
            print(f'✅ Bucket created: {bucket}')
        else:
            print(f'✅ Bucket exists: {bucket}')

def upload_json(bucket, filename, data):
    content = json.dumps(data, indent=2).encode('utf-8')
    client.put_object(bucket, filename, io.BytesIO(content), length=len(content))
    return f'{bucket}/{filename}'

def upload_text(bucket, filename, text):
    content = text.encode('utf-8')
    client.put_object(bucket, filename, io.BytesIO(content), length=len(content))
    return f'{bucket}/{filename}'

def list_files(bucket):
    return [obj.object_name for obj in client.list_objects(bucket)]

def download_text(bucket, filename):
    response = client.get_object(bucket, filename)
    return response.read().decode('utf-8')
