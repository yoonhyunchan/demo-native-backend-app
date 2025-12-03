from fastapi import APIRouter, Depends, UploadFile, File, HTTPException
from typing import List
import boto3
from botocore.exceptions import ClientError
from config import get_settings
from logger import setup_logger

router = APIRouter(prefix="/api/s3", tags=["S3"])
settings = get_settings()
logger = setup_logger("s3")

# boto3 클라이언트 생성
if settings.aws_access_key_id and settings.aws_secret_access_key:
    s3_client = boto3.client(
        's3',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    logger.info("S3 client initialized with credentials")
else:
    # IAM Role 사용 (EC2 인스턴스에서 실행 시)
    s3_client = boto3.client('s3', region_name=settings.aws_default_region)
    logger.info("S3 client initialized with IAM Role")

@router.get("/buckets")
async def list_buckets():
    try:
        logger.info("Fetching S3 buckets list")
        response = s3_client.list_buckets()
        buckets = [bucket['Name'] for bucket in response['Buckets']]
        logger.info(f"Successfully fetched {len(buckets)} buckets")
        return {"buckets": buckets}
    except ClientError as e:
        logger.error(f"Error fetching buckets: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/buckets/{bucket_name}/objects")
async def list_objects(bucket_name: str):
    try:
        logger.info(f"Fetching objects from bucket: {bucket_name}")
        response = s3_client.list_objects_v2(Bucket=bucket_name)
        objects = []
        if 'Contents' in response:
            objects = [{"key": obj['Key'], "size": obj['Size'], "last_modified": obj['LastModified'].isoformat()} 
                      for obj in response['Contents']]
        logger.info(f"Successfully fetched {len(objects)} objects from {bucket_name}")
        return {"objects": objects}
    except ClientError as e:
        logger.error(f"Error fetching objects from {bucket_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/buckets/{bucket_name}/upload")
async def upload_file(bucket_name: str, file: UploadFile = File(...)):
    try:
        logger.info(f"Uploading file {file.filename} to bucket: {bucket_name}")
        s3_client.upload_fileobj(file.file, bucket_name, file.filename)
        logger.info(f"Successfully uploaded {file.filename} to {bucket_name}")
        return {"message": "File uploaded successfully", "key": file.filename}
    except ClientError as e:
        logger.error(f"Error uploading file to {bucket_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.delete("/buckets/{bucket_name}/objects/{object_key}")
async def delete_object(bucket_name: str, object_key: str):
    try:
        logger.info(f"Deleting object {object_key} from bucket: {bucket_name}")
        s3_client.delete_object(Bucket=bucket_name, Key=object_key)
        logger.info(f"Successfully deleted {object_key} from {bucket_name}")
        return {"message": "Object deleted successfully"}
    except ClientError as e:
        logger.error(f"Error deleting object from {bucket_name}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
