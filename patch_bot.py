import os
import discord
import requests
from bs4 import BeautifulSoup
import asyncio

# ================== 설정 ==================
TOKEN = os.getenv("DISCORD_TOKEN")
ROLL_CHANNEL_ID = 1427610139141210202  # 롤소식 채널 ID
PUBG_CHANNEL_ID = 1427600388068081704  # 배그소식 채널 ID
# =========================================

intents = discord.Intents.default()
client = discord.Client(intents=intents)

last_lol_link = ""
last_pubg_link = ""

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
}

# ---------------- 롤 ----------------
async def check_lol():
    global last_lol_link

    url = "https://www.leagueoflegends.com/ko-kr/news/game-updates/"
    res = requests.get(url, headers=HEADERS, timeout=15)

    if res.status_code != 200:
        return

    soup = BeautifulSoup(res.text, "html.parser")
    a_tags = soup.find_all("a", href=True)

    for a in a_tags:
        href = a["href"]
        if "/news/game-updates/" in href:
            title = a.get_text(" ", strip=True)
            if not title:
                continue

            link = href if href.startswith("http") else "https://www.leagueoflegends.com" + href

            if link != last_lol_link:
                last_lol_link = link
                channel = await client.fetch_channel(ROLL_CHANNEL_ID)
                await channel.send(
                    f"🟥 **리그 오브 레전드 업데이트**\n"
                    f"📌 {title}\n"
                    f"🔗 {link}"
                )
            return

# ---------------- 배그 ----------------
async def check_pubg():
    global last_pubg_link

    url = "https://pubg.com/ko/news"
    res = requests.get(url, headers=HEADERS, timeout=15)

    if res.status_code != 200:
        return

    soup = BeautifulSoup(res.text, "html.parser")
    post = soup.select_one(".news_list .item a")

    if not post:
        return

    title = post.get_text(" ", strip=True)
    href = post.get("href", "")
    link = href if href.startswith("http") else "https://pubg.com" + href

    if link != last_pubg_link:
        last_pubg_link = link
        channel = await client.fetch_channel(PUBG_CHANNEL_ID)
        await channel.send(
            f"🟦 **배틀그라운드 업데이트**\n"
            f"📌 {title}\n"
            f"🔗 {link}"
        )

# ---------------- 시작 ----------------
@client.event
async def on_ready():
    print("패치노트 봇 실행됨")

    # 테스트 메시지
    try:
        ch = await client.fetch_channel(ROLL_CHANNEL_ID)
        await ch.send("🤖 봇 테스트 메시지입니다")
    except Exception as e:
        print("테스트 메시지 실패:", repr(e))

    while True:
        try:
            await check_lol()
        except Exception as e:
            print("LOL 체크 오류:", repr(e))

        try:
            await check_pubg()
        except Exception as e:
            print("PUBG 체크 오류:", repr(e))

        await asyncio.sleep(1800)

client.run(TOKEN)
