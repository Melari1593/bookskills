MODEL = 'sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2'

def load_model():
    from sentence_transformers import SentenceTransformer
    return SentenceTransformer(MODEL)

def encode(model, texts):
    return model.encode(texts, normalize_embeddings=True, convert_to_numpy=True).astype('float32')
