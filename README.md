# CEFR Grammatical Expression Detector

This repository contains Docker images for frontend and backend for CGAnalyzer App.
You can use the following steps to deploy at google cloud
(You will need to install docker desktop and gcloud cloud CLI on your local computer.)
current ysy's app:  https://cganalyzer-frontend-617768269932.asia-northeast1.run.app/


1. Create google repositories
gcloud artifacts repositories create cefr-repo --repository-format=docker --location=asia-northeast1
gcloud auth configure-docker asia-northeast1-docker.pkg.dev

2. Create docker backend image as a local image from Docker Desktop 
cp Dockerfile_backend Dockerfile
docker buildx build -t cefr-backend-new .

3. Backend deploy
docker tag cefr-backend-new  asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-backend-new:tag1
gcloud builds submit --region=asia-northeast1 --tag=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-backend-new:tag1
gcloud run deploy --image=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-backend-new:tag1

4. Create docker frontend image as locker image from Docker desktop 
cp Dockerfile_frontend Dockerfile
docker buildx build -t cefr-frontend-new .

5. Frontend deploy
docker tag cefr-frontend-new  asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-frontend-new:tag1
gcloud builds submit --region=asia-northeast1 --tag=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-frontend-new:tag1
gcloud run deploy --image=asia-northeast1-docker.pkg.dev/cganalyzer/cefr-repo/cefr-frontend-new:tag1 





