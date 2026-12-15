#!/usr/bin/env python3
"""arXiv primary categories from the arXiv metadata snapshot (protocol.md, section 4).

Reads only the `id` and `categories` columns of the Hugging Face mirror of arXiv's metadata
snapshot (librarian-bots/arxiv-metadata-snapshot), pinned to one commit, and writes
frame/arxiv_categories.parquet (id, categories, primary = the first category listed) and
frame/arxiv_categories_source.json. Run from nested-cv-survey/:

  uv run --with pyarrow --with fsspec --with aiohttp --with requests python -I survey/arxiv_categories.py
"""

import datetime
import json
import urllib.request

import fsspec
import pyarrow as pa
import pyarrow.parquet as pq

REPO = "librarian-bots/arxiv-metadata-snapshot"


def main():
    info = json.load(urllib.request.urlopen(f"https://huggingface.co/api/datasets/{REPO}"))
    sha = info["sha"]
    files = sorted(s["rfilename"] for s in info["siblings"] if s["rfilename"].endswith(".parquet"))
    tables = []
    for name in files:
        url = f"https://huggingface.co/datasets/{REPO}/resolve/{sha}/{name}"
        with fsspec.open(url, "rb", block_size=2**22) as f:
            tables.append(pq.ParquetFile(f).read(columns=["id", "categories"]))
        print(name, tables[-1].num_rows, flush=True)
    t = pa.concat_tables(tables)
    primary = pa.array([c.split()[0] if c else None for c in t.column("categories").to_pylist()])
    t = t.append_column("primary", primary)
    pq.write_table(t, "frame/arxiv_categories.parquet", compression="zstd")
    json.dump({"source": f"https://huggingface.co/datasets/{REPO}", "commit": sha,
               "last_modified": info.get("lastModified"), "files": files, "rows": t.num_rows,
               "columns_read": ["id", "categories"], "primary_rule": "first category listed",
               "fetched": datetime.date.today().isoformat()},
              open("frame/arxiv_categories_source.json", "w"), indent=1)
    print("rows", t.num_rows, "commit", sha)


if __name__ == "__main__":
    main()
