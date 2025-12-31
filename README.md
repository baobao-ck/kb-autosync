# AWS Knowledge Base Auto-Sync Lambda

Automatically triggers AWS Bedrock Knowledge Base ingestion when files are uploaded to S3.

## How It Works

```
S3 Upload → Lambda Function → Bedrock Knowledge Base Sync
```

## Prerequisites

- AWS Bedrock Knowledge Base with S3 data source configured
- Knowledge Base ID and Data Source ID
- AWS account with appropriate permissions

## Setup

### 1. Get Your IDs

From AWS Console → Bedrock → Knowledge bases:
- Copy your **Knowledge Base ID**
- Go to Data sources → Copy your **Data Source ID**

### 2. Create IAM Role

Create role for Lambda with these policies:

**Managed policy:**
- `AWSLambdaBasicExecutionRole`

**Inline policy:**
```json
{
    "Version": "2012-10-17",
    "Statement": [
        {
            "Effect": "Allow",
            "Action": [
                "bedrock:StartIngestionJob",
                "bedrock:GetIngestionJob"
            ],
            "Resource": "arn:aws:bedrock:*:*:knowledge-base/*"
        },
        {
            "Effect": "Allow",
            "Action": ["s3:GetObject", "s3:ListBucket"],
            "Resource": [
                "arn:aws:s3:::your-bucket-name/*",
                "arn:aws:s3:::your-bucket-name"
            ]
        }
    ]
}
```

Replace `your-bucket-name` with your actual bucket.

### 3. Create Lambda Function

1. AWS Console → Lambda → Create function
2. Settings:
   - **Runtime**: Python 3.12
   - **Execution role**: Use role from Step 2
3. Copy code from `autosync.py`
4. **Update these lines** with your actual IDs:
   ```python
   KNOWLEDGE_BASE_ID = "your-actual-knowledge-base-id"
   DATA_SOURCE_ID = "your-actual-data-source-id"
   ```
5. Deploy

### 4. Configure Lambda

- **Timeout**: 1 minute (Configuration → General configuration)
- **Memory**: 128 MB

### 5. Set Up S3 Trigger (Critical Step)

1. In Lambda function → **Add trigger**
2. Select **S3**
3. Configure:
   - **Bucket**: Your S3 bucket (same one linked to Knowledge Base)
   - **Event type**: All object create events
   - **Prefix** (optional): e.g., `documents/` to only trigger for specific folder
   - **Suffix** (optional): e.g., `.pdf` to only trigger for PDF files
4. Acknowledge recursive invocation warning
5. **Add**

**Important:**
- Lambda and S3 bucket must be in same region
- Each bucket can only have one trigger per prefix/suffix combination

### 6. Verify

Check S3 Console → Your bucket → Properties → Event notifications. Your Lambda trigger should be listed.

## Usage

Upload a file to S3:
```bash
aws s3 cp document.pdf s3://your-bucket-name/
```

Lambda automatically triggers and starts Knowledge Base ingestion.

## Testing

In Lambda console → Test tab, use this event:

```json
{
  "Records": [{
    "eventSource": "aws:s3",
    "eventName": "ObjectCreated:Put",
    "s3": {
      "bucket": {"name": "your-bucket-name"},
      "object": {"key": "test-file.pdf"}
    }
  }]
}
```

Expected response:
```json
{
  "statusCode": 202,
  "body": "{\"message\": \"Ingestion job started\", \"s3Key\": \"test-file.pdf\", \"ingestionJobId\": \"...\"}"
}
```

## Monitoring

- **Lambda logs**: CloudWatch → Log groups → `/aws/lambda/your-function-name`
- **Ingestion status**: Bedrock → Knowledge bases → Your KB → Data sources → Sync history

## Troubleshooting

| Issue | Solution |
|-------|----------|
| Lambda not triggering | Verify S3 trigger is configured (Lambda → Triggers tab) |
| Permission denied | Check IAM role has `bedrock:StartIngestionJob` permission |
| Timeout | Increase timeout to 1 minute in Lambda configuration |
| Wrong ingestion job | Verify Knowledge Base ID and Data Source ID in code |

## Environment Variables (Optional)

Instead of hardcoding IDs, set environment variables in Lambda Configuration:
- `KNOWLEDGE_BASE_ID`
- `DATA_SOURCE_ID`

Update code:
```python
import os
KNOWLEDGE_BASE_ID = os.environ.get('KNOWLEDGE_BASE_ID')
DATA_SOURCE_ID = os.environ.get('DATA_SOURCE_ID')
```

## Architecture Details

The function:
1. Receives S3 event notification
2. Validates it's an `ObjectCreated` event
3. Calls `bedrock-agent.start_ingestion_job()`
4. Returns ingestion job ID

Only processes S3 `ObjectCreated` events; ignores all others.
