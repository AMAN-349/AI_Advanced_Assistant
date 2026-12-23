from openai import OpenAI
import os
import numpy
from dotenv import load_dotenv

load_dotenv()

client = OpenAI(
    base_url=os.getenv("BASE_URL"),
    api_key=os.getenv("API_KEY")
)

def get_embedding(text):
    response = client.embeddings.create(
        model="nomic-embed-text",
        input=text
    )
    return response.data[0].embedding

def cosine_similarity(vec1, vec2):
    dot_product = numpy.dot(vec1, vec2)
    norm_vec1 = numpy.linalg.norm(vec1)
    norm_vec2 = numpy.linalg.norm(vec2)
    return dot_product / (norm_vec1 * norm_vec2)

text1 = "Python is a programming language"
text2 = "Python is used for machine learning and ai code snippets"
text3 = "I am a good boy"

embedding1 = get_embedding(text1)
embedding2 = get_embedding(text2)
embedding3 = get_embedding(text3)

similarity12 = cosine_similarity(embedding1, embedding2)
similarity13 = cosine_similarity(embedding1, embedding3)
similarity23 = cosine_similarity(embedding2, embedding3)

print(f"{similarity12:.2f}")
print(f"{similarity13:.2f}")
print(f"{similarity23:.2f}")
