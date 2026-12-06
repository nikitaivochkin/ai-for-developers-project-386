import "@typespec/openapi";
import "@typespec/http";
import "@typespec/openapi3";

using TypeSpec.Http;

@service(#{ title: "Календарь звонков" })
namespace Calendar;

model NewMeetingType {
  @pattern("\\S") name: string;
  @pattern("\\S") description: string;

  @TypeSpec.OpenAPI.extension("x-python-type", "pydantic.StrictInt")
  @minValue(1)
  @maxValue(540)
  durationMinutes: int32;
}

model MeetingType {
  id: int32;
  ...NewMeetingType;
}

enum ProblemCode {
  bad_request,
  not_found,
  method_not_allowed,
  http_error,
  validation_failed,
  internal_error,
}
enum FieldErrorCode {
  required,
  invalid_text,
  invalid_duration,
  invalid_value,
}

model BodyFieldError {
  code: FieldErrorCode;
  detail: string;
  in: "body";
  pointer: string;
}

model QueryFieldError {
  code: FieldErrorCode;
  detail: string;
  in: "query";
  name: string;
}

model ProblemDetails<Status extends int32, Code extends ProblemCode> {
  type: string;
  title: string;
  status: Status;
  code: Code;
  detail?: string;
}

model Problem is ProblemDetails<int32, ProblemCode>;
model BadRequestProblem is ProblemDetails<400, ProblemCode.bad_request>;
model InternalProblem is ProblemDetails<500, ProblemCode.internal_error>;
model ValidationProblem is ProblemDetails<422, ProblemCode.validation_failed> {
  errors: (BodyFieldError | QueryFieldError)[];
}

@error
model ProblemResponse<Status, Body> {
  @statusCode status: Status;
  @header contentType: "application/problem+json";
  @body problem: Body;
}

@TypeSpec.OpenAPI.defaultResponse
model OtherError {
  @header contentType: "application/problem+json";
  @body problem: Problem;
}

@tag("meeting_types")
@route("/api/meeting-types")
@get
op listMeetingTypes():
  | MeetingType[]
  | ProblemResponse<500, InternalProblem>
  | OtherError;

@tag("meeting_types")
@route("/api/meeting-types")
@post
op createMeetingType(@body meetingType: NewMeetingType):
  | {
      @statusCode status: 201;
      @body result: MeetingType;
    }
  | ProblemResponse<400, BadRequestProblem>
  | ProblemResponse<422, ValidationProblem>
  | ProblemResponse<500, InternalProblem>
  | OtherError;

model Health {
  status: "ok";
}

@tag("health")
@route("/api/health")
@get
op health(): Health;
