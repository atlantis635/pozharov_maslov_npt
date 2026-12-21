import os

import grpc

from incident_system.grpc_priority import priority_pb2, priority_pb2_grpc


def calculate_priority(
    incident_category: str,
    equipment_criticality: int,
    impact: str,
    minutes_since_detection: int,
) -> tuple[str, str]:
    request = priority_pb2.PriorityRequest(
        incident_category=incident_category,
        equipment_criticality=equipment_criticality,
        impact=impact,
        minutes_since_detection=minutes_since_detection,
    )

    print("API Service: отправка запроса в Priority Service")

    address = os.getenv("GRPC_ADDRESS", "localhost:50051")
    with grpc.insecure_channel(address) as channel:
        stub = priority_pb2_grpc.PriorityServiceStub(channel)
        response = stub.CalculatePriority(request, timeout=5)

    print(
        "API Service: получен приоритет",
        response,
    )

    return response.priority, response.explanation
