#!/bin/bash

# systemd 서비스 시작 및 부팅 시 자동 시작 설정
systemctl enable aws-backend.service
systemctl start aws-backend.service
