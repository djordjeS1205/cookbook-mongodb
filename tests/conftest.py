import os
os.environ["MONGO_DB_NAME"] = "cookbook_test"

import pytest
from fastapi.testclient import TestClient
from api import app
from db import recipes_collection, MONGO_DB_NAME

@pytest.fixture(autouse=True)
def clean_database():
    assert MONGO_DB_NAME.endswith("_test"), "Test nikad na pravu bazu, samo testna!!!"
    recipes_collection.delete_many({})
    yield
    recipes_collection.delete_many({})

@pytest.fixture
def client():
    return TestClient(app)