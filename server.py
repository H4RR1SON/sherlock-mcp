"""
Sherlock MCP Server - FastMCP Implementation

A Model Context Protocol server for searching infostealer logs via the Covertlabs API.
Uses PAT (Personal Access Token) pass-through authentication.
"""

from __future__ import annotations

import json
import os
from contextvars import ContextVar
from typing import Any

import httpx
from fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.middleware import Middleware
from starlette.middleware.cors import CORSMiddleware
from starlette.requests import Request
from starlette.responses import JSONResponse
from starlette.routing import Mount, Route

# =============================================================================
# Configuration
# =============================================================================

API_URL = os.getenv("COVERTLABS_API_URL", "https://api.covertlabs.io")
PORT = int(os.getenv("PORT", "8080"))
HOST = os.getenv("HOST", "0.0.0.0")
CORS_ORIGINS = os.getenv("CORS_ORIGINS", "*").split(",")
LOG_REQUESTS = os.getenv("LOG_REQUESTS", "false").lower() == "true"

# =============================================================================
# Request Context (thread-local token storage)
# =============================================================================

request_token: ContextVar[str | None] = ContextVar("request_token", default=None)


def get_token() -> str | None:
    """Get the current request's bearer token."""
    return request_token.get()


# =============================================================================
# API Client
# =============================================================================


def build_query_params(params: dict[str, Any]) -> dict[str, str]:
    """Build query parameters, filtering out None values."""
    result = {}
    for key, value in params.items():
        if value is None:
            continue
        if isinstance(value, list):
            if value:
                result[key] = ",".join(str(v) for v in value)
        elif isinstance(value, bool):
            result[key] = str(value).lower()
        else:
            result[key] = str(value)
    return result


async def api_get(path: str, params: dict[str, Any]) -> dict[str, Any]:
    """Make an authenticated GET request to the Covertlabs API."""
    token = get_token()

    if not token:
        return {
            "ok": False,
            "status": 401,
            "error": "Missing Authorization header",
            "detail": "Provide a Bearer token in the Authorization header",
        }

    url = f"{API_URL}{path}"
    query = build_query_params(params)

    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(
                url,
                params=query,
                headers={"Authorization": f"Bearer {token}"},
                timeout=60.0,
            )

            content_type = response.headers.get("content-type", "")
            if "application/json" in content_type:
                data = response.json()
            else:
                data = {"text": response.text}

            if not response.is_success:
                if LOG_REQUESTS:
                    print(f"[sherlock-mcp] Upstream error {response.status_code} for {path}")
                return {
                    "ok": False,
                    "status": response.status_code,
                    "error": data.get("text", "Request failed") if isinstance(data, dict) else "Request failed",
                    "detail": data,
                }

            return {"ok": True, "status": response.status_code, "data": data}

        except httpx.TimeoutException:
            return {"ok": False, "status": 504, "error": "Request timed out"}
        except httpx.RequestError as e:
            return {"ok": False, "status": 502, "error": f"Request failed: {e}"}


def summarize_search_response(label: str, data: dict[str, Any] | None) -> str:
    """Create a human-readable summary of search results."""
    if not data:
        return f"{label}: received response."

    total = data.get("total")
    returned = data.get("returned")

    if isinstance(total, int) and isinstance(returned, int):
        return f"{label}: returned {returned} of {total} results."

    return f"{label}: returned results."


# =============================================================================
# FastMCP Server
# =============================================================================

mcp = FastMCP(
    name="sherlock-mcp",
    stateless_http=True,  # Enable stateless mode for load balancing / serverless
    instructions="""Sherlock MCP provides access to Covertlabs infostealer log database.

Use the search tools to find victims by email, domain, IP, username, password, country, or stealer type.
Once you find victims, use get_victim_profile, get_victim_credentials, get_victim_cookies, 
and get_victim_history to retrieve detailed information.

All searches return paginated results. Use the cursor parameter for pagination.""",
)


# =============================================================================
# Search Tools
# =============================================================================


@mcp.tool()
async def search_by_email(
    email: str,
    exact: bool = False,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by email address or username.

    Args:
        email: Email address to search for
        exact: If True, only return exact matches
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not email.strip():
        return "Email is required."

    result = await api_get("/api/search/email", {
        "q": email.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
        "exact": exact,
    })

    if not result["ok"]:
        return f"Email search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Email search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_by_domain(
    domain: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by domain.

    Args:
        domain: Domain to search for (e.g., 'example.com')
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not domain.strip():
        return "Domain is required."

    result = await api_get("/api/search/domain", {
        "q": domain.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"Domain search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Domain search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_by_ip(
    ip_address: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by IP address.

    Args:
        ip_address: IP address to search for
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not ip_address.strip():
        return "IP address is required."

    result = await api_get("/api/search/ip", {
        "q": ip_address.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"IP search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("IP search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_by_username(
    username: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by username or login.

    Args:
        username: Username to search for
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not username.strip():
        return "Username is required."

    result = await api_get("/api/search/username", {
        "q": username.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"Username search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Username search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_by_password(
    password: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by password (sensitive).

    Args:
        password: Password to search for
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not password.strip():
        return "Password is required."

    result = await api_get("/api/search/password", {
        "q": password.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"Password search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Password search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_text(
    query: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Broad text search across indexed fields.

    Args:
        query: Text to search for
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not query.strip():
        return "Query text is required."

    result = await api_get("/api/search/text", {
        "q": query.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"Text search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Text search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_by_country(
    country_code: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by country code.

    Args:
        country_code: ISO country code (e.g., 'US', 'GB', 'AU')
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not country_code.strip():
        return "Country code is required."

    result = await api_get("/api/search/country", {
        "q": country_code.strip().upper(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"Country search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Country search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def search_by_stealer(
    stealer_type: str,
    limit: int = 20,
    cursor: str | None = None,
) -> str:
    """Search for victims by stealer family.

    Args:
        stealer_type: Stealer family name (e.g., 'LummaC2', 'RedLine', 'Raccoon')
        limit: Maximum number of results (1-100)
        cursor: Pagination cursor from previous response
    """
    if not stealer_type.strip():
        return "Stealer type is required."

    result = await api_get("/api/search/stealer", {
        "q": stealer_type.strip(),
        "limit": min(max(limit, 1), 100),
        "cursor": cursor,
    })

    if not result["ok"]:
        return f"Stealer search failed ({result['status']}): {result.get('error', 'Unknown error')}"

    summary = summarize_search_response("Stealer search", result.get("data"))
    return f"{summary}\n\n{json.dumps(result['data'], indent=2)}"


# =============================================================================
# Victim Detail Tools
# =============================================================================


@mcp.tool()
async def get_victim_profile(
    victim_id: str,
    include: list[str] | None = None,
) -> str:
    """Get victim profile by ID.

    Args:
        victim_id: The victim ID from search results
        include: Fields to include: emails, domains, usernames, system_info, all
    """
    if not victim_id.strip():
        return "Victim ID is required."

    result = await api_get(f"/api/search/victim/{victim_id.strip()}", {
        "include": include,
    })

    if not result["ok"]:
        return f"Victim profile failed ({result['status']}): {result.get('error', 'Unknown error')}"

    return f"Victim profile loaded for {victim_id}.\n\n{json.dumps(result['data'], indent=2)}"


@mcp.tool()
async def get_victim_credentials(
    victim_id: str,
    domain: str | None = None,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """Get victim credentials (sensitive).

    Args:
        victim_id: The victim ID from search results
        domain: Filter credentials by domain
        offset: Pagination offset
        limit: Maximum number of results (1-200)
    """
    if not victim_id.strip():
        return "Victim ID is required."

    result = await api_get(f"/api/search/victim/{victim_id.strip()}/credentials", {
        "domain": domain,
        "offset": max(offset, 0),
        "limit": min(max(limit, 1), 200),
    })

    if not result["ok"]:
        return f"Credential fetch failed ({result['status']}): {result.get('error', 'Unknown error')}"

    data = result.get("data", {})
    returned = data.get("returned", "?")
    return f"Credentials loaded for {victim_id} ({returned} returned).\n\n{json.dumps(data, indent=2)}"


@mcp.tool()
async def get_victim_cookies(
    victim_id: str,
    domain: str | None = None,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """Get victim cookies (sensitive).

    Args:
        victim_id: The victim ID from search results
        domain: Filter cookies by domain
        offset: Pagination offset
        limit: Maximum number of results (1-200)
    """
    if not victim_id.strip():
        return "Victim ID is required."

    result = await api_get(f"/api/search/victim/{victim_id.strip()}/cookies", {
        "domain": domain,
        "offset": max(offset, 0),
        "limit": min(max(limit, 1), 200),
    })

    if not result["ok"]:
        return f"Cookie fetch failed ({result['status']}): {result.get('error', 'Unknown error')}"

    data = result.get("data", {})
    returned = data.get("returned", "?")
    return f"Cookies loaded for {victim_id} ({returned} returned).\n\n{json.dumps(data, indent=2)}"


@mcp.tool()
async def get_victim_history(
    victim_id: str,
    offset: int = 0,
    limit: int = 50,
) -> str:
    """Get victim browser history (sensitive).

    Args:
        victim_id: The victim ID from search results
        offset: Pagination offset
        limit: Maximum number of results (1-200)
    """
    if not victim_id.strip():
        return "Victim ID is required."

    result = await api_get(f"/api/search/victim/{victim_id.strip()}/history", {
        "offset": max(offset, 0),
        "limit": min(max(limit, 1), 200),
    })

    if not result["ok"]:
        return f"History fetch failed ({result['status']}): {result.get('error', 'Unknown error')}"

    data = result.get("data", {})
    returned = data.get("returned", "?")
    return f"History loaded for {victim_id} ({returned} returned).\n\n{json.dumps(data, indent=2)}"


# =============================================================================
# HTTP Endpoints (Health, Root)
# =============================================================================


async def health_endpoint(request: Request) -> JSONResponse:
    """Health check endpoint for Digital Ocean."""
    return JSONResponse({
        "status": "ok",
        "service": "sherlock-mcp",
        "version": "0.1.0",
    })


async def root_endpoint(request: Request) -> JSONResponse:
    """Root endpoint with server info."""
    return JSONResponse({
        "name": "sherlock-mcp",
        "version": "0.1.0",
        "description": "Covertlabs MCP Server for infostealer log search",
        "endpoints": {
            "mcp": "/mcp",
            "health": "/health",
        },
        "documentation": "https://docs.covertlabs.io/mcp",
    })


# =============================================================================
# Token Extraction Middleware
# =============================================================================


class TokenMiddleware:
    """Middleware to extract Bearer token and store in context."""

    def __init__(self, app):
        self.app = app

    async def __call__(self, scope, receive, send):
        if scope["type"] == "http":
            headers = dict(scope.get("headers", []))
            auth_header = headers.get(b"authorization", b"").decode()

            token = None
            if auth_header.startswith("Bearer "):
                token = auth_header[7:].strip()

            # Set token in context for this request
            token_ctx = request_token.set(token)
            try:
                await self.app(scope, receive, send)
            finally:
                request_token.reset(token_ctx)
        else:
            await self.app(scope, receive, send)


# =============================================================================
# Application Factory
# =============================================================================


def create_app() -> Starlette:
    """Create the Starlette application with MCP mounted."""

    # Get the MCP ASGI app
    mcp_app = mcp.http_app(path="/mcp")

    # Create main Starlette app
    app = Starlette(
        routes=[
            Route("/", root_endpoint),
            Route("/health", health_endpoint),
            Mount("/", app=mcp_app),
        ],
        middleware=[
            Middleware(
                CORSMiddleware,
                allow_origins=CORS_ORIGINS if CORS_ORIGINS != ["*"] else ["*"],
                allow_methods=["GET", "POST", "DELETE", "OPTIONS"],
                allow_headers=["*"],
                expose_headers=["mcp-session-id"],
            ),
        ],
        lifespan=mcp_app.lifespan,
    )

    # Wrap with token middleware
    app = TokenMiddleware(app)

    return app


# Create the app instance
app = create_app()


# =============================================================================
# Main Entry Point
# =============================================================================

if __name__ == "__main__":
    import uvicorn

    print(f"""
╔═══════════════════════════════════════════════════════════════╗
║                    Sherlock MCP Server                        ║
╠═══════════════════════════════════════════════════════════════╣
║  Status:    Running                                           ║
║  Port:      {str(PORT):<49}║
║  API URL:   {API_URL:<49}║
║  MCP:       http://{HOST}:{PORT}/mcp{' ' * (37 - len(str(PORT)) - len(HOST))}║
║  Health:    http://{HOST}:{PORT}/health{' ' * (34 - len(str(PORT)) - len(HOST))}║
╚═══════════════════════════════════════════════════════════════╝
""")

    uvicorn.run(
        "server:app",
        host=HOST,
        port=PORT,
        reload=os.getenv("DEV_MODE", "false").lower() == "true",
    )

