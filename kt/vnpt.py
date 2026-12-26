"""Nối VNPT SmartReader, SmartVoice, SmartBot. Chưa có token thì từng dịch vụ báo "chưa nối", phần còn lại vẫn chạy.
SmartVoice: theo tài liệu tích hợp công khai của VNPT (smartvoice.vnpt.vn/docs).
SmartReader, SmartBot: đường dẫn và khuôn trả về tham khảo từ mã công khai của một đội khác (không chép mã), CHƯA đối chiếu tài liệu chính thức; đổi được bằng .env."""
import os, uuid
from urllib.parse import urlsplit
import httpx
from .llm import LoiAI

GOC = "https://api.idg.vnpt.vn"
def _e(k, d=""): return os.environ.get(k, "").strip() or d
class VNPT:
    def __init__(s, ten, nhan): s.ten, s.nhan = ten, nhan
    def _k(s): return [_e(f"VNPT_{s.ten}_{x}") for x in ("TOKEN_ID", "TOKEN_KEY", "ACCESS_TOKEN")]
    @property
    def thieu(s): return "" if all(s._k()) and (s.ten != "BOT" or _e("VNPT_BOT_ID")) else f"{s.nhan} chưa nối: điền token VNPT vào .env"
    def _dau(s): i, k, a = s._k(); return {"Token-id": i, "Token-key": k, "Authorization": a if a.lower().startswith("bearer ") else "Bearer " + a}
    def _gui(s, url, **a):
        if s.thieu: raise LoiAI(s.thieu)
        try: r = httpx.post(url, timeout=60, headers=s._dau() | a.pop("headers", {}), **a); r.raise_for_status()
        except httpx.HTTPStatusError as e:
            m = e.response.status_code; raise LoiAI(f"{s.nhan}: " + ("token sai hoặc hết hạn." if m in (401, 403) else "quá hạn mức." if m == 429 else f"lỗi {m}.")) from None
        except httpx.HTTPError as e: raise LoiAI(f"{s.nhan}: không gọi được ({type(e).__name__}).") from None
        return r
    def _json(s, r):
        try: d = r.json()
        except ValueError: raise LoiAI(f"{s.nhan}: trả về không phải JSON.") from None
        if not isinstance(d, dict): raise LoiAI(f"{s.nhan}: trả về sai khuôn.")
        return d

class Reader(VNPT):
    def __init__(s): super().__init__("READER", "SmartReader")
    def ocr(s, pdf):
        """PDF quét -> (chữ, [(đoạn, độ tin 0..1)]). Có cảnh báo thì mọi đoạn = 0; đoạn thiếu điểm tin cậy = 0: để người đọc."""
        g = _e("VNPT_READER_URL", GOC).rstrip("/")
        h = (s._json(s._gui(g + "/file-service/v1/addFile", files={"file": ("giay.pdf", pdf, "application/pdf")}, data={"title": "giay", "description": "ho so"})).get("object") or {}).get("hash")
        if not h: raise LoiAI("SmartReader: không nhận được mã tệp.")
        o = s._json(s._gui(g + _e("VNPT_READER_PATH", "/rpa-service/aidigdoc/v1/ocr/scan-table"), json=dict(file_hash=h, file_type="pdf", token=uuid.uuid4().hex, client_session=uuid.uuid4().hex, details=True))).get("object")
        chu = []
        def di(v):
            if isinstance(v, dict):
                if isinstance(v.get("text"), str): d = v.get("confidence_score"); chu.append((v["text"], float(d) if isinstance(d, (int, float)) else 0.0))
                for k, x in v.items():
                    if k not in ("text", "confidence_score", "warnings", "warning_messages"): di(x)
            elif isinstance(v, list): [di(x) for x in v]
        di(o); c = "\n".join(t for t, _ in chu)
        if len(c) < 20: raise LoiAI("SmartReader: không đọc ra chữ.")
        bao = isinstance(o, dict) and (o.get("warnings") or o.get("warning_messages"))
        return c, [(t, 0.0 if bao else d) for t, d in chu]

class Voice(VNPT):
    def __init__(s): super().__init__("VOICE", "SmartVoice")
    def nghe(s, wav):
        if len(wav) >= 10_000_000: raise LoiAI("SmartVoice: tệp tiếng phải dưới 10 MB.")
        o = s._json(s._gui(_e("VNPT_VOICE_URL", GOC).rstrip("/") + "/stt-service/v3/standard", content=wav, headers={"Content-Type": "audio/wav", "Sample-Rate": "16000", "domain": "general", "save-log": "false", "capt_punct_recovery": "1"})).get("object")
        t = (o or {}).get("transcript") if isinstance(o, dict) else None
        if not t: raise LoiAI("SmartVoice: không nghe ra lời.")
        return t.strip()
    def noi(s, chu):
        """Trả link tiếng. Chỉ nhận link https của VNPT."""
        o = s._json(s._gui(_e("VNPT_VOICE_URL", GOC).rstrip("/") + "/tts-service/v2/standard", json=dict(text=chu[:1800], text_split=False, model="news", region="female_north", audio_format="mp3"))).get("object") or {}
        l = o.get("r_audio_full") or next((x.get("audio_link") for x in o.get("playlist") or [] if x.get("audio_link")), "")
        u = urlsplit(l)
        if u.scheme != "https" or not (u.hostname or "").endswith(".vnpt.vn"): raise LoiAI("SmartVoice: chưa có link tiếng hợp lệ.")
        return l

class Bot(VNPT):
    def __init__(s): super().__init__("BOT", "SmartBot")
    def hoi(s, chu):
        p = uuid.uuid4().hex                                # mỗi câu một phiên, không để ngữ cảnh gói này lẫn gói kia
        r = s._gui(_e("VNPT_BOT_URL", "https://assistant-stream.vnpt.vn/v1/conversation"), json=dict(bot_id=_e("VNPT_BOT_ID"), sender_id=p, session_id=p, text=chu, input_channel="livechat", metadata={"button_variables": []}))
        import json
        if "event-stream" in r.headers.get("content-type", ""):
            ds = []
            for x in r.text.splitlines():
                try: ds.append(json.loads(x[5:])) if x.startswith("data:") else None
                except ValueError: pass
            d = next((x for x in reversed(ds) if isinstance(x, dict)), {})
        else: d = s._json(r)
        o = d.get("object") if isinstance(d.get("object"), dict) else d; sb = o.get("sb") if isinstance(o.get("sb"), dict) else o
        t = "\n".join(c["text"] for c in sb.get("card_data") or [] if isinstance(c, dict) and isinstance(c.get("text"), str))
        if not t: raise LoiAI("SmartBot: không có câu trả lời.")
        return t
