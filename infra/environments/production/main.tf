# Production root: the GitHub OIDC provider and plan-only role (INFRA-001), the
# VPC network layout (INFRA-002 stage 1), the NAT instance (stage 2), the data
# plane (stage 3) and compute, API, guest-demo CDN and Cognito (stage 4), per
# ADR-017, and the production database (INFRA-003, ADR-020: RDS for
# PostgreSQL db.t4g.micro). The ADR-005 database gate condition is met by
# ADR-020. Not applied.

terraform {
  required_version = ">= 1.16.5, < 2.0.0"

  required_providers {
    aws = {
      source  = "hashicorp/aws"
      version = ">= 6.68.0, < 7.0.0"
    }
  }

  # Partial configuration. Supply values with
  #   terraform init -backend-config=backend.hcl
  # using backend.example.hcl as the template. S3 native locking
  # (use_lockfile) is set there; DynamoDB locking is deprecated.
  backend "s3" {}
}

variable "region" {
  description = "AWS Region. No default: the Region is an open decision."
  type        = string
}

variable "aws_account_id" {
  description = "AWS account ID that this root may act on."
  type        = string

  validation {
    condition     = can(regex("^[0-9]{12}$", var.aws_account_id))
    error_message = "aws_account_id must be 12 digits."
  }
}

variable "project" {
  description = "Project slug."
  type        = string
  default     = "ai-qa-copilot"
}

variable "github_repository" {
  description = "GitHub repository allowed to assume the plan role."
  type        = string
  default     = "AdderlyMH/ai-qa-copilot"
}

variable "github_plan_environment" {
  description = "GitHub environment whose jobs may assume the plan role."
  type        = string
}

variable "state_bucket_name" {
  description = "State bucket created by infra/bootstrap; must match backend.hcl."
  type        = string
}

variable "state_key" {
  description = "State object key; must match backend.hcl."
  type        = string
  default     = "production/terraform.tfstate"
}

variable "vpc_cidr" {
  description = "IPv4 CIDR of the production VPC (example 10.20.0.0/16)."
  type        = string
}

variable "compute_availability_zone" {
  description = "Availability Zone name for the compute subnets (example us-east-1a)."
  type        = string
}

variable "egress_subnet_cidr" {
  description = "IPv4 CIDR of the egress-compute subnet (example 10.20.0.0/24)."
  type        = string
}

variable "parser_subnet_cidr" {
  description = "IPv4 CIDR of the parser subnet (example 10.20.1.0/24)."
  type        = string
}

variable "public_subnet_cidr" {
  description = "IPv4 CIDR of the public subnet for the NAT instance (example 10.20.2.0/24)."
  type        = string
}

variable "image_uris" {
  description = "Container image URI per Lambda function class (api, parser, general, executor); images must exist in ECR before apply."
  type        = map(string)
}

variable "cognito_owner_subject" {
  description = "Cognito sub of the single owner user (not a secret); see the runbook in docs/INFRASTRUCTURE.md."
  type        = string
}

variable "model_provider" {
  description = "Model provider for the general worker (openai or anthropic)."
  type        = string
  default     = "openai"
}

# Owner app (INFRA-010 stage 2, ADR-022). No defaults; set in the private
# production.tfvars. The compute_api module validates each value.
variable "web_origins" {
  description = "Exact HTTPS origins of the owner web app for the HTTP API CORS configuration."
  type        = list(string)
}

variable "cognito_domain_prefix" {
  description = "Prefix of the Cognito prefix domain for managed login."
  type        = string
}

variable "cognito_callback_urls" {
  description = "Exact HTTPS callback URLs of the owner web app (authorization code flow)."
  type        = list(string)
}

variable "cognito_logout_urls" {
  description = "Exact HTTPS sign-out URLs of the owner web app."
  type        = list(string)
}

variable "parser_database_url_enabled" {
  description = "Give the parser its DATABASE_URL from the parser-database-url secret (ADR-018 fallback; the value lands in Terraform state). Set true only after create_parser_user has written the secret; false leaves the parser without a database URL (it fails closed)."
  type        = bool
  default     = false
  nullable    = false
}

variable "demo_cdn_enabled" {
  description = "Create the guest-demo CloudFront distribution. Set false in production.tfvars while CloudFront is unavailable to the account; the guest page then has no HTTPS host."
  type        = bool
  default     = true
  nullable    = false
}

variable "executor_enabled" {
  description = "Enable the executor trigger; keep false until SG-08 executor egress control exists (INFRA-004)."
  type        = bool
  default     = false
}

variable "database_availability_zones" {
  description = "Two distinct Availability Zones for the database subnets (ADR-020), for example [\"us-east-1a\", \"us-east-1b\"]."
  type        = list(string)
}

variable "database_subnet_cidrs" {
  description = "IPv4 CIDRs of the two database subnets, for example [\"10.20.10.0/24\", \"10.20.11.0/24\"]."
  type        = list(string)
}

variable "database_engine_version" {
  description = "PostgreSQL 17 minor version, 17.10 or later (ADR-020)."
  type        = string
  default     = "17.10"
}

variable "database_backup_retention_period" {
  description = "Automated backup retention in days (1 to 35)."
  type        = number
  default     = 7
}

variable "database_freeable_memory_alarm_threshold_mib" {
  description = "FreeableMemory alarm threshold in MiB. No default: ADR-020 keeps the threshold OPEN, so the owner sets it in production.tfvars from the measured readings (INFRA-008). Every plan of this root needs it."
  type        = number
}

# HARD-003 alarms. alarm_email has no default: it is the owner's private
# address and lives only in production.tfvars. Every plan of this root needs it.
variable "alarm_email" {
  description = "Email address subscribed to the HARD-003 alarm topic (private; production.tfvars only)."
  type        = string
  sensitive   = true

  validation {
    condition     = length(trimspace(var.alarm_email)) > 0 && strcontains(var.alarm_email, "@")
    error_message = "alarm_email must be a non-empty email address."
  }
}

variable "api_errors_alarm_threshold" {
  description = "API function Lambda Errors in one 5-minute period that fire the alarm (default 1: any error)."
  type        = number
  default     = 1
}

variable "api_throttles_alarm_threshold" {
  description = "API function Lambda Throttles in one 5-minute period that fire the alarm (default 1: any throttle)."
  type        = number
  default     = 1
}

variable "http_api_4xx_alarm_threshold" {
  description = "HTTP API 4xx responses in one 5-minute period that fire the alarm (default 10). HTTP APIs have no throttle metric; throttled 429s count in 4xx, as do 401, 403, 404 and 413."
  type        = number
  default     = 10
}

variable "migration_enabled" {
  description = "Create the one-shot migration runner function (INFRA-012). Keep false except while running migrations; the ECR repository exists either way."
  type        = bool
  default     = false
}

variable "migration_image_uri" {
  description = "migrate image by digest (<migrate repository URL>@sha256:<digest>); required when migration_enabled is true."
  type        = string
  default     = null
}

variable "nat_replacement_generation" {
  description = "Change to replace the NAT instance with the current AL2023 AMI (monthly runbook in docs/INFRASTRUCTURE.md)."
  type        = string
}

module "naming" {
  source      = "../../modules/naming"
  project     = var.project
  environment = "production"
}

provider "aws" {
  region              = var.region
  allowed_account_ids = [var.aws_account_id]

  default_tags {
    tags = module.naming.tags
  }
}

module "github_oidc_plan_role" {
  source             = "../../modules/github_oidc_plan_role"
  name_prefix        = module.naming.name_prefix
  github_repository  = var.github_repository
  github_environment = var.github_plan_environment
  state_bucket_name  = var.state_bucket_name
  state_key          = var.state_key
}

module "network" {
  source                      = "../../modules/network"
  name_prefix                 = module.naming.name_prefix
  vpc_cidr                    = var.vpc_cidr
  compute_availability_zone   = var.compute_availability_zone
  egress_subnet_cidr          = var.egress_subnet_cidr
  parser_subnet_cidr          = var.parser_subnet_cidr
  public_subnet_cidr          = var.public_subnet_cidr
  database_availability_zones = var.database_availability_zones
  database_subnet_cidrs       = var.database_subnet_cidrs
}

module "database" {
  source                    = "../../modules/database"
  name_prefix               = module.naming.name_prefix
  subnet_ids                = module.network.database_subnet_ids
  security_group_id         = module.network.database_security_group_id
  subnet_availability_zones = module.network.database_availability_zones
  availability_zone         = var.compute_availability_zone
  engine_version            = var.database_engine_version
  backup_retention_period   = var.database_backup_retention_period

  freeable_memory_alarm_threshold_mib = var.database_freeable_memory_alarm_threshold_mib
  alarm_topic_arn                     = module.alarm_notifications.topic_arn
}

module "alarm_notifications" {
  source      = "../../modules/alarm_notifications"
  name_prefix = module.naming.name_prefix
  alarm_email = var.alarm_email
}

module "nat_instance" {
  source                           = "../../modules/nat_instance"
  name_prefix                      = module.naming.name_prefix
  vpc_id                           = module.network.vpc_id
  public_subnet_id                 = module.network.public_subnet_id
  egress_route_table_id            = module.network.egress_route_table_id
  egress_subnet_cidr               = module.network.egress_subnet_cidr
  egress_compute_security_group_id = module.network.egress_compute_security_group_id
  replacement_generation           = var.nat_replacement_generation
}

module "data_plane" {
  source      = "../../modules/data_plane"
  name_prefix = module.naming.name_prefix
  # null while demo_cdn_enabled is false: a known value, so the demo bucket
  # policy is fully known at plan time and has no CloudFront statement.
  demo_cloudfront_distribution_arn = var.demo_cdn_enabled ? module.compute_api.demo_distribution_arn : null
  # Keeps the deployed image and rollback target inside the retained set (HARD-005 a).
  ecr_images_to_keep = 10
}

module "migration" {
  source                  = "../../modules/migration"
  name_prefix             = module.naming.name_prefix
  migration_enabled       = var.migration_enabled
  image_uri               = var.migration_image_uri
  subnet_id               = module.network.egress_subnet_id
  security_group_id       = module.network.egress_compute_security_group_id
  db_host                 = module.database.endpoint_address
  db_port                 = module.database.port
  db_name                 = module.database.database_name
  master_secret_arn       = module.database.master_user_secret_arn
  database_url_secret_arn = module.data_plane.application_secret_arns.database_url

  parser_database_url_secret_arn = module.data_plane.parser_database_url_secret_arn
}

module "compute_api" {
  source                           = "../../modules/compute_api"
  name_prefix                      = module.naming.name_prefix
  image_uris                       = var.image_uris
  egress_subnet_id                 = module.network.egress_subnet_id
  parser_subnet_id                 = module.network.parser_subnet_id
  egress_compute_security_group_id = module.network.egress_compute_security_group_id
  parser_security_group_id         = module.network.parser_security_group_id
  role_arns                        = module.data_plane.function_role_arns
  log_group_names                  = module.data_plane.log_group_names
  queue_arns                       = module.data_plane.queue_arns
  queue_urls                       = module.data_plane.queue_urls
  ecr_repositories                 = module.data_plane.ecr_repositories
  application_secret_arns          = module.data_plane.application_secret_arns
  data_bucket_name                 = module.data_plane.data_bucket_name
  demo_bucket_regional_domain_name = module.data_plane.demo_bucket_regional_domain_name
  cognito_owner_subject            = var.cognito_owner_subject
  model_provider                   = var.model_provider
  executor_enabled                 = var.executor_enabled
  demo_cdn_enabled                 = var.demo_cdn_enabled
  parser_database_url_enabled      = var.parser_database_url_enabled
  parser_database_url_secret_arn   = module.data_plane.parser_database_url_secret_arn
  web_origins                      = var.web_origins
  cognito_domain_prefix            = var.cognito_domain_prefix
  cognito_callback_urls            = var.cognito_callback_urls
  cognito_logout_urls              = var.cognito_logout_urls

  alarm_topic_arn               = module.alarm_notifications.topic_arn
  api_errors_alarm_threshold    = var.api_errors_alarm_threshold
  api_throttles_alarm_threshold = var.api_throttles_alarm_threshold
  http_api_4xx_alarm_threshold  = var.http_api_4xx_alarm_threshold
}

output "http_api_endpoint" {
  description = "Default HTTP API endpoint."
  value       = module.compute_api.http_api_endpoint
}

output "demo_distribution_domain_name" {
  description = "Default CloudFront domain of the guest demo."
  value       = module.compute_api.demo_distribution_domain_name
}

output "cognito_user_pool_id" {
  description = "Owner user pool ID."
  value       = module.compute_api.cognito_user_pool_id
}

output "cognito_client_id" {
  description = "Public app client ID for the owner web app build (not a secret)."
  value       = module.compute_api.cognito_client_id
}

output "cognito_domain_base_url" {
  description = "Cognito prefix-domain base address for the owner web app build (not a secret)."
  value       = module.compute_api.cognito_domain_base_url
}

output "data_plane_ecr_repository_urls" {
  description = "ECR repository URL per Lambda function class."
  value       = module.data_plane.ecr_repository_urls
}

output "nat_public_ip" {
  description = "Elastic IP used for all egress through the NAT instance."
  value       = module.nat_instance.nat_public_ip
}

output "vpc_id" {
  description = "Production VPC ID."
  value       = module.network.vpc_id
}

output "database_instance_identifier" {
  description = "RDS DB instance identifier."
  value       = module.database.instance_identifier
}

output "database_endpoint_address" {
  description = "RDS endpoint address (no credentials)."
  value       = module.database.endpoint_address
}

output "database_port" {
  description = "PostgreSQL port."
  value       = module.database.port
}

output "database_resource_id" {
  description = "DbiResourceId for the rds-db:connect ARN (ADR-020)."
  value       = module.database.resource_id
}

output "database_master_user_secret_arn" {
  description = "ARN of the RDS-managed master user secret (never the value)."
  value       = module.database.master_user_secret_arn
}

output "migration_ecr_repository_url" {
  description = "Push target for the migrate image (INFRA-012)."
  value       = module.migration.ecr_repository_url
}

output "migration_function_name" {
  description = "Migration runner function name, or null while migration_enabled is false."
  value       = module.migration.function_name
}

output "database_security_group_id" {
  description = "Database security group ID."
  value       = module.database.security_group_id
}

output "github_plan_role_arn" {
  description = "Role ARN for a future plan-only GitHub Actions job."
  value       = module.github_oidc_plan_role.plan_role_arn
}
