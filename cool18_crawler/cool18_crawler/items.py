# cool18_crawler/items.py
import scrapy

class PostItem(scrapy.Item):
    id = scrapy.Field()
    url = scrapy.Field()
    title = scrapy.Field()
    text = scrapy.Field()        # 去 HTML 后的纯文本
    ts = scrapy.Field()
    site = scrapy.Field()
