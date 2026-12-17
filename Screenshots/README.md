# Deployment evidence

01–03 show the VPC, Aurora writer and five S3 documents. 04 shows the RDS-managed secret without its value. 05 and 06 show pgvector 0.8.1 and the knowledge base table. 07 shows the available knowledge base and S3 source with a last sync time. 08 shows the completed sync with five documents added, zero failures and all five indexed. 09 shows the console test using Nova 2 Lite. The Python app uses Nova Lite. Both tests returned 25,000 kg (55,115 lb) for the FL250.

The three function captures document bedrock_utils.py. The local filter test uses a dummy ID and rejects a prompt before retrieval. See evidence/chat.txt for the live application result.

The Terraform apply output and ingestion statistics are in evidence/terraform.txt and evidence/ingestion.json. 00 shows the saved Terraform deployment output.
