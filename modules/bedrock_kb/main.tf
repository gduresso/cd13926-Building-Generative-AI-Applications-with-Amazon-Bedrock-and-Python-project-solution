

resource "aws_iam_role" "bedrock_kb_role" {
  name = "${var.knowledge_base_name}-role"

  assume_role_policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      {
        Action = "sts:AssumeRole"
        Effect = "Allow"
        Condition = {
          StringEquals = { "aws:SourceAccount" = data.aws_caller_identity.current.account_id }
          ArnLike      = { "aws:SourceArn" = "arn:aws:bedrock:us-east-1:${data.aws_caller_identity.current.account_id}:knowledge-base/*" }
        }
        Principal = {
          Service = "bedrock.amazonaws.com"
        }
      }
    ]
  })
}

locals {
  model = "arn:aws:bedrock:us-east-1::foundation-model/amazon.titan-embed-text-v2:0"
}
resource "aws_iam_role_policy" "access" {
  role = aws_iam_role.bedrock_kb_role.id
  policy = jsonencode({
    Version = "2012-10-17"
    Statement = [
      { Effect = "Allow", Action = ["bedrock:InvokeModel"], Resource = local.model },
      { Effect = "Allow", Action = ["s3:ListBucket"], Resource = var.s3_bucket_arn },
      { Effect = "Allow", Action = ["s3:GetObject"], Resource = "${var.s3_bucket_arn}/spec-sheets/*" },
      { Effect = "Allow", Action = ["rds:DescribeDBClusters", "rds-data:ExecuteStatement", "rds-data:BatchExecuteStatement"], Resource = var.aurora_arn },
      { Effect = "Allow", Action = ["secretsmanager:GetSecretValue", "secretsmanager:DescribeSecret"], Resource = var.aurora_secret_arn }
  ] })
}
resource "time_sleep" "wait_10_seconds" {
  depends_on = [aws_iam_role_policy.access]

  create_duration = "10s"
}

resource "aws_bedrockagent_knowledge_base" "main" {
  name     = var.knowledge_base_name
  role_arn = aws_iam_role.bedrock_kb_role.arn
  knowledge_base_configuration {
    vector_knowledge_base_configuration {
      embedding_model_arn = local.model
    }
    type = "VECTOR"
  }
  storage_configuration {
    type = "RDS"
    rds_configuration {
      credentials_secret_arn = var.aurora_secret_arn
      database_name          = var.aurora_db_name
      resource_arn           = var.aurora_arn
      table_name             = var.aurora_table_name
      field_mapping {
        primary_key_field = var.aurora_primary_key_field
        vector_field      = var.aurora_verctor_field
        text_field        = var.aurora_text_field
        metadata_field    = var.aurora_metadata_field
      }

    }
  }
  depends_on = [time_sleep.wait_10_seconds]
}

data "aws_caller_identity" "current" {}

locals {
  bucket_name = "bedrock-kb-${data.aws_caller_identity.current.account_id}"
}

resource "aws_bedrockagent_data_source" "s3_bedrock_bucket" {
  knowledge_base_id = aws_bedrockagent_knowledge_base.main.id
  name              = "s3_bedrock_bucket"
  data_source_configuration {
    type = "S3"
    s3_configuration {
      bucket_arn         = var.s3_bucket_arn
      inclusion_prefixes = ["spec-sheets/"]
    }
  }
  depends_on = [aws_bedrockagent_knowledge_base.main]
}
