"""Upload the provided PDF corpus and optionally wait for ingestion."""
from pathlib import Path
import argparse
import subprocess
import time
import boto3

ROOT = Path(__file__).resolve().parents[1]


def output(stack, name):
    return subprocess.check_output(
        ["terraform", f"-chdir={ROOT / stack}", "output", "-raw", name], text=True
    ).strip()


def upload():
    bucket = output("stack1", "s3_bucket_name")
    folder = ROOT / "scripts/spec-sheets"
    files = sorted(folder.rglob("*.pdf"))
    if not files:
        raise SystemExit("No PDFs found")
    s3 = boto3.client("s3", region_name="us-east-1")
    for path in files:
        key = "spec-sheets/" + path.relative_to(folder).as_posix()
        s3.upload_file(str(path), bucket, key, ExtraArgs={"ContentType": "application/pdf"})
        print("Uploaded", key)


def sync():
    agent = boto3.client("bedrock-agent", region_name="us-east-1")
    ids = dict(knowledgeBaseId=output("stack2", "bedrock_knowledge_base_id"),
               dataSourceId=output("stack2", "source_id"))
    job = agent.start_ingestion_job(**ids)["ingestionJob"]
    for _ in range(120):
        print(job["ingestionJobId"], job["status"], job.get("statistics", {}))
        if job["status"] == "COMPLETE" and not job["statistics"]["numberOfDocumentsFailed"]:
            return
        if job["status"] in ("FAILED", "STOPPED", "COMPLETE"):
            raise SystemExit(job.get("failureReasons") or "Document ingestion failed")
        time.sleep(10)
        job = agent.get_ingestion_job(**ids, ingestionJobId=job["ingestionJobId"])["ingestionJob"]
    raise SystemExit("Check the running ingestion job in Bedrock.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--sync", action="store_true")
    args = parser.parse_args()
    upload()
    if args.sync:
        sync()
