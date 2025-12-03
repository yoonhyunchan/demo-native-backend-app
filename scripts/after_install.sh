#!/bin/bash

cd /home/ec2-user/backend

# 가상환경 생성 (Python 3.13 사용)
python3.13 -m venv venv

# 가상환경 활성화 및 의존성 설치
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt

# systemd 서비스 파일 생성
cat > /etc/systemd/system/aws-backend.service << 'EOF'
[Unit]
Description=AWS Test Platform Backend API
After=network.target

[Service]
Type=simple
User=ec2-user
Group=ec2-user
WorkingDirectory=/home/ec2-user/backend
Environment="PATH=/home/ec2-user/backend/venv/bin"
ExecStart=/home/ec2-user/backend/venv/bin/uvicorn main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
EOF

# systemd 데몬 리로드
systemctl daemon-reload

# 권한 설정
chown -R ec2-user:ec2-user /home/ec2-user/backend
