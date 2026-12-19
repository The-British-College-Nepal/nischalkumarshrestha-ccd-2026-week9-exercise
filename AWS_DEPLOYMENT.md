# Week 9 AWS Lambda & API Gateway Deployment Evidence

Fill out every field below after deploying `lambda_function.py` to **AWS Lambda (Python 3.12)**, connecting **Amazon API Gateway**, testing live, and deleting the API & Lambda function.

- **Student Name:** Nischal Kumar Shrestha
- **Student ID:** c7576168
- **AWS Region:** us-east-1
- **Lambda Function Name:** ccd-calculator-lambda (`arn:aws:lambda:us-east-1:168792664727:function:ccd-calculator-lambda`, Python 3.12)
- **API Gateway Invoke URL:** https://a4sndavp6k.execute-api.us-east-1.amazonaws.com
- **Cleanup Confirmed (API Gateway & Lambda Deleted):** Yes (deleted HTTP API `a4sndavp6k` / `ccd-calculator-api` and Lambda function `ccd-calculator-lambda`)

## Reflection & Observations
1. Sample live `curl` requests and responses against `https://a4sndavp6k.execute-api.us-east-1.amazonaws.com` (`$default` stage with `GET /calc`, `POST /calc`, and `GET /{op}/{a}/{b}`):
   - `curl "https://a4sndavp6k.execute-api.us-east-1.amazonaws.com/calc?a=12&b=8&op=add"` -> `HTTP 200`: `{"a": 12.0, "b": 8.0, "op": "add", "result": 20.0}`
   - `curl -X POST "https://a4sndavp6k.execute-api.us-east-1.amazonaws.com/calc" -H "Content-Type: application/json" -d '{"a": 15, "b": 3, "op": "div"}'` -> `HTTP 200`: `{"a": 15.0, "b": 3.0, "op": "div", "result": 5.0}`
   - `curl "https://a4sndavp6k.execute-api.us-east-1.amazonaws.com/mul/6/7"` -> `HTTP 200`: `{"a": 6.0, "b": 7.0, "op": "mul", "result": 42.0}`
   - `curl "https://a4sndavp6k.execute-api.us-east-1.amazonaws.com/calc?a=10&b=0&op=div"` -> `HTTP 400`: `{"error": "Cannot divide by zero"}`
2. AWS Lambda uses true pay-per-use serverless billing: you are charged only per invocation request and per 1 ms of execution duration (scaled by allocated memory, here 128 MB), with zero idle cost when no requests arrive. In contrast, EC2 and Elastic Beanstalk run persistent EC2 instances (and optional load balancers) that incur hourly/per-second compute charges continuously while running, even at 0% traffic.
3. Two distinct IAM mechanisms govern the setup: (a) the Lambda **execution role** (`arn:aws:iam::168792664727:role/LabRole` in AWS Academy Learner Lab), which Lambda assumes to run the function and write CloudWatch Logs, and (b) the Lambda **resource-based policy** (`lambda:InvokeFunction` granted to principal `apigateway.amazonaws.com` scoped to `SourceArn` `arn:aws:execute-api:us-east-1:168792664727:a4sndavp6k/*/*`), which authorizes API Gateway to invoke `ccd-calculator-lambda`.
4. A **cold start** occurs when AWS Lambda has no warm execution environment available for a request and must provision a microVM/container, load the Python 3.12 runtime and deployment package, and initialize module-level code before running `lambda_handler`. It matters most for latency-sensitive user-facing APIs with bursty or infrequent traffic, large dependency bundles, or VPC-attached functions; warm subsequent requests reuse the initialized environment without that startup overhead.
5. After testing, I deleted HTTP API `a4sndavp6k` (`apigatewayv2 delete_api`) and Lambda function `ccd-calculator-lambda` (`lambda delete_function`), then verified via AWS APIs that `apigatewayv2 get_apis` returned `[]` (`get_api` raised `NotFoundException`) and `lambda list_functions` no longer included `ccd-calculator-lambda` (`get_function` raised `ResourceNotFoundException`).
