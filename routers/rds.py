from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import boto3
from botocore.exceptions import ClientError
from config import get_settings
from logger import setup_logger

router = APIRouter(prefix="/api/rds", tags=["RDS"])
settings = get_settings()
logger = setup_logger("rds")

# boto3 클라이언트 생성
if settings.aws_access_key_id and settings.aws_secret_access_key:
    rds_client = boto3.client(
        'rds',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    logger.info("RDS client initialized with credentials")
else:
    # IAM Role 사용 (EC2 인스턴스에서 실행 시)
    rds_client = boto3.client('rds', region_name=settings.aws_default_region)
    logger.info("RDS client initialized with IAM Role")

class QueryRequest(BaseModel):
    query: str

@router.get("/instances")
async def list_instances():
    try:
        response = rds_client.describe_db_instances()
        instances = []
        for db in response['DBInstances']:
            instances.append({
                "id": db['DBInstanceIdentifier'],
                "engine": db['Engine'],
                "status": db['DBInstanceStatus'],
                "endpoint": db.get('Endpoint', {}).get('Address', 'N/A')
            })
        return {"instances": instances}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/instances/{instance_id}/test")
async def test_connection(instance_id: str):
    try:
        response = rds_client.describe_db_instances(DBInstanceIdentifier=instance_id)
        if response['DBInstances']:
            db = response['DBInstances'][0]
            if db['DBInstanceStatus'] == 'available':
                return {"status": "success", "message": "Connection available"}
        return {"status": "error", "message": "Instance not available"}
    except ClientError as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/instances/{instance_id}/query")
async def execute_query(instance_id: str, request: QueryRequest):
    # 실제 구현에서는 RDS Data API 또는 직접 연결 필요
    # 여기서는 시뮬레이션
    return {
        "status": "success",
        "rows": [{"id": 1, "name": "Sample Data"}],
        "query": request.query
    }
