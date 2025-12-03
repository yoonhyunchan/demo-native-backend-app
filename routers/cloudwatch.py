from fastapi import APIRouter, HTTPException
import boto3
from botocore.exceptions import ClientError
from config import get_settings
from logger import setup_logger

router = APIRouter(prefix="/api/cloudwatch", tags=["CloudWatch"])
settings = get_settings()
logger = setup_logger("cloudwatch")

# boto3 클라이언트 생성
if settings.aws_access_key_id and settings.aws_secret_access_key:
    logs_client = boto3.client(
        'logs',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    cloudwatch_client = boto3.client(
        'cloudwatch',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    logger.info("CloudWatch client initialized with credentials")
else:
    # IAM Role 사용 (EC2 인스턴스에서 실행 시)
    logs_client = boto3.client('logs', region_name=settings.aws_default_region)
    cloudwatch_client = boto3.client('cloudwatch', region_name=settings.aws_default_region)
    logger.info("CloudWatch client initialized with IAM Role")

@router.get("/log-groups")
async def get_log_groups():
    try:
        response = logs_client.describe_log_groups()
        log_groups = [lg['logGroupName'] for lg in response['logGroups']]
        return {"log_groups": log_groups}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/log-groups/{log_group_name}/streams")
async def get_log_streams(log_group_name: str):
    try:
        response = logs_client.describe_log_streams(
            logGroupName=log_group_name,
            orderBy='LastEventTime',
            descending=True,
            limit=20
        )
        log_streams = [ls['logStreamName'] for ls in response['logStreams']]
        return {"log_streams": log_streams}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/log-groups/{log_group_name}/streams/{log_stream_name}/events")
async def get_log_events(log_group_name: str, log_stream_name: str):
    try:
        response = logs_client.get_log_events(
            logGroupName=log_group_name,
            logStreamName=log_stream_name,
            limit=100
        )
        events = [
            {
                "timestamp": event['timestamp'],
                "message": event['message']
            }
            for event in response['events']
        ]
        return {"events": events}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics/{namespace}")
async def get_metrics(namespace: str):
    try:
        response = cloudwatch_client.list_metrics(Namespace=namespace)
        metrics = [
            {
                "name": metric['MetricName'],
                "namespace": metric['Namespace']
            }
            for metric in response['Metrics']
        ]
        return {"metrics": metrics}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
