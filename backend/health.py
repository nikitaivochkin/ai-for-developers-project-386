from generated.models import Health


def health() -> Health:
    return Health(status="ok")
