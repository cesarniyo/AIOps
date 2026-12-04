output "acm_certificate_arn" {
  description = "ARN of the validated ACM SSL certificate"
  value       = aws_acm_certificate_validation.cert.certificate_arn
}

output "flask_custom_url" {
  value = "https://${aws_route53_record.flask_app.fqdn}"
}

output "streamlit_custom_url" {
  value = "https://${aws_route53_record.streamlit_app.fqdn}"
}
