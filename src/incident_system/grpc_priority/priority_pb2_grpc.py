"""Client and server classes corresponding to protobuf-defined services."""
import grpc
import warnings

from incident_system.grpc_priority import priority_pb2 as incident__system_dot_grpc__priority_dot_priority__pb2

GRPC_GENERATED_VERSION = '1.85.1'
GRPC_VERSION = grpc.__version__
_version_not_supported = False

try:
    from grpc._utilities import first_version_is_lower
    _version_not_supported = first_version_is_lower(GRPC_VERSION, GRPC_GENERATED_VERSION)
except ImportError:
    _version_not_supported = True

if _version_not_supported:
    raise RuntimeError(
        f'The grpc package installed is at version {GRPC_VERSION},'
        + ' but the generated code in incident_system/grpc_priority/priority_pb2_grpc.py depends on'
        + f' grpcio>={GRPC_GENERATED_VERSION}.'
        + f' Please upgrade your grpc module to grpcio>={GRPC_GENERATED_VERSION}'
        + f' or downgrade your generated code using grpcio-tools<={GRPC_VERSION}.'
    )


class PriorityServiceStub:
    """Missing associated documentation comment in .proto file."""

    def __init__(self, channel):
        """Constructor.

        Args:
            channel: A grpc.Channel.
        """
        self.CalculatePriority = channel.unary_unary(
                '/incident_priority.PriorityService/CalculatePriority',
                request_serializer=incident__system_dot_grpc__priority_dot_priority__pb2.PriorityRequest.SerializeToString,
                response_deserializer=incident__system_dot_grpc__priority_dot_priority__pb2.PriorityResponse.FromString,
                _registered_method=True)


class PriorityServiceServicer:
    """Missing associated documentation comment in .proto file."""

    def CalculatePriority(self, request, context):
        """Missing associated documentation comment in .proto file."""
        context.set_code(grpc.StatusCode.UNIMPLEMENTED)
        context.set_details('Method not implemented!')
        raise NotImplementedError('Method not implemented!')


def add_PriorityServiceServicer_to_server(servicer, server):
    rpc_method_handlers = {
            'CalculatePriority': grpc.unary_unary_rpc_method_handler(
                    servicer.CalculatePriority,
                    request_deserializer=incident__system_dot_grpc__priority_dot_priority__pb2.PriorityRequest.FromString,
                    response_serializer=incident__system_dot_grpc__priority_dot_priority__pb2.PriorityResponse.SerializeToString,
            ),
    }
    generic_handler = grpc.method_handlers_generic_handler(
            'incident_priority.PriorityService', rpc_method_handlers)
    server.add_generic_rpc_handlers((generic_handler,))
    server.add_registered_method_handlers('incident_priority.PriorityService', rpc_method_handlers)


class PriorityService:
    """Missing associated documentation comment in .proto file."""

    @staticmethod
    def CalculatePriority(request,
            target,
            options=(),
            channel_credentials=None,
            call_credentials=None,
            insecure=False,
            compression=None,
            wait_for_ready=None,
            timeout=None,
            metadata=None):
        return grpc.experimental.unary_unary(
            request,
            target,
            '/incident_priority.PriorityService/CalculatePriority',
            incident__system_dot_grpc__priority_dot_priority__pb2.PriorityRequest.SerializeToString,
            incident__system_dot_grpc__priority_dot_priority__pb2.PriorityResponse.FromString,
            options,
            channel_credentials,
            insecure,
            call_credentials,
            compression,
            wait_for_ready,
            timeout,
            metadata,
            _registered_method=True)
