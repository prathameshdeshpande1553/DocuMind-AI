import numpy as np
from fastembed import TextEmbedding

model = None


def create_embeddings(text_chunks):

    global model

    if model is None:
        model = TextEmbedding(
            model_name="sentence-transformers/all-MiniLM-L6-v2",
            threads=1
        )

    embeddings = list(
        model.embed(text_chunks, batch_size=4)
    )

    return np.array(embeddings, dtype=np.float32)