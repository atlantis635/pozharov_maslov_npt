from concurrent import futures

import grpc

from incident_system.grpc_priority import priority_pb2, priority_pb2_grpc


class PriorityService(priority_pb2_grpc.PriorityServiceServicer):
    def CalculatePriority(self, request, context):
        score = request.equipment_criticality

        if request.impact == "degraded":
            score += 1
        elif request.impact == "stopped":
            score += 2

        if request.incident_category == "equipment_failure":
            score += 1
        elif request.incident_category == "safety_risk":
            score += 2

        if request.minutes_since_detection >= 60:
            score += 1

        if score >= 7:
            priority = "critical"
        elif score >= 5:
            priority = "high"
        elif score >= 3:
            priority = "medium"
        else:
            priority = "low"

        explanation = (
            f"Категория: {request.incident_category}; "
            f"критичность оборудования: {request.equipment_criticality}; "
            f"влияние: {request.impact}; "
            f"время с момента обнаружения: "
            f"{request.minutes_since_detection} мин.; "
            f"итоговый балл: {score}"
        )

        print(
            "Priority Service: рассчитан приоритет",
            priority,
        )

        return priority_pb2.PriorityResponse(
            priority=priority,
            explanation=explanation,
        )


def serve():
    server = grpc.server(
        futures.ThreadPoolExecutor(max_workers=10)
    )

    priority_pb2_grpc.add_PriorityServiceServicer_to_server(
        PriorityService(),
        server,
    )

    server.add_insecure_port("[::]:50051")
    server.start()

    print("Priority Service запущен на порту 50051")

    server.wait_for_termination()


if __name__ == "__main__":
    serve()
