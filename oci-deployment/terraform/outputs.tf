# ============================================================================
# TERRAFORM OUTPUTS - FLIGHTONTIME OCI
# ============================================================================

output "vcn_id" {
  description = "OCID de la VCN"
  value       = oci_core_vcn.flightontime_vcn.id
}

output "public_subnet_id" {
  description = "OCID de la subnet pública"
  value       = oci_core_subnet.public_subnet.id
}

output "private_subnet_id" {
  description = "OCID de la subnet privada"
  value       = oci_core_subnet.private_subnet.id
}

output "database_connection_string" {
  description = "Connection string de la base de datos"
  value       = oci_database_autonomous_database.flightontime_db.connection_strings[0].profiles[0].value
  sensitive   = true
}

output "load_balancer_ip" {
  description = "IP del Load Balancer"
  value       = oci_load_balancer_load_balancer.flightontime_lb.ip_address_details[0].ip_address
}
