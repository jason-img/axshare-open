from tortoise import Tortoise


async def init():
    await Tortoise.init(
        db_url='sqlite://db.sqlite3',
        modules={'models': [
            'App.user.model',
            'App.project.model',
            'App.file.model',
        ]}
    )

    await Tortoise.generate_schemas()
