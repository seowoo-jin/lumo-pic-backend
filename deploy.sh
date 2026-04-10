#!/bin/bash
set -euo pipefail

APP_NAME="pickpic-backend"
AWS_PROFILE="seowoo"
AWS_REGION="ap-northeast-2"
ECR_REGISTRY=""
TIMESTAMP=$(date +%Y%m%d_%H%M%S)
IMAGE_TAG="${APP_NAME}:${TIMESTAMP}"
LOG_FILE="deploy.log"

log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1" | tee -a "${LOG_FILE}"
}

log "Starting deployment of ${APP_NAME}"
log "Image tag: ${IMAGE_TAG}"

# Build Docker image
log "Building Docker image..."
docker build -t "${IMAGE_TAG}" .

if [ $? -eq 0 ]; then
    log "Docker image built successfully: ${IMAGE_TAG}"
else
    log "ERROR: Docker image build failed"
    exit 1
fi

# Tag with latest
docker tag "${IMAGE_TAG}" "${APP_NAME}:latest"
log "Tagged image as ${APP_NAME}:latest"

# If ECR_REGISTRY is set, push to ECR
if [ -n "${ECR_REGISTRY}" ]; then
    log "Logging into ECR..."
    aws ecr get-login-password --region "${AWS_REGION}" --profile "${AWS_PROFILE}" | \
        docker login --username AWS --password-stdin "${ECR_REGISTRY}"

    ECR_IMAGE="${ECR_REGISTRY}/${IMAGE_TAG}"
    docker tag "${IMAGE_TAG}" "${ECR_IMAGE}"

    log "Pushing image to ECR: ${ECR_IMAGE}"
    docker push "${ECR_IMAGE}"

    if [ $? -eq 0 ]; then
        log "Image pushed to ECR successfully"
    else
        log "ERROR: Failed to push image to ECR"
        exit 1
    fi
fi

log "Deployment completed successfully"
log "Image: ${IMAGE_TAG}"
log "Timestamp: ${TIMESTAMP}"
log "AWS Profile: ${AWS_PROFILE}"
log "---"
