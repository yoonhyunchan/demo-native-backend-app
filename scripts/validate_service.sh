#!/bin/bash

# 서버가 시작될 때까지 대기
sleep 10

# systemd 서비스 상태 확인
if systemctl is-active --quiet aws-backend.service; then
    echo "Service is running"
    
    # Health check 엔드포인트 확인
    response=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:8000/health-check)
    
    if [ "$response" -eq 200 ]; then
        echo "Service validation successful"
        exit 0
    else
        echo "Service validation failed with status code: $response"
        exit 1
    fi
else
    echo "Service is not running"
    exit 1
fi
