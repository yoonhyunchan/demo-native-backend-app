#!/bin/bash

# Python 3.13 설치 확인
if ! command -v python3.13 &> /dev/null; then
    # Amazon Linux 2023의 경우
    yum install -y python3.13 python3.13-pip
fi

# 가상환경 도구 설치
python3.13 -m pip install virtualenv

# 기존 배포 디렉토리 정리
rm -rf /home/ec2-user/backend
mkdir -p /home/ec2-user/backend
