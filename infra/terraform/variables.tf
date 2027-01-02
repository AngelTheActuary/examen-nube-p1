# Autor: OMEGA
# Fecha: 2026-12-15
# Proposito: variables de entrada de la infraestructura del examen

variable "proyecto" {
  type        = string
  description = "ID del proyecto de Google Cloud donde se crea todo"
}

variable "region" {
  type        = string
  description = "Region de Google Cloud para la subred y los recursos regionales"
  default     = "us-central1"
}

variable "zona" {
  type        = string
  description = "Zona de Google Cloud donde corre la maquina"
  default     = "us-central1-a"
}

variable "mi_ip_cidr" {
  type        = string
  description = "Tu IP publica en CIDR, exactamente una IP (/32)"

  validation {
    condition     = can(cidrhost(var.mi_ip_cidr, 0)) && endswith(var.mi_ip_cidr, "/32")
    error_message = "mi_ip_cidr debe ser un CIDR valido terminado en /32, por ejemplo 203.0.113.7/32."
  }
}

variable "correo_alertas" {
  type        = string
  description = "Correo que recibe las alertas de Cloud Monitoring"

  validation {
    condition     = strcontains(var.correo_alertas, "@")
    error_message = "correo_alertas debe ser un correo valido, con arroba, por ejemplo alertas@ejemplo.com."
  }
}

variable "puertos" {
  type        = map(number)
  description = "Puertos TCP abiertos solo para mi_ip_cidr, por nombre de servicio"
  default = {
    web = 8080
  }
}

variable "alertas_activas" {
  type        = bool
  description = "Interruptor que enciende o apaga las dos politicas de alerta"
  default     = true
}
