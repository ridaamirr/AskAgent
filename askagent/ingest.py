"""Part A: PDFs -> pages -> ~250-token chunks -> MiniLM embeddings -> FAISS."""
import csv
from typing import List

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from pypdf import PdfReader

from . import config


def write_meta_template():
    """Create data/pdfs/metadata.csv (one row per PDF). Fill in title, source (URL/office) and date by hand."""
    rows = []
    for pdf in sorted(config.PDF_DIR.glob("*.pdf")):
        info = PdfReader(str(pdf)).metadata
        title = info.title if info and info.title else pdf.stem.replace("_", " ")
        date = info.creation_date.date().isoformat() if info and info.creation_date else ""
        rows.append({"filename": pdf.name, "title": title, "source": "", "date": date})
    with open(config.META_CSV, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["filename", "title", "source", "date"])
        w.writeheader()
        w.writerows(rows)
    print(f"Wrote {config.META_CSV} ({len(rows)} documents). Fill in 'source' and 'date'.")


def load_meta() -> dict:
    if not config.META_CSV.exists():
        return {}
    with open(config.META_CSV, newline="", encoding="utf-8") as f:
        return {r["filename"]: r for r in csv.DictReader(f)}


def load_pdfs() -> List[Document]:
    meta = load_meta()
    pdfs = sorted(config.PDF_DIR.glob("*.pdf"))
    if not pdfs:
        raise FileNotFoundError(f"No PDFs found in {config.PDF_DIR}")
    if len(pdfs) < 30:
        print(f"WARNING: only {len(pdfs)} PDFs; the assignment asks for at least 30.")
    pages, skipped = [], 0
    for pdf in pdfs:
        m = meta.get(pdf.name)
        if m is None:
            print(f"WARNING: {pdf.name} is not in metadata.csv (title/source/date will be empty).")
            m = {}
        for i, page in enumerate(PdfReader(str(pdf)).pages, start=1):
            text = (page.extract_text() or "").strip()
            if len(text) < 20:          # blank or scanned page (needs OCR)
                skipped += 1
                continue
            pages.append(Document(page_content=text, metadata={
                "file": pdf.name, "title": m.get("title") or pdf.stem,
                "source": m.get("source", ""), "date": m.get("date", ""), "page": i}))
    if skipped:
        print(f"Skipped {skipped} pages with no extractable text (scanned? consider OCR).")
    return pages


def get_splitter() -> RecursiveCharacterTextSplitter:
    try:
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(config.EMBED_MODEL)
        return RecursiveCharacterTextSplitter.from_huggingface_tokenizer(
            tok, chunk_size=config.CHUNK_TOKENS, chunk_overlap=config.CHUNK_OVERLAP)
    except Exception as e:  # offline / tokenizer missing -> approximate 4 chars per token
        print(f"WARNING: tokenizer unavailable ({e}); using character-based chunking.")
        return RecursiveCharacterTextSplitter(chunk_size=config.CHUNK_TOKENS * 4,
                                              chunk_overlap=config.CHUNK_OVERLAP * 4)


def build_index() -> dict:
    from langchain_community.vectorstores import FAISS
    from .retrieval import get_embeddings, reset_store_cache

    pages = load_pdfs()
    chunks = get_splitter().split_documents(pages)
    for i, c in enumerate(chunks):
        c.metadata["chunk_id"] = i
    store = FAISS.from_documents(chunks, get_embeddings())
    config.INDEX_DIR.mkdir(parents=True, exist_ok=True)
    store.save_local(str(config.INDEX_DIR))
    reset_store_cache()
    stats = {"documents": len({p.metadata["file"] for p in pages}), "pages": len(pages), "chunks": len(chunks)}
    print(f"Indexed {stats['documents']} documents / {stats['pages']} pages -> {stats['chunks']} chunks "
          f"in {config.INDEX_DIR}")
    return stats
