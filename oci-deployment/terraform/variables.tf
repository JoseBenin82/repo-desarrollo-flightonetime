# ============================================================================
# TERRAFORM VARIABLES - FLIGHTONTIME OCI
# ============================================================================

variable "tenancy_ocid" {
  description = "OCID del tenancy"
  type        = string
}

variable "user_ocid" {
  description = "OCID del usuario"
  type        = string
}

variable "fingerprint" {
  description = "Fingerprint de la API key"
  type        = string
}

variable "private_key_path" {
  description = "Ruta a la clave privada de la API key"
  type        = string
}

variable "compartment_ocid" {
  description = "OCID del compartment"
  type        = string
}

variable "region" {
  description = "Región de OCI"
  type        = string
  default     = "us-ashburn-1"
}

variable "vcn_cidr" {
  description = "CIDR block para VCN"
  type        = string
  default     = "10.0.0.0/16"
}

variable "public_subnet_cidr" {
  description = "CIDR block para subnet pública"
  type        = string
  default     = "10.0.1.0/24"
}

variable "private_subnet_cidr" {
  description = "CIDR block para subnet privada"
  type        = string
  default     = "10.0.2.0/24"
}

variable "db_admin_password" {
  description = "Contraseña del administrador de la base de datos"
  type        = string
  sensitive   = true
}

variable "ssh_public_key_path" {
  description = "Ruta a la clave pública SSH"
  type        = string
  default     = "~/.ssh/id_rsa.pub"
}
