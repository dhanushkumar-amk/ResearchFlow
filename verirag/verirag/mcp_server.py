"""Opt-in MCP server for a locally trusted client using stdio."""
import os
from pathlib import Path

from mcp.server.fastmcp import FastMCP

from .models import Embeddings
from .retrieval import Retriever
from .store import Store

server = FastMCP("VeriRAG")
retriever = Retriever(Store(Path(os.getenv("VERIRAG_DB", "data/verirag.sqlite3"))), Embeddings())


@server.tool()
def search_documents(question: str) -> list[dict]:
    """Find passages in the local VeriRAG library with source identifiers."""
    if not question.strip() or len(question) > 1800:
        raise ValueError("Enter a question of up to 1800 characters.")
    return retriever.search(question)


if __name__ == "__main__":
    server.run(transport="stdio")
