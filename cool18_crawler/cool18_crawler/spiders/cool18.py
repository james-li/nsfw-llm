# cool18_crawler/spiders/cool18.py
import hashlib, time, re
import scrapy
from urllib.parse import urljoin
from w3lib.html import remove_tags, replace_entities
from ..items import PostItem


class Cool18Spider(scrapy.Spider):
    name = "cool18"
    allowed_domains = ["cool18.com"]
    start_urls = ["https://www.cool18.com/bbs4/index.php"]  # 禁忌书屋入口

    custom_settings = {
        "DOWNLOAD_DELAY": 2.0,  # 限速
        "CONCURRENT_REQUESTS": 4,
        "ROBOTSTXT_OBEY": True,
        "AUTOTHROTTLE_ENABLED": True,
        "AUTOTHROTTLE_START_DELAY": 1.0,
        "AUTOTHROTTLE_MAX_DELAY": 10.0,
    }

    def parse(self, response):
        # 1) 列表页：提取帖子链接（包含 threadview 的链接）
        for a in response.css("a::attr(href)").getall():
            if a and "threadview" in a:  # 形如 ?app=forum&act=threadview&tid=...
                yield response.follow(a, callback=self.parse_post)

        # 2) 翻页（可能是 &page= / 下一页文字链接）
        next_candidates = response.css('a::attr(href)').getall()
        for href in next_candidates:
            # 粗略过滤：列表中的 index.php?app=forum&act=... 或包含 page 的链接
            if href and "index.php" in href and ("page=" in href or "index.php?app=forum" in href):
                yield response.follow(href, callback=self.parse)

    def parse_post(self, response):
        # 尝试定位正文容器；退化为整页 HTML 去标签
        # 站点结构可能变化，这里多给几个候选选择器
        containers = response.css("article, .content, .tpc_content, #content, body")
        html = containers.get() or response.text

        text = replace_entities(remove_tags(html))
        text = re.sub(r"\s+\n", "\n", text)
        text = re.sub(r"[ \t\r\f\v]+", " ", text).strip()

        title = response.css("title::text, h1::text").get() or ""
        ts = int(time.time())
        doc_id = hashlib.sha256((response.url + str(ts)).encode()).hexdigest()

        yield PostItem(
            id=doc_id,
            url=response.url,
            title=title.strip(),
            text=text,
            ts=ts,
            site="cool18.com",
        )
