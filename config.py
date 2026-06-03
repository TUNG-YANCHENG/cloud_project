# 環境設定與常數定義
import os

# Groq API 設定（免費、無需付款方式）
GROQ_MODEL = "llama-3.3-70b-versatile"  # 最新強大模型（比 Mixtral 更好）
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# 預設領域分類清單（可依需求擴展）
DEFAULT_DOMAINS = [
    "開發技術",
    "金融股票",
    "音樂吉他",
    "健身運動",
    "食譜料理",
    "生活建議",
    "教育學習",
    "藝術設計",
    "旅遊分享",
    "科技動態",
]

# 知識卡片 ID 前綴
CARD_ID_PREFIX = "KNOW"

# Mock 資料存放位置
MOCK_THREADS_DATA = {
    "https://threads.net/example1": {
        "title": "3個你不知道的 Python 進階裝飾器技巧",
        "content": """大家好，今天來分享三個 Python 進階裝飾器的技巧。

第一個是使用 @functools.lru_cache 進行輕量化記憶體快取。當你有一些重複計算的函式時，加上這個裝飾器可以大幅提升性能。

第二個是自訂帶參數的裝飾器實作動態權限控管。你可以在執行函式前檢查使用者的權限等級，非常適合用在 API 端點上。

第三個是利用 @functools.wraps 保留原始函數的中介資料。這樣你的函式簽名和文檔才不會被裝飾器破壞。

希望大家有所收穫！""",
        "author": "Python技術分享",
        "likes": 342,
    },
    "https://threads.net/example2": {
        "title": "股票新手必知：什麼是 ETF？",
        "content": """ETF（指數股票型基金）是投資新手的必修課。

簡單來說，ETF 就是一籃子股票的組合。你買一檔 ETF，就等於同時買了裡面所有的股票。

優點有三個：
1. 分散風險 - 不會因為單一股票下跌就套牢
2. 低成本 - 交易手續費通常比買個股便宜
3. 易操作 - 像買股票一樣簡單，但風險更低

推薦新手先從大盤 ETF（如0050）開始。""",
        "author": "金融教育中心",
        "likes": 589,
    },
}
