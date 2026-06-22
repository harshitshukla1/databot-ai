from langchain.tools import tool
from src.storage import minio_client as mc

@tool
def list_minio_files(bucket: str) -> str:
    """
    List all files in a MinIO bucket.
    Buckets available: raw-data, processed-data, documents
    """
    try:
        files = mc.list_files(bucket)
        if not files:
            return f"Bucket '{bucket}' is empty."
        return f"Files in {bucket}:\n" + "\n".join(files)
    except Exception as e:
        return f"Error: {str(e)}"

@tool
def upload_to_minio(input: str) -> str:
    """
    Upload text data to MinIO.
    Input format: 'bucket|filename|content'
    Example: 'raw-data|test.txt|Hello World'
    """
    try:
        parts = input.split("|", 2)
        bucket, filename, content = parts[0], parts[1], parts[2]
        path = mc.upload_text(bucket, filename, content)
        return f"✅ Uploaded to {path}"
    except Exception as e:
        return f"Error: {str(e)}"
