import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .models import Product


# Helper
def safe_str(x):
    return str(x).strip() if pd.notnull(x) and str(x).strip() != "" else ""


# Load data
def load_data():
    products = Product.objects.select_related('cid').values(
        'pid',
        'pname',
        'description',
        'type',
        'price',
        'gender',
        'cid__cname',
        'pimage1'
    )

    df = pd.DataFrame(list(products))
    df.rename(columns={'cid__cname': 'category_name'}, inplace=True)
    df.reset_index(drop=True, inplace=True)  # ← clean positional index
    return df


# Build model
def build_model():
    df = load_data()

    if df.empty:
        return df, None

    df['combined_features'] = (
        df['category_name'].apply(safe_str) + " " +  # repeated: highest weight
        df['gender'].apply(safe_str) + " " +
        df['gender'].apply(safe_str) + " " +
        df['gender'].apply(safe_str) + " " +
        df['type'].apply(safe_str) + " " +
        df['type'].apply(safe_str) + " " +  # repeated: second weight
        df['pname'].apply(safe_str)

    )

    tfidf = TfidfVectorizer(
        stop_words='english',  # removes noise words like "the", "and"
        ngram_range=(1, 2),  # captures phrases like "running shoes"
        sublinear_tf=True  # dampens overly frequent terms
    )

    tfidf_matrix = tfidf.fit_transform(df['combined_features'])
    cosine_sim = cosine_similarity(tfidf_matrix, tfidf_matrix)

    return df, cosine_sim


# Load once
df, cosine_sim = build_model()


# Content-based recommendations
def get_recommendations(product_idx, top_n=10):
    sim_scores = list(enumerate(cosine_sim[product_idx]))
    sim_scores = sorted(sim_scores, key=lambda x: x[1], reverse=True)[
        1:top_n + 1]

    indices = [i[0] for i in sim_scores]
    results = df.loc[indices, ['pid', 'pname', 'pimage1', 'price']].copy()
    return results.reset_index(drop=True)


# Hybrid
def hybrid_recommend(pid=None, top_n=10):
    if df.empty:
        return []

    product_row = df[df['pid'] == pid]

    if product_row.empty:
        return []

    # ←safe positional index for cosine_sim matrix
    product_idx = df.index.get_loc(product_row.index[0])

    return get_recommendations(product_idx, top_n)
