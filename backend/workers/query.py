import chromadb
from ..settings import settings
from pprint import pprint

# Chroma クライアントを開く（保存先パスは同じにすること）
client = chromadb.PersistentClient(path=settings.CHROMA_PATH)

# コレクションを取得（保存時と同じ名前を指定）
coll = client.get_collection("others")

# クエリを投げる
results = coll.query(
    query_texts=["過去の論文をおしえて"],   # 検索したい文章（複数もOK）
    n_results=3,                          # 上位3件を返す
    include=["documents", "metadatas", "distances"]
)

pprint(results)
