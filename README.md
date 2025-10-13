# CEFR Grammatical Expression Detector

This repository contains Docker images for frontend and backend for CGAnalyzer App.
You can use the following steps to deploy at google cloud
(You will need to install docker desktop and gcloud cloud CLI on your local computer.)


1. Create google repositories
gcloud artifacts repositories create cefr-repo --repository-format=docker --location=asia-northeast1
gcloud auth configure-docker asia-northeast1-docker.pkg.dev

2. Create docker image as a local image from Docker Desktop 
docker buildx build -t cefr-backend -f Dockerfile_backend .
docker buildx build -t cefr-frontend -f Dockerfile_frontend .

3. Tag docker image and push to gcloud
3.1. Backend deploy
docker tag cefr-backend  asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-backend:tag1
gcloud builds submit --region=asia-northeast1 --tag=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-backend:tag1
gcloud run deploy --image=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-backend:tag1 
3.2. Frontend deploy
docker tag cefr-frontend  asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-frontend:tag1
gcloud builds submit --region=asia-northeast1 --tag=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-frontend:tag1
gcloud run deploy --image=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-frontend:tag1 





