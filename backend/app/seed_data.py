import json
from sqlalchemy.orm import Session
from .models import UserProgress, Vocabulary, GrammarLesson

INITIAL_VOCAB = [
    ("itinerary", "/aɪˈtɪn.ə.rer.i/", "n", "lịch trình chuyến đi", "Please send me your travel itinerary before Friday.", "Vui lòng gửi cho tôi lịch trình chuyến đi trước thứ Sáu.", "itineraries (pl)", "Travel & Logistics", "A2-B1", 1),
    ("reimburse", "/ˌriː.ɪmˈbɜːrs/", "v", "hoàn trả chi phí", "The company will reimburse all travel expenses.", "Công ty sẽ hoàn trả toàn bộ chi phí đi lại.", "reimbursement (n), reimbursable (adj)", "Finance", "B1", 1),
    ("mandatory", "/ˈmæn.də.tɔːr.i/", "adj", "bắt buộc", "Attendance at the safety training is mandatory.", "Việc tham gia buổi đào tạo an toàn là bắt buộc.", "mandate (n/v), mandatorily (adv)", "Office", "B1", 1),
    ("tentative", "/ˈten.tə.tɪv/", "adj", "dự kiến, chưa chính thức", "We have set a tentative date for the product launch.", "Chúng tôi đã ấn định ngày dự kiến ra mắt sản phẩm.", "tentatively (adv)", "Meetings", "B1-B2", 1),
    ("collaborate", "/kəˈlæb.ə.reɪt/", "v", "hợp tác, cộng tác", "Our team will collaborate with the marketing department.", "Nhóm của chúng ta sẽ hợp tác với phòng tiếp thị.", "collaboration (n), collaborative (adj)", "Office", "A2-B1", 1),
    ("streamline", "/ˈstriːm.laɪn/", "v", "tinh giản, tối ưu hóa", "The new software will streamline our workflow.", "Phần mềm mới sẽ tối ưu hóa quy trình làm việc của chúng ta.", "streamlined (adj)", "Operations", "B2", 2),
    ("discrepancy", "/dɪˈskrep.ən.si/", "n", "sự sai lệch, không nhất quán", "There is a discrepancy between the two financial reports.", "Có sự sai lệch giữa hai báo cáo tài chính.", "discrepancies (pl)", "Finance", "B2", 2),
    ("comply", "/kəmˈplaɪ/", "v", "tuân thủ", "All factories must comply with environmental regulations.", "Tất cả nhà máy phải tuân thủ các quy định môi trường.", "compliance (n), compliant (adj)", "Legal & HR", "B1-B2", 2),
    ("eligible", "/ˈel.ɪ.dʒə.bəl/", "adj", "đủ điều kiện", "Full-time employees are eligible for health insurance.", "Nhân viên toàn thời gian đủ điều kiện hưởng bảo hiểm y tế.", "eligibility (n), ineligible (adj)", "HR", "B1", 2),
    ("merchandise", "/ˈmɜːr.tʃən.daɪs/", "n", "hàng hóa", "Damaged merchandise can be returned within 30 days.", "Hàng hóa bị hư hỏng có thể được đổi trả trong vòng 30 ngày.", "merchandiser (n)", "Retail", "B1", 2),
    ("allocate", "/ˈæl.ə.keɪt/", "v", "phân bổ", "We need to allocate more budget to digital marketing.", "Chúng ta cần phân bổ thêm ngân sách cho tiếp thị số.", "allocation (n)", "Finance", "B1-B2", 3),
    ("adjacent", "/əˈdʒeɪ.sənt/", "adj", "liền kề, ngay cạnh", "The conference room is adjacent to the main lobby.", "Phòng hội nghị nằm ngay cạnh sảnh chính.", "adjacency (n)", "Facilities", "B1", 3),
    ("postpone", "/poʊstˈpoʊn/", "v", "trì hoãn", "They decided to postpone the meeting until next Monday.", "Họ quyết định hoãn cuộc họp sang thứ Hai tuần tới.", "postponement (n)", "Meetings", "A2-B1", 3),
    ("substantial", "/səbˈstæn.ʃəl/", "adj", "đáng kể, lớn lao", "Sales showed a substantial increase in the third quarter.", "Doanh số cho thấy mức tăng đáng kể trong quý ba.", "substantially (adv), substance (n)", "Business", "B2", 3),
    ("credentials", "/krəˈden.ʃəlz/", "n", "chứng chỉ, thông tin xác thực", "Applicants must submit their academic credentials.", "Ứng viên phải nộp các chứng chỉ học thuật của mình.", "credentialed (adj)", "HR", "B2", 3),
    ("accommodate", "/əˈkɑː.mə.deɪt/", "v", "đáp ứng, cung cấp chỗ ở", "The hotel can accommodate up to 500 guests.", "Khách sạn có thể phục vụ tối đa 500 khách.", "accommodation (n)", "Hospitality", "B1", 4),
    ("preliminary", "/prɪˈlɪm.ə.ner.i/", "adj", "sơ bộ, ban đầu", "The preliminary results of the survey are very promising.", "Kết quả sơ bộ của cuộc khảo sát rất khả quan.", "preliminarily (adv)", "Research", "B2", 4),
    ("invoice", "/ˈɪn.vɔɪs/", "n/v", "hóa đơn / xuất hóa đơn", "Please settle the invoice within 15 business days.", "Vui lòng thanh toán hóa đơn trong vòng 15 ngày làm việc.", "invoicing (n)", "Finance", "A2-B1", 4),
    ("unanimous", "/juːˈnæn.ə.məs/", "adj", "nhất trí hoàn toàn", "The board reached a unanimous decision to expand.", "Hội đồng quản trị đã đạt được quyết định nhất trí mở rộng.", "unanimously (adv), unanimity (n)", "Management", "B2", 4),
    ("proficiency", "/prəˈfɪʃ.ən.si/", "n", "sự thành thạo", "Proficiency in English is required for this position.", "Sự thành thạo tiếng Anh là yêu cầu bắt buộc cho vị trí này.", "proficient (adj), proficiently (adv)", "HR", "B1-B2", 4)
]

INITIAL_GRAMMAR = [
    (
        1,
        "Từ loại (Word Forms) - Vị trí Danh từ & Tính từ",
        "Chặng 1: Nền tảng A2 -> 450+",
        "Mạo từ (a/an/the) + [Tính từ] + Danh từ | Sau giới từ (in, on, of, for...) + Danh từ / V-ing",
        "Nhìn trước và sau chỗ trống trong 3 giây: nếu trước là 'the/a/this/ sở hữu cách' và sau là giới từ hoặc động từ, chọn ngay Danh từ (đuôi -tion, -ment, -ness, -ity).",
        "The marketing department is looking for a _______ solution to boost online sales.",
        ["create", "creative", "creativity", "creatively"],
        1,
        "Trước chỗ trống là mạo từ 'a', sau chỗ trống là danh từ 'solution' -> cần một Tính từ bổ nghĩa cho danh từ -> chọn 'creative'."
    ),
    (
        2,
        "Thì Động từ & Sự hòa hợp Chủ - Vị",
        "Chặng 1: Nền tảng A2 -> 450+",
        "by + mốc thời gian tương lai -> Tương lai hoàn thành (will have + V3/ed) | since + mốc quá khứ -> Hiện tại hoàn thành (have/has + V3/ed)",
        "Tìm từ khóa chỉ thời gian ở cuối hoặc đầu câu. Nếu chủ ngữ là cụm danh từ dài (A of B), động từ chia theo danh từ chính A đứng trước 'of'.",
        "By the end of next month, the construction team _______ the new office building.",
        ["completes", "completed", "will have completed", "has completed"],
        2,
        "Cụm từ 'By the end of next month' (Trước cuối tháng tới) là dấu hiệu chuẩn của thì Tương lai hoàn thành -> 'will have completed'."
    ),
    (
        3,
        "Câu bị động (Passive Voice) trong môi trường công sở",
        "Chặng 2: Bứt phá B1 -> 600+",
        "S (vật) + be + V3/ed + (by O) | Modal verbs (must/should/will) + be + V3/ed",
        "Xác định chủ ngữ là người hay vật. Nếu chủ ngữ là vật (report, package, schedule) và phía sau chỗ trống KHÔNG có tân ngữ trực tiếp, 90% là câu bị động.",
        "All expense reports must _______ to the accounting department by Friday afternoon.",
        ["submit", "submitting", "be submitted", "have submitted"],
        2,
        "Chủ ngữ 'All expense reports' (Các báo cáo chi phí) không thể tự nộp mà phải được nộp -> bị động với động từ khuyết thiếu 'must be submitted'."
    ),
    (
        4,
        "Mệnh đề quan hệ & Rút gọn mệnh đề",
        "Chặng 2: Bứt phá B1 -> 600+",
        "N (người) + who + V | N (vật) + which/that + V | Rút gọn chủ động: V-ing | Rút gọn bị động: V3/ed",
        "Khi câu đã có 1 động từ chính chia thì rồi, động từ thứ 2 bổ nghĩa cho danh từ phía trước bắt buộc phải ở dạng mệnh đề quan hệ hoặc rút gọn (V-ing / V3).",
        "Customers _______ products online can track their shipments through our mobile app.",
        ["purchase", "purchasing", "purchased", "are purchased"],
        1,
        "Câu đã có động từ chính 'can track'. Động từ bổ nghĩa cho 'Customers' mang nghĩa chủ động (khách hàng mua sản phẩm) -> rút gọn dùng 'purchasing'."
    ),
    (
        5,
        "Liên từ (Conjunctions) vs Giới từ (Prepositions)",
        "Chặng 3: Về đích B2 -> 750+",
        "Although / Even though / Because + Mệnh đề (S + V) | Despite / In spite of / Because of / Due to + Cụm danh từ / V-ing",
        "Nhìn ngay cụm từ phía sau chỗ trống: nếu có động từ chia thì (S + V) thì chọn Liên từ; nếu chỉ là cụm danh từ không có động từ thì chọn Giới từ.",
        "_______ the heavy rain, the outdoor company picnic proceeded as scheduled.",
        ["Although", "Because", "Despite", "Unless"],
        2,
        "Phía sau chỗ trống là cụm danh từ 'the heavy rain' (không có động từ chia thì) và mang nghĩa tương phản -> chọn giới từ 'Despite'."
    )
]

def seed_database(db: Session):
    progress = db.query(UserProgress).first()
    if not progress:
        progress = UserProgress(current_day=1, streak_days=1, xp=120, estimated_toeic=380, last_study_date="")
        db.add(progress)

    if db.query(Vocabulary).count() == 0:
        for item in INITIAL_VOCAB:
            v = Vocabulary(
                word=item[0], phonetic=item[1], pos=item[2], meaning=item[3],
                example_en=item[4], example_vi=item[5], word_family=item[6],
                topic=item[7], level=item[8], next_review_day=item[9]
            )
            db.add(v)

    if db.query(GrammarLesson).count() == 0:
        for g in INITIAL_GRAMMAR:
            gl = GrammarLesson(
                day_target=g[0], title=g[1], stage=g[2], formula=g[3],
                tip=g[4], question=g[5], options_json=json.dumps(g[6], ensure_ascii=False),
                correct_index=g[7], explanation=g[8]
            )
            db.add(gl)

    db.commit()
