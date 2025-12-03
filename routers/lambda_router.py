from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import boto3
import json
from botocore.exceptions import ClientError
from config import get_settings
from logger import setup_logger

router = APIRouter(prefix="/api/lambda", tags=["Lambda"])
settings = get_settings()
logger = setup_logger("lambda")

# boto3 클라이언트 생성
if settings.aws_access_key_id and settings.aws_secret_access_key:
    lambda_client = boto3.client(
        'lambda',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    logs_client = boto3.client(
        'logs',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    logger.info("Lambda client initialized with credentials")
else:
    # IAM Role 사용 (EC2 인스턴스에서 실행 시)
    lambda_client = boto3.client('lambda', region_name=settings.aws_default_region)
    logs_client = boto3.client('logs', region_name=settings.aws_default_region)
    logger.info("Lambda client initialized with IAM Role")

class InvokeRequest(BaseModel):
    payload: dict

@router.get("/functions")
async def list_functions():
    try:
        response = lambda_client.list_functions()
        functions = []
        for func in response['Functions']:
            functions.append({
                "name": func['FunctionName'],
                "runtime": func['Runtime'],
                "last_modified": func['LastModified']
            })
        return {"functions": functions}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/functions/{function_name}/invoke")
async def invoke_function(function_name: str, request: InvokeRequest):
    try:
        response = lambda_client.invoke(
            FunctionName=function_name,
            InvocationType='RequestResponse',
            Payload=json.dumps(request.payload)
        )
        result = json.loads(response['Payload'].read())
        return {
            "status_code": response['StatusCode'],
            "result": result
        }
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/functions/{function_name}/logs")
async def get_logs(function_name: str):
    try:
        log_group_name = f"/aws/lambda/{function_name}"
        response = logs_client.describe_log_streams(
            logGroupName=log_group_name,
            orderBy='LastEventTime',
            descending=True,
            limit=1
        )
        
        if response['logStreams']:
            log_stream = response['logStreams'][0]['logStreamName']
            events_response = logs_client.get_log_events(
                logGroupName=log_group_name,
                logStreamName=log_stream,
                limit=50
            )
            logs = [event['message'] for event in events_response['events']]
            return {"logs": logs}
        return {"logs": []}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))
