from datetime import datetime
from fastmcp import FastMCP #fastMCP is class under this package
from rag import search
import logging

mcp = FastMCP("Knowledge Base Server")
logger = logging.getLogger(__name__)

@mcp.tool()
def search_knowledge_base(query):
    """Searches the Zorvex Technologies company knowledge base: leave, medical, HR, hiring, tech, incident reports and travel expense policies. Use it for any question about company policies or documents. Returns the most relevant passages with their source."""
    results = search(query,2)
    logger.info(f" Search results for query: '{query}'")
    for r in results:
        logger.info(f" Source: {r['source']} | Score: {r['score']:.2f} | ChunkId: {r['chunk_id']}")

    blocks = []
    for r in results:
        source_file_name = r["source"]
        chunk_id = r["chunk_id"]
        chunk_text = r["text"]

        header=f"[{source_file_name} #{chunk_id}]"
        block=f"{header}\n{chunk_text}"
        blocks.append(block)

    return "\n\n".join(blocks)

mcp.run(show_banner=False)