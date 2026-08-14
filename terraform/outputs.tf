output "vpc_id" {
  description = "ID de la VPC principal"
  value       = aws_vpc.c2m_vpc.id
}

output "bogota_local_zone_subnet_id" {
  description = "ID de la subred en AWS Local Zone Bogotá (<10ms latencia)"
  value       = aws_subnet.local_zone_bogota.id
}

output "bogota_edge_node_public_ip" {
  description = "IP pública del nodo de cómputo en Bogotá"
  value       = aws_instance.bogota_edge_node.public_ip
}

output "target_latency_objective" {
  description = "Métrica objetivo de latencia computacional"
  value       = "<10 ms"
}
