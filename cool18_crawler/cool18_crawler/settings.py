# cool18_crawler/settings.py
BOT_NAME = "cool18_crawler"
SPIDER_MODULES = ["cool18_crawler.spiders"]
NEWSPIDER_MODULE = "cool18_crawler.spiders"

ROBOTSTXT_OBEY = True
DOWNLOAD_DELAY = 2.0
CONCURRENT_REQUESTS = 4
DEFAULT_REQUEST_HEADERS = {
    "User-Agent": "Mozilla/5.0 (compatible; Cool18TextCrawler/1.0; +research)"
}

ITEM_PIPELINES = {
    "cool18_crawler.pipelines.DedupPipeline": 300,
}
TWISTED_REACTOR = 'twisted.internet.asyncioreactor.AsyncioSelectorReactor'
FEED_EXPORT_ENCODING = "utf-8"
LOG_LEVEL = "DEBUG"

DOWNLOADER_MIDDLEWARES = {
    'rotating_proxies.middlewares.RotatingProxyMiddleware': 610,
    'rotating_proxies.middlewares.BanDetectionMiddleware': 620,
}
ROTATING_PROXY_LIST = ["http://192.168.88.14:32080"]
