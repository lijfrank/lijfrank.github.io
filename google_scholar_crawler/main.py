# from scholarly import scholarly
# import jsonpickle
# import json
# from datetime import datetime
# import os

# author: dict = scholarly.search_author_id(os.environ['GOOGLE_SCHOLAR_ID'])
# scholarly.fill(author, sections=['basics', 'indices', 'counts', 'publications'])
# name = author['name']
# author['updated'] = str(datetime.now())
# author['publications'] = {v['author_pub_id']:v for v in author['publications']}
# print(json.dumps(author, indent=2))
# os.makedirs('results', exist_ok=True)
# with open(f'results/gs_data.json', 'w') as outfile:
#     json.dump(author, outfile, ensure_ascii=False)

# shieldio_data = {
#   "schemaVersion": 1,
#   "label": "citations",
#   "message": f"{author['citedby']}",
# }

# with open(f'results/gs_data_shieldsio.json', 'w') as outfile:
#     json.dump(shieldio_data, outfile, ensure_ascii=False)

# 兼容垫片：放在最前面，解决 bibtexparser v2 没有 BibDatabase 的导入报错
import bibtexparser
from bibtexparser import Library
import sys
sys.modules["bibtexparser.bibdatabase"] = type("mod", (), {"BibDatabase": Library})

from scholarly import scholarly
import json
from datetime import datetime
import os

def main():
    gs_id = os.environ.get("GOOGLE_SCHOLAR_ID")
    if not gs_id:
        raise RuntimeError("GOOGLE_SCHOLAR_ID environment variable is missing")

    author: dict = scholarly.search_author_id(gs_id)
    scholarly.fill(author, sections=["basics", "indices", "counts", "publications"])

    name = author["name"]
    author["updated"] = str(datetime.now())
    author["publications"] = {v["author_pub_id"]: v for v in author["publications"]}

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

if __name__ == "__main__":
    main()