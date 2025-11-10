# cool18_crawler/pipelines.py
import json, os
from simhash import Simhash
from hashlib import md5
import scrapy  # ✅加上
from scrapy.exceptions import DropItem  # ✅可直接使用 DropItem


class DedupPipeline:
    def __init__(self, out_path="out/cool18.jsonl", index_path="out/dedup.index", simhash_k=8):
        self.out_path = out_path
        self.index_path = index_path
        self.simhash_k = simhash_k
        self.sig_set = set()
        self.seen_md5 = set()

    @classmethod
    def from_crawler(cls, crawler):
        os.makedirs("out", exist_ok=True)
        return cls()

    def open_spider(self, spider):  # ✅同步函数，别写 async def
        if os.path.exists(self.index_path):
            with open(self.index_path, "r", encoding="utf-8") as f:
                for line in f:
                    self.sig_set.add(int(line.strip()))
        self.out_f = open(self.out_path, "a", encoding="utf-8")

    def close_spider(self, spider):  # ✅同步函数
        with open(self.index_path, "w", encoding="utf-8") as f:
            for s in self.sig_set:
                f.write(str(s) + "\n")
        self.out_f.close()

    def _sim(self, text):
        return Simhash(text.split()).value

    def process_item(self, item, spider):
        text = (item.get("title", "") + "\n" + item.get("text", "")).strip()
        if not text or len(text) < 80:
            raise DropItem("too short")

        m = md5(text.encode("utf-8")).hexdigest()
        if m in self.seen_md5:
            raise DropItem("md5 dup")
        self.seen_md5.add(m)

        s = self._sim(text)
        for old in self.sig_set:
            if bin(s ^ old).count("1") <= self.simhash_k:
                raise DropItem("near-dup by simhash")
        self.sig_set.add(s)

        self.out_f.write(json.dumps(dict(item), ensure_ascii=False) + "\n")
        return item
