import pytest
from fastapi.testclient import TestClient
@pytest.fixture
def client(tmp_path):
    import app.database as dbmod,app.main as main
    from app import services
    from sqlalchemy import create_engine
    from sqlalchemy.orm import sessionmaker
    engine=create_engine(f"sqlite:///{tmp_path/'test.db'}",connect_args={"check_same_thread":False})
    Session=sessionmaker(bind=engine,autoflush=False,autocommit=False)
    main.Base.metadata.create_all(engine)
    # Seed the isolated test database explicitly; app startup seeds the configured runtime DB.
    seed_db=Session()
    try: services.seed(seed_db)
    finally: seed_db.close()
    def override():
        db=Session()
        try: yield db
        finally: db.close()
    main.app.dependency_overrides[dbmod.get_db]=override
    with TestClient(main.app) as c: yield c
    main.app.dependency_overrides.clear()
    engine.dispose()
