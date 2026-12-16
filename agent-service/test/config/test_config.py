from app.core.config import settings

print(settings.app.name)

print(settings.model_dump_json(indent=2))