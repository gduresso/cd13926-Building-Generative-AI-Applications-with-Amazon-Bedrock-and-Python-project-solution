output "arn" {
  description = "Arn of the knowledgebase"
  value       = aws_bedrockagent_knowledge_base.main.arn
}

output "id" {
  description = "ID of the knowledgebase"
  value       = aws_bedrockagent_knowledge_base.main.id
}
output "source_id" { value = aws_bedrockagent_data_source.s3_bedrock_bucket.data_source_id }
