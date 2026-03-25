run:
    uvicorn app.main:app --reload

test:
    pytest

install:
    pip install fastapi "uvicorn[standard]" pydantic-settings sentence-transformers numpy scikit-learn python-dotenv pytest httpx
