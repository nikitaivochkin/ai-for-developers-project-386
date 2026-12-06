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

model Problem {
  type: string;
  title: string;
  status: int32;
  code: ProblemCode;
  detail?: string;
}

model ValidationProblem extends Problem {
  errors: (BodyFieldError | QueryFieldError)[];
}

@error
model ProblemResponse<Status, Body> {
  @statusCode status: Status;
  @header contentType: "application/problem+json";
  @body problem: Body;
}

@tag("meeting_types")
@route("/api/meeting-types")
@get
op listMeetingTypes(): MeetingType[] | ProblemResponse<500, Problem>;

@tag("meeting_types")
@route("/api/meeting-types")
@post
op createMeetingType(@body meetingType: NewMeetingType):
  | {
      @statusCode status: 201;
      @body result: MeetingType;
    }
  | ProblemResponse<422, ValidationProblem>
  | ProblemResponse<500, Problem>;

model Health {
  status: "ok";
}

@tag("health")
@route("/api/health")
@get
op health(): Health;
