from flask import Flask, request, jsonify
from flask_cors import CORS
import requests
import json
import uuid

app = Flask(__name__)
CORS(app)

# ========== إعدادات Duck.ai ==========
HEADERS = {
    "authority": "duck.ai",
    "accept": "text/event-stream",
    "accept-language": "ar-AE,ar;q=0.9,en-US;q=0.8,en;q=0.7",
    "content-type": "application/json",
    "origin": "https://duck.ai",
    "referer": "https://duck.ai/",
    "sec-ch-ua": '"Google Chrome";v="149", "Chromium";v="149", "Not)A;Brand";v="24"',
    "sec-ch-ua-mobile": "?1",
    "sec-ch-ua-platform": '"Android"',
    "sec-fetch-dest": "empty",
    "sec-fetch-mode": "cors",
    "sec-fetch-site": "same-origin",
    "user-agent": "Mozilla/5.0 (Linux; Android 10; K) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/149.0.0.0 Mobile Safari/537.36",
    "x-fe-version": "serp_20260703_092410_ET-652f0247b7470ecc1e3b8d0a99ded6e5cf42abed",
    "x-fe-signals": "eyJzdGFydCI6MTc4MzI3Mzk3MDIzNywiZXZlbnRzIjpbXSwiZW5kIjoxNDA2MDB9",
}

# ⚠️ هذا الهاش لازم تحدثه من المتصفح لما يوقف
VQD_HASH = "eyJzZXJ2ZXJfaGFzaGVzIjpbIklwWThYVXdlVFJuejVMT0l4Rlo0dmpqRU1sZFBvM0Iwd1hnNWNTdUp0S009Iiwid2doSG1ZRHFINDN4MktIRkkwRXBzb0Z6TTZkN1NIOTRSWGdUV3pzM2EwTT0iLCJaa1BIaEFQU2oycTR6U254R2JOc3I1SjRnd2xYYmlCOWtwUWl4ZndOaUFjPSJdLCJjbGllbnRfaGFzaGVzIjpbIjJ5MHJXUmI3TC9wR2tWVDUyTXYwc1FIcmZlWmIrSGJtdWZNeHpFWDFLY0k9IiwiYkV3amY2YUFqeHhrb0taQ1ZLS1d3TEFHN2VnSnFBUkVmTmJjQnJSc3NaST0iLCJIOEo0bklPYnBlTndDMmEyY3VFUGlhNVpIMnVQWDZJNjlIdUFtK1NsR0tVPSJdLCJzaWduYWxzIjp7fSwibWV0YSI6eyJ2IjoiNCIsImNoYWxsZW5nZV9pZCI6IjA2NDZjMTcxOGI2MWRhNGNhMTRhNTRlM2U3NWQxMzQxNGExNGEwMzA0ZDRiZjM5YmEwNTZjMTUwZmU5NWQ2YWVxN2tsbSIsInRpbWVzdGFtcCI6IjE3ODMyNzM5NzE3MjkiLCJkZWJ1ZyI6IkhKIiwib3JpZ2luIjoiaHR0cHM6Ly9kdWNrLmFpIiwic3RhY2siOiJFcnJvclxuYXQgbCAoaHR0cHM6Ly9kdWNrLmFpL2Rpc3QvZHVja2FpLWRpc3QvZW50cnkuZHVja2FpLmEzZDkwYmE5MTcyMzhiNTgxMDY5LmpzOjI6MTU0MzIxNylcbmF0IGFzeW5jIGh0dHBzOi8vZHVjay5haS9kaXN0L2R1Y2thaS1kaXN0L2VudHJ5LmR1Y2thaS5hM2Q5MGJhOTE3MjM4YjU4MTA2OS5qczoyOjEzODExODAiLCJkdXJhdGlvbiI6IjY4In19"

# تخزين المحادثات
chats = {}


@app.route('/')
def home():
    return jsonify({
        "message": "AI Chat API",
        "endpoints": {
            "POST /chat": "أرسل رسالة للدردشة"
        },
        "example": {
            "url": "https://your-app.up.railway.app/chat",
            "method": "POST",
            "body": {
                "message": "مرحبا",
                "model": "claude-haiku-4-5"
            }
        }
    })


@app.route('/chat', methods=['POST'])
def chat():
    try:
        data = request.get_json()
        message = data.get('message', '')
        model = data.get('model', 'claude-haiku-4-5')
        chat_id = data.get('chat_id', str(uuid.uuid4()))

        if not message:
            return jsonify({
                "Model": model,
                "reply": "الرسالة فارغة",
                "Status": "error"
            }), 400

        # جهز الرسائل
        if chat_id not in chats:
            chats[chat_id] = []

        chats[chat_id].append({"role": "user", "content": message})

        # جهز الطلب لـ Duck.ai
        msg_id = str(uuid.uuid4())

        body = {
            "model": model,
            "metadata": {
                "toolChoice": {
                    "NewsSearch": False,
                    "VideosSearch": False,
                    "LocalSearch": False,
                    "WeatherForecast": False
                }
            },
            "messages": chats[chat_id],
            "canUseTools": True,
            "reasoningEffort": "none",
            "canUseApproxLocation": None,
            "canDelegateImageGeneration": None,
            "durableStream": {
                "messageId": msg_id,
                "conversationId": chat_id,
                "publicKey": {
                    "alg": "RSA-OAEP-256",
                    "e": "AQAB",
                    "ext": True,
                    "key_ops": ["encrypt"],
                    "kty": "RSA",
                    "n": "oMBE1vSVhVSk_7m1WOP_aL9neclF8SguOtrAOUjvNMk6lEQ7-Nxhv3GDcSrvPqzjERxww9_hdqqSw-z_VnaAQOEgN70Ozav-n_t8Y3qWRuJEn9XqOuZ-JADYICtUqns6dxlXS3hrTN56PAYEywgPRxYlS_BM2wXYC3uxZb1QU1WdliwMMGACONOqEPveRBS47aUraUugo2HzVS4w9Qyf-gXQ-4k-YjXyVDcXd1YjonMsAd39lIdPL8hobKGFlD4Cv5dPZ2jtdkUikp9_wanYGFU3UkvbRs-b-L2PBatieM1Gr2pZ-w8jTA7D-6a1ELhJVSlw8OlvoUe76rhbcBXx4Q",
                    "use": "enc"
                }
            }
        }

        # ارسل لـ Duck.ai
        chat_headers = {
            **HEADERS,
            "x-ddg-journey-id": str(uuid.uuid4()).replace("-", ""),
            "x-vqd-hash-1": VQD_HASH,
        }

        session = requests.Session()
        resp = session.post(
            "https://duck.ai/duckchat/v1/chat",
            headers=chat_headers,
            json=body,
            stream=True,
            timeout=60
        )

        # اقرأ الرد
        reply = ""
        for line in resp.iter_lines():
            if line:
                text = line.decode('utf-8')
                if text == 'data: [DONE]':
                    break
                if text.startswith('data:'):
                    try:
                        chunk = json.loads(text[5:].strip())
                        if chunk.get("message"):
                            reply += chunk["message"]
                    except:
                        pass

        # حفظ الرد
        if reply:
            chats[chat_id].append({
                "role": "assistant",
                "content": "",
                "parts": [{"type": "text", "text": reply}]
            })

        return jsonify({
            "Model": model,
            "reply": reply,
            "Status": "success",
            "chat_id": chat_id
        })

    except Exception as e:
        return jsonify({
            "Model": "unknown",
            "reply": f"خطأ: {str(e)}",
            "Status": "error"
        }), 500


if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)