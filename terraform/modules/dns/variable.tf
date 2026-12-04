variable "domain_name" {
  type        = string
  description = "Your registered domain name (e.g., example.com)"
}

variable "flask_elb_hostname" {
  type        = string
  description = "External hostname of flask-app-service LoadBalancer"
}

variable "streamlit_elb_hostname" {
  type        = string
  description = "External hostname of streamlit-service LoadBalancer"
}
