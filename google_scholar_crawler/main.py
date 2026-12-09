import bibtexparser
from bibtexparser import Library
import sys
sys.modules["bibtexparser.bibdatabase"] = type("mod", (), {"BibDatabase": Library})

from scholarly import scholarly
import json
from datetime import datetime
import os

try:
    from scholarly._proxy_generator import MaxTriesExceededException
except ImportError:
    class MaxTriesExceededException(Exception):
        pass

def main():
    gs_id = os.environ.get("GOOGLE_SCHOLAR_ID")
    if not gs_id:
        raise RuntimeError("GOOGLE_SCHOLAR_ID environment variable missing")

    try:
        author: dict = scholarly.search_author_id(gs_id)
        scholarly.fill(author, sections=["basics", "indices", "counts", "publications"])
        author["updated"] = str(datetime.now())
        author["publications"] = {v["author_pub_id"]: v for v in author["publications"]}
    except MaxTriesExceededException:
        print("⚠️ Google Scholar fetch blocked, skip update, keep old files")
        return
    except Exception as e:
        print(f"⚠️ Other error: {e}")
        return

    os.makedirs("results", exist_ok=True)
    with open("results/gs_data.json", "w", encoding="utf-8") as outfile:
        json.dump(author, outfile, ensure_ascii=False, indent=2)

    shieldio_data = {
        "schemaVersion": 1,
        "label": "citations",
        "message": f"{author['citedby']}",
    }
    with open("results/gs_data_shieldsio.json", "w", encoding="utf-8") as outfile:
        json.dump(shieldio_data, outfile, ensure_ascii=False, indent=2)

    with open("results/.ok", "w") as f:
        f.write("1")

if __name__ == "__main__":
    main()