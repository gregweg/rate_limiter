from fastapi import FastAPI
from rate_limiter.fastapi_middleware import RateLimitMiddleware

app = FastAPI()
app.add_middleware(
    RateLimitMiddleware,
    rate="5/s",
    algorithm="token_bucket",
    key_func=lambda req: req.headers.get("x-api-key") or req.client.host,
)

@app.get("/hello")
async def hello():
    return {"message": "Hello, world!"}
