from openai import OpenAI
import os
import numpy
from dotenv import load_dotenv
import numpy

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

EMBEDDING_MODEL = os.getenv("EMBED_MODEL")
KB_FOLDER = os.getenv("KB_FOLDER")

#Get embedding for a given text from embedding model
def get_embedding(text):
    embedding = client.embeddings.create(
        model=EMBEDDING_MODEL,
        input=text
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

# Step 2: Create embeddings for each document
def add_embeddings(documents):
    for doc in documents:
        vector = get_embedding(doc["text"])
        doc["vector"] = vector
    return documents

# Step 3: Search for the most relevant top_k document given a query
def search_documents(query, documents, top_k=3):
    query_vector = get_embedding(query)
    results = []
    for doc in documents:
        score = cosine_similarity(query_vector, doc["vector"])
        results.append({
            "score": float(score),
            "source": doc["source"],
            "text": doc["text"],
            "size": len(doc["text"])
        })

    results.sort(key=lambda x: x["score"], reverse=True)
    return results[:top_k]

# Step 4: Testing Method
def test(user_query,documents,top_k=3):
    print("\nUser query:", user_query)

    results = search_documents(user_query, documents, top_k)

    for r in results:
        print("\nSource:", r["source"])
        print("Score:", r["score"])
        print("Size:", r["size"])


#Start testing
documents = load_documents()
documents = add_embeddings(documents)

print(f"We have embedded {len(documents)} documents")

user_query = "How many days i will get for maternity leave"
test(user_query, documents)