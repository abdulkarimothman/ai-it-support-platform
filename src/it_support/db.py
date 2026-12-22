from sqlalchemy import create_engine, event


def make_engine(url="sqlite:///techcorp.db"):
    engine = create_engine(url)

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(connection, _record):
        connection.execute("PRAGMA foreign_keys=ON")

    return engine
