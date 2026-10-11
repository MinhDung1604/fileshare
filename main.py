from fastapi import FastAPI, UploadFile
from pathlib import Path

app = FastAPI()


# @app.get("/")
# async def root():
#     return {"message": "Hello World"}

# @app.get("/numbers")
# async def get_numbers():
#     return [1, 2, 3, 4, 5]

# @app.get("/search")
# async def search(q: str | None = None):
#     return {"query_received": q}

# @app.get("/items/{item_id}")
# async def read_item(item_id: int):
#     return {"item_id": item_id, "name": "Laptop"}

INCOMING = Path("../astro")
INCOMING.mkdir(parents = True, exist_ok = True)

@app.post("/upload")
async def upload(file: UploadFile):
    name = Path(file.filename).name
    dest = INCOMING / name  
    size = 0
    with dest.open("wb") as f:
        while chunk := await file.read(1024*1024):
            f.write(chunk)
            size += len(chunk)
    return {"filename": name, "bytes": size}
         
