# 垫片：先模拟 bibtexparser.bibdatabase，骗过 scholarly
import sys
from types import ModuleType

fake_bibdatabase = ModuleType("bibtexparser.bibdatabase")
# scholarly 只需要 BibDatabase 这个符号存在，不一定真的用来生成 bibtex
fake_bibdatabase.BibDatabase = dict
sys.modules["bibtexparser.bibdatabase"] = fake_bibdatabase

from scholarly import scholarly
import json
from datetime import datetime
import os
import traceback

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
        scholarly.fill(
            author,
            sections=["basics", "indices", "counts", "publications"]
        )
        author["updated"] = str(datetime.now())
        author["publications"] = {
            v["author_pub_id"]: v
            for v in author.get("publications", [])
        }
    except MaxTriesExceededException:
        print("⚠️ Google Scholar fetch blocked, skip update, keep old files")
        return
    except Exception as e:
        print(f"⚠️ Other error: {e}")
        traceback.print_exc()
        return

    os.makedirs("results", exist_ok=True)

    with open("results/gs_data.json", "w", encoding="utf-8") as outfile:
        json.dump(author, outfile, ensure_ascii=False, indent=2)

    # 安全访问 citedby，避免 KeyError
    citedby = author.get("citedby", 0)
    shieldio_data = {
        "schemaVersion": 1,
        "label": "citations",
        "message": f"{citedby}",
    }
    with open("results/gs_data_shieldsio.json", "w", encoding="utf-8") as outfile:
        json.dump(shieldio_data, outfile, ensure_ascii=False, indent=2)

    with open("results/.ok", "w") as f:
        f.write("1")


if __name__ == "__main__":
    main()