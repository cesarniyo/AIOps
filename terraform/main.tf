# MAINTAINER Cesar NIYO "email@gmail.com"

# -----------------------------------------------------------
# Role Creation
# -----------------------------------------------------------
module "iam" {
  source      = "./modules/iam"
  name_prefix = local.name_prefix
}

# -----------------------------------------------------------
# Network
# -----------------------------------------------------------
module "network" {
  source                    = "./modules/network"
  my_home_ip_cidr           = var.my_home_ip_cidr
  bastion_public_key_string = var.bastion_public_key_string
}


# -----------------------------------------------------------
# ECR Repository
# -----------------------------------------------------------
module "ecr" {
  source          = "./modules/ecr"
  repository_name = "${local.name_prefix}-flask-books-app"
}

# -----------------------------------------------------------
# DB Creation: RDS
# -----------------------------------------------------------
module "rds" {
  source             = "./modules/rds"
  db_password        = "12345678"
  subnet_ids         = module.network.subnet_id_private
  aws_security_group = module.network.aws_security_group
}

# -----------------------------------------------------------
# EKS Cluster
# -----------------------------------------------------------
module "eks" {
  source           = "./modules/eks"
  cluster_name     = "${local.name_prefix}-eks"
  cluster_role_arn = module.iam.eks_cluster_role_arn
  node_role_arn    = module.iam.eks_node_role_arn
  subnet_ids       = module.network.subnet_id_private
}



# # -----------------------------------------------------------
# # Custom Domain & SSL (Route 53 + ACM) : Update the manifest with domain and Certificate
# # -----------------------------------------------------------
# module "dns" {
#   source                 = "./modules/dns"
#   domain_name            = "dealstands.com"
#   flask_elb_hostname     = "a000fdaa19b9444d487e2a29216b3182-1251217371.us-east-2.elb.amazonaws.com" # known after eks deployed
#   streamlit_elb_hostname = "abde38710ab414cb4abfef265d2e31c5-60365921.us-east-2.elb.amazonaws.com"   # known after eks deployed
# }

# output "acm_certificate_arn" {
#   value = module.dns.acm_certificate_arn
# }
