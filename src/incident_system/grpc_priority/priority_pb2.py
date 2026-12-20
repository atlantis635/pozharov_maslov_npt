# -*- coding: utf-8 -*-
"""Generated protocol buffer code."""
from google.protobuf import descriptor as _descriptor
from google.protobuf import descriptor_pool as _descriptor_pool
from google.protobuf import runtime_version as _runtime_version
from google.protobuf import symbol_database as _symbol_database
from google.protobuf.internal import builder as _builder
_runtime_version.ValidateProtobufRuntimeVersion(
    _runtime_version.Domain.PUBLIC,
    7,
    35,
    1,
    '',
    'incident_system/grpc_priority/priority.proto'
)

_sym_db = _symbol_database.Default()




DESCRIPTOR = _descriptor_pool.Default().AddSerializedFile(b'\n,incident_system/grpc_priority/priority.proto\x12\x11incident_priority\"|\n\x0fPriorityRequest\x12\x19\n\x11incident_category\x18\x01 \x01(\t\x12\x1d\n\x15\x65quipment_criticality\x18\x02 \x01(\x05\x12\x0e\n\x06impact\x18\x03 \x01(\t\x12\x1f\n\x17minutes_since_detection\x18\x04 \x01(\x05\"9\n\x10PriorityResponse\x12\x10\n\x08priority\x18\x01 \x01(\t\x12\x13\n\x0b\x65xplanation\x18\x02 \x01(\t2o\n\x0fPriorityService\x12\\\n\x11\x43\x61lculatePriority\x12\".incident_priority.PriorityRequest\x1a#.incident_priority.PriorityResponseb\x06proto3')

_globals = globals()
_builder.BuildMessageAndEnumDescriptors(DESCRIPTOR, _globals)
_builder.BuildTopDescriptorsAndMessages(DESCRIPTOR, 'incident_system.grpc_priority.priority_pb2', _globals)
if not _descriptor._USE_C_DESCRIPTORS:
  DESCRIPTOR._loaded_options = None
  _globals['_PRIORITYREQUEST']._serialized_start=67
  _globals['_PRIORITYREQUEST']._serialized_end=191
  _globals['_PRIORITYRESPONSE']._serialized_start=193
  _globals['_PRIORITYRESPONSE']._serialized_end=250
  _globals['_PRIORITYSERVICE']._serialized_start=252
  _globals['_PRIORITYSERVICE']._serialized_end=363
