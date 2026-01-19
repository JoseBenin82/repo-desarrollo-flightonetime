# ============================================================================
# TERRAFORM MAIN - FLIGHTONTIME OCI
# ============================================================================
# Configuración principal de Terraform para OCI
# ============================================================================

terraform {
  required_version = ">= 1.0"
  
  required_providers {
    oci = {
      source  = "oracle/oci"
      version = "~> 5.0"
    }
  }
}

provider "oci" {
  tenancy_ocid     = var.tenancy_ocid
  user_ocid        = var.user_ocid
  fingerprint      = var.fingerprint
  private_key_path = var.private_key_path
  region           = var.region
}

# Data sources
data "oci_identity_availability_domains" "ads" {
  compartment_id = var.tenancy_ocid
}

data "oci_core_images" "ubuntu_images" {
  compartment_id           = var.compartment_ocid
  operating_system          = "Canonical Ubuntu"
  operating_system_version = "22.04"
  shape                    = "VM.Standard.E4.Flex"
  sort_by                  = "TIMECREATED"
  sort_order               = "DESC"
}

# VCN
resource "oci_core_vcn" "flightontime_vcn" {
  compartment_id = var.compartment_ocid
  cidr_blocks     = [var.vcn_cidr]
  display_name    = "flightontime-vcn"
  dns_label       = "flightontime"
}

# Internet Gateway
resource "oci_core_internet_gateway" "igw" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.flightontime_vcn.id
  display_name   = "flightontime-igw"
  enabled        = true
}

# NAT Gateway
resource "oci_core_nat_gateway" "nat_gateway" {
  compartment_id = var.compartment_ocid
  vcn_id         = oci_core_vcn.flightontime_vcn.id
  display_name   = "flightontime-nat"
}

# Subnets (ver sección completa en OCI_DEPLOYMENT_GUIDE.md)
# ... (configuración completa en el documento)

# Autonomous Database
resource "oci_database_autonomous_database" "flightontime_db" {
  compartment_id           = var.compartment_ocid
  db_name                 = "flightontime"
  display_name            = "FlightOnTime Database"
  admin_password          = var.db_admin_password
  db_workload             = "OLTP"
  is_free_tier            = true
  license_model           = "LICENSE_INCLUDED"
  cpu_core_count          = 1
  data_storage_size_in_tbs = 1
}
