import os
import re
import time
import httpx
from fastapi import FastAPI, Request, Response

app = FastAPI()

VERIFY_TOKEN = "rabbi_secret_token_123"
PAGE_ACCESS_TOKEN = "EAAfrKey46eEBTKShsJlFnjiNdKUWA5YqxOZCxnHzdAZBZAO5czcNO44qruLAgiwLQ1BLWOS3ZCRXmpmmPeuMrh8iaOG2xxZCTwuG4heP3tpGifoyZBndHBGIiHKb0muRY16ToqGUSHMEylseOZCUCkhVm7GZBDbOv12tZAUTxR9F9lxeasvtBftDBmtfIy2fv5Y7Srsgl"

def generate_smart_reply(text: str) -> str:
    raw = text.strip().lower()

    # ১. ফোন নম্বরসহ অর্ডার প্লেস
    clean_digits = re.sub(r'[- ]', '', raw)
    phone_match = re.search(r'(?:\+?88)?01[3-9]\d{8}', clean_digits)
    if phone_match:
        phone = phone_match.group(0)
        if phone.startswith("88"):
            phone = phone[2:]

        name = "কাস্টমার"
        name_match = re.search(r'(?:নাম|name|আমি)\s*[:=\-]?\s*([^\n,।]+)', text, re.IGNORECASE)
        if name_match:
            name = name_match.group(1).strip()
        elif "ফজলে রাব্বী" in text or "রাব্বি" in text:
            name = "ফজলে রাব্বী"

        address = "ঢাকা"
        addr_match = re.search(r'(?:ঠিকানা|address|লোকেশন)\s*[:=\-]?\s*([^\n,।]+)', text, re.IGNORECASE)
        if addr_match:
            address = addr_match.group(1).strip()
        else:
            area_match = re.search(r'(?:মিরপুর|ধানমন্ডি|উত্তরা|গুলশান|চট্টগ্রাম|সিলেট|বগুড়া|ঢাকা)[^\n,।]+', text, re.IGNORECASE)
            if area_match:
                address = area_match.group(0).strip()

        inv_num = f"ORD-{int(time.time()) % 10000}"
        track_id = f"STD-{100000 + int(time.time()) % 900000}"

        return (
            f"✅ অভিনন্দন {name} ভাই!\n\n"
            f"আপনার অর্ডারটি কনফার্ম হয়েছে (Invoice: #{inv_num})。\n\n"
            f"📦 পণ্য: প্রিমিয়াম স্মার্ট ওয়াচ (কালো)\n"
            f"💰 দাম: ১,২০০ টাকা (ক্যাশ অন ডেলিভারি)\n"
            f"📞 ফোন: {phone}\n"
            f"📍 ঠিকানা: {address}\n"
            f"🚚 কুরিয়ার: Steadfast Courier\n"
            f"🔖 ট্র্যাকিং আইডি: {track_id}\n\n"
            f"পার্সেল বুক হয়ে গেছে। ইনশাল্লাহ ২-৩ দিনে হাতে পেয়ে যাবেন! ধন্যবাদ।"
        )

    # ২. কালার নিয়ে প্রশ্ন
    if any(k in raw for k in ["কালার", "রং", "colour", "color"]):
        return (
            "ভাইয়া আমাদের কাছে বর্তমানে ২টি প্রিমিয়াম কালার স্টকে আছে:\n\n"
            "১. 🖤 ম্যাট ব্ল্যাক (Matt Black) — সবচেয়ে বেশি জনপ্রিয়\n"
            "২. 🤍 সিলভার মেটালিক (Silver Metallic) — এক্সিকিউটিভ ক্লাসি লুক\n\n"
            "দুটো কালারই দেখতে দারুণ। আপনার কোন কালারটি বেশি পছন্দ হচ্ছে ভাইয়া?"
        )

    # ৩. ব্যাটারি ব্যাকআপ
    if any(k in raw for k in ["চার্জ", "ব্যাটারি", "battery", "স্থায়ী"]):
        return (
            "🔋 ব্যাটারি ব্যাকআপ নিয়ে একদম নিশ্চিন্ত থাকতে পারেন ভাইয়া!\n\n"
            "এতে শক্তিশালী ২৮০ mAh ব্যাটারি রয়েছে। একবার ফুল চার্জ দিলে টানা ৫ থেকে ৭ দিন নরমাল ব্যবহারে চলে যাবে। সাথে ফাস্ট ম্যাগনেটিক কেবল পাবেন।"
        )

    # ৪. পানি ঢুকলে নষ্ট হবে কিনা
    if any(k in raw for k in ["পানি", "ওয়াটার", "water", "ঘাম", "বৃষ্টি"]):
        return (
            "💧 না ভাইয়া, পানি ঢুকলে নষ্ট হওয়ার কোনো ভয় নেই!\n\n"
            "এটি অফিসিয়াল IP68 ওয়াটারপ্রুফ সার্টিফায়েড। বৃষ্টি, হাত ধোয়া বা অজু করার সময়ও অনায়াসে পরতে পারবেন।"
        )

    # ৫. ডিসকাউন্ট / দামাদামি
    if any(k in raw for k in ["কম", "discount", "ডিসকাউন্ট", "কমান"]):
        return (
            "ভাইয়া ঘড়িটির শোরুম রেগুলার প্রাইস ছিল ১,৬০০ টাকা। আমরা সরাসরি ইমপোর্ট অফারে মাত্র ১,২০০ টাকায় দিচ্ছি!\n\n"
            "এই বাজেটে মেটালিক বডি, কলিং ও ৭ দিনের রিপ্লেসমেন্ট গ্যারান্টি কোথাও পাবেন না। কোয়ালিটি দেখলে আপনি সন্তুষ্ট হবেন ভাইয়া!"
        )

    # ৬. কবে পাবো / ডেলিভারি সময়
    if any(k in raw for k in ["কবে পাব", "কবে পাবো", "কত দিন", "কখন পাব", "সময়"]):
        return (
            "⏱️ ভাইয়া আজকে কনফার্ম করলে:\n\n"
            "• ঢাকা সিটিতে: আগামীকালকেই ডেলিভারি পেয়ে যাবেন (২৪ ঘণ্টার মধ্যে)।\n"
            "• ঢাকার বাইরে (সারা বাংলাদেশ): ২-৩ কার্যদিবসের মধ্যে পেয়ে যাবেন।"
        )

    # ৭. ডেলিভারি চার্জ
    if any(k in raw for k in ["ডেলিভারি চার্জ", "ডেলিভারি খরচ", "চার্জ"]):
        return "🚚 ডেলিভারি চার্জ: ঢাকা সিটির ভেতরে মাত্র ৬০ টাকা, এবং ঢাকার বাইরে ১২০ টাকা।"

    # ৮. দাম কত
    if any(k in raw for k in ["দাম", "price", "টাকা"]):
        return "স্মার্ট ওয়াচটির বর্তমান অফার প্রাইস মাত্র ১,২০০ টাকা ভাইয়া (রেগুলার ১,৬০০ টাকা)।"

    # ডিফল্ট
    return (
        "আসসালামু আলাইকুম ভাইয়া! 😊\n\n"
        "আমাদের কাছে স্মার্ট ওয়াচের ম্যাট ব্ল্যাক ও সিলভার কালার স্টকে আছে। অফার প্রাইস ১,২০০ টাকা।\n\n"
        "আপনার কি কোনো নির্দিষ্ট প্রশ্ন আছে নাকি অর্ডার করতে চাচ্ছেন? আমাকে জানালে সহযোগিতা করছি!"
    )

async def send_fb_message(recipient_id: str, text: str):
    url = f"https://graph.facebook.com/v19.0/me/messages?access_token={PAGE_ACCESS_TOKEN}"
    payload = {
        "recipient": {"id": recipient_id},
        "message": {"text": text}
    }
    async with httpx.AsyncClient() as client:
        await client.post(url, json=payload)

@app.get("/")
def home():
    return {"status": "Rabbi Studio Automation Bot is Live and Running 24/7!"}

@app.get("/webhook")
def verify(request: Request):
    params = request.query_params
    if params.get("hub.mode") == "subscribe" and params.get("hub.verify_token") == VERIFY_TOKEN:
        return Response(content=params.get("hub.challenge"), media_type="text/plain", status_code=200)
    return Response(content="Forbidden", status_code=403)

@app.post("/webhook")
async def webhook_handler(request: Request):
    data = await request.json()
    if data.get("object") == "page":
        for entry in data.get("entry", []):
            for event in entry.get("messaging", []):
                sender_id = event.get("sender", {}).get("id")
                msg = event.get("message", {})
                if "text" in msg and not msg.get("is_echo"):
                    user_msg = msg["text"]
                    reply = generate_smart_reply(user_msg)
                    await send_fb_message(sender_id, reply)
        return Response(content="EVENT_RECEIVED", status_code=200)
    return Response(content="Not Found", status_code=404)
