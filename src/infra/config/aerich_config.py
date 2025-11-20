import os


TORTOISE_ORM = {
	"connections": {"default": os.getenv("DB_URI")},
	"apps": {
		"models": {
			"models": ["src.infra.models", "aerich.models"],
			"default_connection": "default",
		},
	},
}
