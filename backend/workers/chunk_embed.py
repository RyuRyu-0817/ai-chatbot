import sys, json
from langchain.text_splitter import MarkdownHeaderTextSplitter
from typing import List, Tuple
from pprint import pprint
import os, hashlib, chromadb
from chromadb.utils import embedding_functions
import hashlib, os

from ..settings import settings


def recv_stdin() -> Tuple[str, str]:
    """
    標準入力から以下のJSONを受け取る org_pathとMarkdown文字列を返す

    期待する入力フォーマット:
    {
        "org_path": "/path/to/file.org",
        "markdown": "# 見出し\n本文..."
    }

    Returns: 
        org_path(str) : 変換対象のorgファイルのパス
        md_text(str) : markdownテキスト
    """

    raw = sys.stdin.read()
    try:
        data = json.loads(raw)
    except json.JSONDecodeError:
        print("[ERROR] 標準入力がJSONではありません", file=sys.stderr)
        sys.exit(1)

    return data.get("org_path"), data.get("markdown")

def md_chunking(md_text: str, levels: List[int]):
    """
    markdownテキストをlevelsごとに分割する

    Args:    
        md_text(str) : markdownテキスト
        levels(List[int]) : 分割に使う見出しレベル (例: [1,2,3])

    Returns:    
        records (dict) : LangChainの Document オブジェクトのリスト
    """
    split_on = [(("#" * lv), f"H{lv}") for lv in levels]
    splitter = MarkdownHeaderTextSplitter(headers_to_split_on=split_on)

    chunked_docs = splitter.split_text(md_text)
    pprint(chunked_docs)

    # chunkingのあと，contentとメタデータを連結して意味をもたせる
    return chunked_docs


def prepend_headers(content: str, meta: dict) -> str:
    """
    
    """
    headers = []
    for _, title in meta.items():
        headers.append(title)

    if headers:
        header_line = " / ".join(headers)
        content = content.strip()
        return f"{header_line}\n\n{content}" if content else header_line
    
    return content

def stable_id(path: str, idx: int) -> str:
    h = hashlib.sha1(f"{path}::{idx}".encode("utf-8")).hexdigest()
    return f"chunk-{h[:12]}"

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: ... | python md_chunking.py <levels>")
        print("Example: python org2md.py paper.org | python md_chunking.py 1,2,3")
        sys.exit(1)

    # 入力の受取
    levels = [int(x) for x in sys.argv[1].split(",")]
    org_path, md_text = recv_stdin()
    
    # マークダウンテキストのchunking
    chunked_docs = md_chunking(md_text, levels)

    records = {
        "ids": [],
        "chunks": [],
        "metadata": []
    } 
    for id, doc in enumerate(chunked_docs):
        chunk = (doc.page_content or "").strip()
        if not chunk:
            continue
        chunk_with_header = prepend_headers(chunk, doc.metadata)


        records["ids"].append(stable_id(org_path, id))
        records["chunks"].append(chunk_with_header)
        records["metadata"].append({"path": org_path})

    # pprint(records)

    client = chromadb.PersistentClient(path=settings.CHROMA_PATH)
    ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name=settings.EMBED_MODEL)

    try:
        coll = client.get_collection("others")
    except Exception:
        coll = client.create_collection(
            name="others",
            embedding_function=ef,                 # ← ここがポイント：Chroma が自動埋め込み
            metadata={"hnsw:space": "cosine"}      # 類似度は cosine が無難
        )

    coll.add(ids=records["ids"], documents=records["chunks"], metadatas=records["metadata"])

        