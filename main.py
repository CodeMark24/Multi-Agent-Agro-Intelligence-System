import os
import asyncio
from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, FileResponse
import uvicorn
from dotenv import load_dotenv
import httpx
import traceback

load_dotenv()

# Global HTTP client for proxying
proxy_client = httpx.AsyncClient(timeout=60.0)

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/api/health")
async def health():
    return {"status": "ok", "message": "AgroAgent Python Backend is healthy"}

@app.get("/")
async def read_root(request: Request):
    return await proxy_or_serve("", request)

# Proxy to Vite in development or serve static files in production
@app.api_route("/{path:path}", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS", "HEAD", "PATCH"])
async def proxy_or_serve(path: str, request: Request):
    try:
        # If it's an API route, let FastAPI handle it (though this catch-all is at the end)
        if path.startswith("api/"):
            return JSONResponse(status_code=404, content={"detail": "API route not found"})

        if os.getenv("NODE_ENV") != "production":
            # In development, we proxy to Vite (which we'll start on 5173)
            url = f"http://localhost:5173/{path}"
            try:
                # Forward the request to Vite with original headers
                # Filter out host and content-length to let httpx handle them
                req_headers = {k: v for k, v in request.headers.items() if k.lower() not in ["host", "content-length"]}
                
                # Get the body if it exists
                body = await request.body()
                
                # Forward the request
                res = await proxy_client.request(
                    method=request.method,
                    url=url,
                    params=dict(request.query_params),
                    headers=req_headers,
                    content=body if request.method not in ["GET", "HEAD"] else None
                )
                
                # Filter out response headers that might cause issues
                excluded_headers = ["content-encoding", "transfer-encoding", "content-length", "connection", "upgrade"]
                headers = {k: v for k, v in res.headers.items() if k.lower() not in excluded_headers}
                
                # Starlette Response doesn't support 101 Switching Protocols
                if res.status_code == 101:
                    return Response(content="WebSocket upgrade not supported through proxy", status_code=403)

                return Response(
                    content=res.content,
                    status_code=res.status_code,
                    headers=headers
                )
            except Exception as e:
                print(f"Proxy error for {path}: {e}")
                # Fallback to index.html for GET requests (SPA support)
                if request.method == "GET":
                    try:
                        res = await proxy_client.get("http://localhost:5173/index.html")
                        excluded_headers = ["content-encoding", "transfer-encoding", "content-length", "connection"]
                        headers = {k: v for k, v in res.headers.items() if k.lower() not in excluded_headers}
                        return Response(
                            content=res.content,
                            status_code=res.status_code,
                            headers=headers
                        )
                    except Exception as e2:
                        print(f"Fallback error: {e2}")
                        return Response(content="Vite server not reachable. Please wait...", status_code=503)
                return Response(content=f"Proxy error: {e}", status_code=502)
        else:
            # In production, serve from dist
            file_path = os.path.join("dist", path)
            if os.path.exists(file_path) and os.path.isfile(file_path):
                return FileResponse(file_path)
            
            index_path = os.path.join("dist", "index.html")
            if os.path.exists(index_path):
                return FileResponse(index_path)
            
            return Response(content="Production build not found. Run 'npm run build' first.", status_code=404)
    except Exception as e:
        print(f"CRITICAL PROXY ERROR: {e}")
        traceback.print_exc()
        return Response(content=f"Internal Server Error: {e}", status_code=500)

if __name__ == "__main__":
    # Start the server
    uvicorn.run(app, host="0.0.0.0", port=3000)
