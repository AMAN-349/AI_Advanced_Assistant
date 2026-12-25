from openai import OpenAI
import os
import numpy
from dotenv import load_dotenv
import numpy
import json
import logging

load_dotenv()
logger = logging.getLogger(__name__)

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBEDDING_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")
VECTOR_STORE_FILE = os.getenv("VECTOR_STORE_FILE")

#Get embedding for a given text from embedding model
def get_embedding(text):
    embedding = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text #we can pass list also here
    )
    return embedding.data[0].embedding

#Compute cosine similarity between two vectors
def cosine_similarity(vec1, vec2):
    dot_product = numpy.dot(vec1, vec2)
    norm_vec1 = numpy.linalg.norm(vec1)
    norm_vec2 = numpy.linalg.norm(vec2)
    return dot_product / (norm_vec1 * norm_vec2)

# Step 1: Load all documents from the knowledge base folder
def load_documents(folder=KB_FOLDER):
    documents = []
    for filename in sorted(os.listdir(folder)):
        if filename.endswith(".txt"):
            with open(os.path.join(folder, filename), "r",encoding="utf-8") as f:
                documents.append(
                    {
                    "source": filename,
                    "text": f.read()
                    }
                )
    return documents

# Step 2: Add embeddings in the chunks of documents
def add_embeddings(chunks):
    for chunk in chunks:
        vector = get_embedding(chunk["text"])
        chunk["vector"] = vector
    return chunks

# Take one file and create multiple chunks from it. (One Section = One Chunk)
def chunk_document(document):
    chunks = []
    chunk_id = 0
    for part in document["text"].split("\n\n"):
        part = part.strip()
        if part:
            chunks.append({
                "source": document["source"],
                "chunk_id": chunk_id,
                "text": part
            })
            chunk_id += 1
    return chunks

# Split documents into chunks
def create_chunks():
    documents = load_documents()
    chunks = []

    for document in documents:
        chunks.extend(chunk_document(document))

    return chunks

def save_vector_store(chunks):
    with open(VECTOR_STORE_FILE, "w", encoding="utf-8") as f:
        json.dump(chunks, f, indent=4)

def load_vector_store():
    with open(VECTOR_STORE_FILE, "r", encoding="utf-8") as f:
        return json.load(f) #returns the chunks

def load_chunks():
    if os.path.exists(VECTOR_STORE_FILE):
        chunks = load_vector_store()
        logger.info(f"Loaded {len(chunks)} chunks from the {VECTOR_STORE_FILE}")
    else:
        chunks = create_chunks()
        chunks = add_embeddings(chunks)  
        save_vector_store(chunks)
        logger.info(f"Created and Embedded {len(chunks)} chunks and saved to {VECTOR_STORE_FILE}")

    return chunks

chunks = load_chunks()

#search for relevant chunks based on a query
def search(query, top_k=3):
    query_vector = get_embedding(query)
    results = []
    for chunk in chunks:
        score = cosine_similarity(query_vector, chunk["vector"])
        results.append({
            "score": float(score),
            "source": chunk["source"],
            "chunk_id": chunk["chunk_id"],
            "text": chunk["text"],
            "size": len(chunk["text"])
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]