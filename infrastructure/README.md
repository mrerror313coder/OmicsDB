Infrastructure & Deployment

This folder contains minimal Serverless Framework config for deploying the FastAPI app as an AWS Lambda behind API Gateway.

Quick deploy (after configuring credentials and environment variables):

1. Install Serverless and plugin
   npm i -g serverless
   npm i serverless-python-requirements

2. Set environment variables locally or in CI (AWS_REGION, MONGODB_URI)

3. Deploy
   serverless deploy --stage dev

Cleanup

  serverless remove --stage dev

Note: Keep resources small and enable billing alerts in AWS to avoid unexpected charges.