from tortoise import Tortoise


async def init_db():
    await Tortoise.init(
        db_url='sqlite://db.sqlite3',
        modules={'models': [
            'Apps.user.model',
            'Apps.project.model',
            'Apps.file.model',
        ]}
    )

    await Tortoise.generate_schemas()
