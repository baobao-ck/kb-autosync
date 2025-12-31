import boto3
import json
from urllib.parse import unquote_plus

bedrock_agent = boto3.client("bedrock-agent")

KNOWLEDGE_BASE_ID = "your-actual-knowledge-base-id"
DATA_SOURCE_ID = "your-actual-data-source-id"


def lambda_handler(event, context):
    record = (event.get("Records") or [{}])[0]

    # Only handle S3 ObjectCreated events
    if record.get("eventSource") != "aws:s3":
        return {"statusCode": 200, "body": json.dumps({"message": "Ignored: not an S3 event"})}

    event_name = record.get("eventName", "")
    if not event_name.startswith("ObjectCreated:"):
        return {"statusCode": 200, "body": json.dumps({"message": f"Ignored: {event_name}"})}

    s3_key = unquote_plus(record["s3"]["object"]["key"])

    resp = bedrock_agent.start_ingestion_job(
        knowledgeBaseId=KNOWLEDGE_BASE_ID,
        dataSourceId=DATA_SOURCE_ID,
    )

    ingestion_job_id = resp.get("ingestionJob", {}).get("ingestionJobId")

    return {
        "statusCode": 202,
        "body": json.dumps(
            {
                "message": "Ingestion job started",
                "s3Key": s3_key,
                "ingestionJobId": ingestion_job_id,
            }
        ),
    }
