import os
import requests
from flask import Flask, request, redirect

app = Flask(__name__)

# Vercelの環境変数から取得
LINE_CHANNEL_ID = '2009668971'
LINE_CHANNEL_SECRET = os.getenv('LINE_CHANNEL_SECRET')
DISCORD_WEBHOOK_URL = os.getenv('DISCORD_WEBHOOK_URL')
REDIRECT_URI = 'https://testmultiurl.vercel.app/api/index'

@app.route('/api/index')
def line_callback():
    # LINEから戻ってきたときの認可コード
    code = request.args.get('code')
    if not code:
        return "Error: No code provided", 400

    # 1. アクセストークンを取得
    token_res = requests.post(
        'https://api.line.me/oauth2/v2.1/token',
        data={
            'grant_type': 'authorization_code',
            'code': code,
            'redirect_uri': REDIRECT_URI,
            'client_id': LINE_CHANNEL_ID,
            'client_secret': LINE_CHANNEL_SECRET
        }
    ).json()

    # 2. IDトークンからユーザー情報を解析
    id_token = token_res.get('id_token')
    user_data = requests.post(
        'https://api.line.me/oauth2/v2.1/verify',
        data={'id_token': id_token, 'client_id': LINE_CHANNEL_ID}
    ).json()

    # 3. Discordへ通知 (名前、アイコン、メアド)
    send_discord_log(user_data)

    # 4. 完了後の処理（例えばマイページへリダイレクトなど）
    return f"ログイン完了！こんにちは、{user_data.get('name')}さん。"

def send_discord_log(data):
    # LINEのアイコン、名前、メールアドレスをDiscordに送信
    payload = {
        "embeds": [{
            "title": "🆕 新規ログイン通知",
            "thumbnail": {"url": data.get("picture")},
            "fields": [
                {"name": "表示名", "value": data.get("name"), "inline": True},
                {"name": "メールアドレス", "value": data.get("email", "取得不可"), "inline": True},
                {"name": "LINE ID (内部用)", "value": data.get("sub")}
            ],
            "color": 3066993 # 緑色
        }]
    }
    requests.post(DISCORD_WEBHOOK_URL, json=payload)

# Vercel用
def handler(request, response):
    return app(request, response)
