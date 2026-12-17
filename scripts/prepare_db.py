"""Apply this project's simple SQL statements separately through the RDS Data API."""
import json
import boto3
from upload_s3 import ROOT, output

if __name__ == "__main__":
    api = boto3.client("rds-data", region_name="us-east-1")
    target = dict(resourceArn=output("stack1", "aurora_arn"),
                  secretArn=output("stack1", "rds_secret_arn"), database="myapp")
    for sql in (ROOT / "scripts/aurora_sql.sql").read_text().split(";"):
        if sql.strip():
            print(sql.strip())
            response = api.execute_statement(**target, sql=sql.strip(), formatRecordsAs="JSON")
            print(json.dumps(json.loads(response.get("formattedRecords") or "[]"), indent=2))
