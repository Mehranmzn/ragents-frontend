"""FastAPI server to serve the RAGents Vite frontend."""

from pathlib import Path
from typing import Optional

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse
import uvicorn

from . import FRONTEND_BUILD_DIR


def create_app(
    frontend_build_dir: Optional[Path] = None,
) -> FastAPI:
    """
    Create a FastAPI app that serves the Vite frontend.

    Args:
        frontend_build_dir: Path to the frontend build directory. If None, uses the bundled build.

    Returns:
        FastAPI application instance
    """
    app = FastAPI(
        title="RAGents Frontend",
        description="Frontend interface for RAG agents",
        version="0.1.0"
    )

    build_path = frontend_build_dir or FRONTEND_BUILD_DIR

    if not build_path.exists():
        raise RuntimeError(
            f"Frontend build not found at {build_path}. "
            "Make sure the frontend is built and included in the package. "
            "Run: cd ../ragents-frontend && npm install && npm run build"
        )

    # Health check endpoint
    @app.get("/api/health")
    async def health():
        return {
            "status": "ok",
            "frontend_build_path": str(build_path),
            "build_exists": build_path.exists()
        }

    # Mount static assets from Vite build
    assets_path = build_path / "assets"
    if assets_path.exists():
        app.mount("/assets", StaticFiles(directory=str(assets_path)), name="assets")

    # Serve the main index.html for the root
    @app.get("/")
    async def serve_root():
        """Serve the Vite index.html."""
        index_file = build_path / "index.html"
        if not index_file.exists():
            return HTMLResponse(
                content="""
                <html>
                    <head><title>RAGents Frontend</title></head>
                    <body>
                        <h1>RAGents Frontend</h1>
                        <p>Frontend build not found. Please build the frontend first.</p>
                        <p>Run: <code>cd ../ragents-frontend && npm install && npm run build</code></p>
                        <p>Build path: {}</p>
                    </body>
                </html>
                """.format(str(build_path)),
                status_code=404
            )
        return FileResponse(str(index_file))

    # Catch-all route to serve static files or fall back to index.html (for SPA routing)
    @app.get("/{full_path:path}")
    async def serve_frontend(full_path: str):
        """Serve static files or fall back to index.html for client-side routing."""
        file_path = build_path / full_path

        # If file exists, serve it
        if file_path.exists() and file_path.is_file():
            return FileResponse(str(file_path))

        # Otherwise, serve index.html for client-side routing (SPA)
        index_file = build_path / "index.html"
        if index_file.exists():
            return FileResponse(str(index_file))

        return HTMLResponse(content="Not Found", status_code=404)

    return app


def serve(
    host: str = "0.0.0.0",
    port: int = 3000,
    frontend_build_dir: Optional[Path] = None,
    reload: bool = False,
):
    """
    Start the frontend server.

    Args:
        host: Host to bind to
        port: Port to bind to
        frontend_build_dir: Custom frontend build directory path
        reload: Enable auto-reload for development
    """
    app = create_app(frontend_build_dir=frontend_build_dir)

    uvicorn.run(
        app,
        host=host,
        port=port,
        reload=reload,
    )


if __name__ == "__main__":
    serve()
