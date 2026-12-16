def recommend(hits, limit=5):
    best={}
    for hit in hits:
        key=hit['id']
        if key not in best or hit['score']>best[key]['score']:
            best[key]=hit
    return sorted(best.values(),key=lambda h:h['score'],reverse=True)[:limit]
