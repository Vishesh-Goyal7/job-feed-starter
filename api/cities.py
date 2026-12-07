"""Vercel serverless entrypoint for /cities and /api/cities."""
from jobfeed.api import make_handler
from jobfeed.feed import load


class handler(make_handler(load(), serve_frontend=False)):
    """Reuse the local API handler without starting a persistent server."""
