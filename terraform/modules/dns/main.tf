# 1. Look up your existing Route 53 Hosted Zone
data "aws_route53_zone" "primary" {
  name         = var.domain_name
  private_zone = false
}

# 2. Request a Free SSL Certificate for root + all subdomains (*.yourdomain.com)
resource "aws_acm_certificate" "cert" {
  domain_name               = var.domain_name
  subject_alternative_names = ["*.${var.domain_name}"]
  validation_method         = "DNS"

  lifecycle {
    create_before_destroy = true
  }
}

# 3. Create Route 53 DNS records to validate the SSL certificate
resource "aws_route53_record" "cert_validation" {
  for_each = {
    for dvo in aws_acm_certificate.cert.domain_validation_options : dvo.domain_name => {
      name   = dvo.resource_record_name
      record = dvo.resource_record_value
      type   = dvo.resource_record_type
    }
  }

  allow_overwrite = true
  name            = each.value.name
  records         = [each.value.record]
  ttl             = 60
  type            = each.value.type
  zone_id         = data.aws_route53_zone.primary.zone_id
}

resource "aws_acm_certificate_validation" "cert" {
  certificate_arn         = aws_acm_certificate.cert.arn
  validation_record_fqdns = [for record in aws_route53_record.cert_validation : record.fqdn]
}

# 4. Look up the Classic Load Balancers created by Kubernetes Services
data "aws_elb" "flask_elb" {
  name = split("-", var.flask_elb_hostname)[0]
}

data "aws_elb" "streamlit_elb" {
  name = split("-", var.streamlit_elb_hostname)[0]
}

# 5. Point your root domain (https://yourdomain.com) to Flask
resource "aws_route53_record" "flask_app" {
  zone_id = data.aws_route53_zone.primary.zone_id
  name    = var.domain_name
  type    = "A"

  alias {
    name                   = data.aws_elb.flask_elb.dns_name
    zone_id                = data.aws_elb.flask_elb.zone_id
    evaluate_target_health = true
  }
}

# 6. Point agent subdomain (https://yourdomain.com) to Streamlit
resource "aws_route53_record" "streamlit_app" {
  zone_id = data.aws_route53_zone.primary.zone_id
  name    = "agent.${var.domain_name}"
  type    = "A"

  alias {
    name                   = data.aws_elb.streamlit_elb.dns_name
    zone_id                = data.aws_elb.streamlit_elb.zone_id
    evaluate_target_health = true
  }
}
