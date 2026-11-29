import os
import json
import random

def generate_daily_ai_content(day_number: int, topic: str):
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if api_key and api_key != "your_gemini_api_key_here":
        try:
            from google import genai
            client = genai.Client(api_key=api_key)
            prompt = f"""
            Create a daily English lesson for Day {day_number} of a 180-day roadmap from A2 to 750+ TOEIC & practical communication.
            Topic: {topic}.
            Return ONLY valid JSON with this exact structure (no markdown code blocks):
            {{
              "vocab": [
                {{
                  "word": "english word",
                  "phonetic": "/ipa/",
                  "pos": "n/v/adj/adv",
                  "meaning": "Vietnamese meaning",
                  "example_en": "TOEIC business example sentence",
                  "example_vi": "Vietnamese translation",
                  "word_family": "related forms",
                  "topic": "{topic}",
                  "level": "B1-B2"
                }}
              ],
              "grammar": {{
                "title": "Grammar topic title in Vietnamese",
                "stage": "Lộ trình Ngày {day_number}/180",
                "formula": "Key formula",
                "tip": "5-second TOEIC tip in Vietnamese",
                "question": "TOEIC Part 5 question with _______",
                "options": ["Option A", "Option B", "Option C", "Option D"],
                "correct_index": 0,
                "explanation": "Detailed Vietnamese explanation"
              }},
              "dialogue": [
                {{"speaker": "Manager", "en": "English line 1", "vi": "Vietnamese 1"}},
                {{"speaker": "Staff", "en": "English line 2", "vi": "Vietnamese 2"}},
                {{"speaker": "Manager", "en": "English line 3", "vi": "Vietnamese 3"}}
              ]
            }}
            Provide 5 new TOEIC words in vocab.
            """
            response = client.models.generate_content(
                model="gemini-2.5-flash",
                contents=prompt
            )
            raw = response.text.strip()
            if raw.startswith("```"):
                raw = raw.split("```")[1]
                if raw.startswith("json"):
                    raw = raw[4:]
            return json.loads(raw.strip())
        except Exception as e:
            print("Gemini fallback triggered:", e)

    # Offline fallback generator when API key is not configured
    fallback_bank = [
        {
            "word": f"expedite",
            "phonetic": "/ˈek.spə.daɪt/",
            "pos": "v",
            "meaning": "xúc tiến, đẩy nhanh tiến độ",
            "example_en": "We will expedite the shipping process to meet your deadline.",
            "example_vi": "Chúng tôi sẽ đẩy nhanh quá trình vận chuyển để kịp thời hạn của bạn.",
            "word_family": "expeditious (adj), expedition (n)",
            "topic": topic,
            "level": "B2"
        },
        {
            "word": "contingency",
            "phonetic": "/kənˈtɪn.dʒən.si/",
            "pos": "n",
            "meaning": "tình huống dự phòng, bất ngờ",
            "example_en": "Every project manager should prepare a contingency plan.",
            "example_vi": "Mọi quản lý dự án đều nên chuẩn bị một kế hoạch dự phòng.",
            "word_family": "contingent (adj)",
            "topic": topic,
            "level": "B2"
        },
        {
            "word": "lucrative",
            "phonetic": "/ˈluː.krə.tɪv/",
            "pos": "adj",
            "meaning": "sinh lời cao, béo bở",
            "example_en": "They signed a lucrative contract with an overseas distributor.",
            "example_vi": "Họ đã ký một hợp đồng sinh lời cao với nhà phân phối nước ngoài.",
            "word_family": "lucratively (adv)",
            "topic": topic,
            "level": "B2"
        },
        {
            "word": "consensus",
            "phonetic": "/kənˈsen.səs/",
            "pos": "n",
            "meaning": "sự đồng thuận",
            "example_en": "After two hours of debate, the committee reached a consensus.",
            "example_vi": "Sau hai giờ tranh luận, ủy ban đã đạt được sự đồng thuận.",
            "word_family": "consensual (adj)",
            "topic": topic,
            "level": "B1-B2"
        },
        {
            "word": "inventory",
            "phonetic": "/ˈɪn.vən.tɔːr.i/",
            "pos": "n",
            "meaning": "hàng tồn kho, bảng kiểm kê",
            "example_en": "The warehouse conducts a complete inventory check every quarter.",
            "example_vi": "Nhà kho tiến hành kiểm kê toàn bộ hàng tồn kho mỗi quý.",
            "word_family": "inventories (pl)",
            "topic": topic,
            "level": "B1"
        }
    ]
    return {
        "vocab": fallback_bank,
        "grammar": {
            "title": f"Ngày {day_number}: Đảo ngữ & Câu điều kiện nâng cao (TOEIC 750+)",
            "stage": f"Lộ trình Ngày {day_number}/180",
            "formula": "Should + S + V(nguyên thể), S + will/can + V | Had + S + V3/ed, S + would have + V3/ed",
            "tip": "Trong TOEIC Part 5, nếu đầu câu có chỗ trống và phía sau là 'S + V(nguyên thể)' không chia 's/es', chọn ngay 'Should' (đảo ngữ câu điều kiện loại 1).",
            "question": "_______ you require any further assistance with your order, please contact our support desk.",
            "options": ["If", "Should", "Had", "Were"],
            "correct_index": 1,
            "explanation": "Động từ 'require' ở dạng nguyên thể đi với chủ ngữ 'you' -> đây là cấu trúc đảo ngữ câu điều kiện loại 1: 'Should + S + V(bare)'."
        },
        "dialogue": [
            {"speaker": "Client", "en": "Could we expedite the delivery of the electronic components?", "vi": "Chúng ta có thể đẩy nhanh tiến độ giao linh kiện điện tử được không?"},
            {"speaker": "Account Manager", "en": "Certainly. We have sufficient inventory and can ship them via express courier today.", "vi": "Chắc chắn rồi. Chúng tôi có đủ hàng tồn kho và có thể gửi chuyển phát nhanh ngay hôm nay."},
            {"speaker": "Client", "en": "That would be great. Please send me the updated invoice once it is dispatched.", "vi": "Tuyệt quá. Vui lòng gửi hóa đơn cập nhật cho tôi ngay khi hàng được xuất đi."}
        ]
    }
