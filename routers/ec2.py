from fastapi import APIRouter, HTTPException
import boto3
from botocore.exceptions import ClientError
from config import get_settings
from logger import setup_logger

router = APIRouter(prefix="/api/ec2", tags=["EC2"])
settings = get_settings()
logger = setup_logger("ec2")

# boto3 클라이언트 생성
if settings.aws_access_key_id and settings.aws_secret_access_key:
    ec2_client = boto3.client(
        'ec2',
        region_name=settings.aws_default_region,
        aws_access_key_id=settings.aws_access_key_id,
        aws_secret_access_key=settings.aws_secret_access_key
    )
    logger.info("EC2 client initialized with credentials")
else:
    # IAM Role 사용 (EC2 인스턴스에서 실행 시)
    ec2_client = boto3.client('ec2', region_name=settings.aws_default_region)
    logger.info("EC2 client initialized with IAM Role")

@router.get("/instances")
async def list_instances():
    try:
        logger.info("Fetching EC2 instances list")
        response = ec2_client.describe_instances()
        instances = []
        for reservation in response['Reservations']:
            for instance in reservation['Instances']:
                instances.append({
                    "id": instance['InstanceId'],
                    "type": instance['InstanceType'],
                    "state": instance['State']['Name'],
                    "launch_time": instance['LaunchTime'].isoformat()
                })
        logger.info(f"Successfully fetched {len(instances)} instances")
        return {"instances": instances}
    except ClientError as e:
        logger.error(f"Error fetching instances: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/instances/{instance_id}/start")
async def start_instance(instance_id: str):
    try:
        logger.info(f"Starting instance: {instance_id}")
        ec2_client.start_instances(InstanceIds=[instance_id])
        logger.info(f"Instance {instance_id} start command sent")
        return {"message": f"Instance {instance_id} starting"}
    except ClientError as e:
        logger.error(f"Error starting instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/instances/{instance_id}/stop")
async def stop_instance(instance_id: str):
    try:
        logger.info(f"Stopping instance: {instance_id}")
        ec2_client.stop_instances(InstanceIds=[instance_id])
        logger.info(f"Instance {instance_id} stop command sent")
        return {"message": f"Instance {instance_id} stopping"}
    except ClientError as e:
        logger.error(f"Error stopping instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/instances/{instance_id}/status")
async def get_instance_status(instance_id: str):
    try:
        logger.info(f"Fetching status for instance: {instance_id}")
        response = ec2_client.describe_instance_status(InstanceIds=[instance_id])
        if response['InstanceStatuses']:
            status = response['InstanceStatuses'][0]
            logger.info(f"Instance {instance_id} status: {status['InstanceState']['Name']}")
            return {"status": status['InstanceState']['Name']}
        logger.warning(f"Instance {instance_id} status unknown")
        return {"status": "unknown"}
    except ClientError as e:
        logger.error(f"Error fetching status for instance {instance_id}: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))
