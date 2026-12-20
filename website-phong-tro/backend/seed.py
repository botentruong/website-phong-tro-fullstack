from datetime import date, timedelta
import os
import bcrypt
from sqlalchemy import create_engine, text

DATABASE_URL = os.environ["DATABASE_URL"]
engine = create_engine(DATABASE_URL)


def hash_pw(raw: str) -> str:
    return bcrypt.hashpw(raw.encode("utf-8"), bcrypt.gensalt()).decode("utf-8")


def run_seed():
    with engine.begin() as conn:
        # 1. Khu vực (6 khu vực)
        areas = [
            ("Hòa Khánh Bắc", "Liên Chiểu", "Gần ĐH Sư phạm - ĐH Đà Nẵng"),
            ("Hòa Khánh Nam", "Liên Chiểu", "Gần trục Tôn Đức Thắng, Nguyễn Lương Bằng"),
            ("Ngô Thì Nhậm", "Liên Chiểu", "Khu dân cư yên tĩnh, gần chợ Hòa Khánh"),
            ("Phạm Như Xương", "Liên Chiểu", "Tuyến đường sinh viên sầm uất"),
            ("Hoàng Thị Loan", "Liên Chiểu", "Đường lớn, gần cầu vượt Ngã Ba Huế"),
            ("Nguyễn Lương Bằng", "Liên Chiểu", "Gần ĐH Bách khoa, nhiều căn hộ mini"),
        ]
        for name, district, desc in areas:
            conn.execute(
                text("""
                    INSERT INTO khu_vuc (ten_khu_vuc, quan_huyen, mo_ta)
                    VALUES (:name, :district, :desc)
                    ON CONFLICT (ten_khu_vuc) DO NOTHING
                """),
                {"name": name, "district": district, "desc": desc},
            )

        area_ids = dict(
            conn.execute(text("SELECT ten_khu_vuc, id FROM khu_vuc")).fetchall()
        )

        # 2. Tài khoản mẫu: 6 Sinh viên, 6 Chủ trọ, 2 Admin (14 users)
        pw_sv = hash_pw("Sv@123456")
        pw_ct = hash_pw("ChuTro@123")
        pw_ad = hash_pw("Admin@123")

        users = [
            # 6 Sinh viên
            ("Sinh viên 1", "sv1.hoakhanh@example.edu.vn", "0905111001", pw_sv, "student", True),
            ("Sinh viên 2", "sv2.hoakhanh@example.edu.vn", "0905111002", pw_sv, "student", True),
            ("Sinh viên 3", "sv3.hoakhanh@example.edu.vn", "0905111003", pw_sv, "student", True),
            ("Sinh viên 4", "sv4.hoakhanh@example.edu.vn", "0905111004", pw_sv, "student", True),
            ("Sinh viên 5", "sv5.hoakhanh@example.edu.vn", "0905111005", pw_sv, "student", True),
            ("Sinh viên 6", "sv6.hoakhanh@example.edu.vn", "0905111006", pw_sv, "student", True),
            # 6 Chủ trọ
            ("Chủ trọ 1", "chutro1.lienchieu@example.com", "0905222001", pw_ct, "landlord", True),
            ("Chủ trọ 2", "chutro2.lienchieu@example.com", "0905222002", pw_ct, "landlord", True),
            ("Chủ trọ 3", "chutro3.lienchieu@example.com", "0905222003", pw_ct, "landlord", True),
            ("Chủ trọ 4", "chutro4.lienchieu@example.com", "0905222004", pw_ct, "landlord", True),
            ("Chủ trọ 5", "chutro5.lienchieu@example.com", "0905222005", pw_ct, "landlord", True),
            ("Chủ trọ 6", "chutro6.lienchieu@example.com", "0905222006", pw_ct, "landlord", True),
            # 2 Admin
            ("Quản trị viên 1", "admin1.hethong@example.com", "0905333001", pw_ad, "admin", True),
            ("Quản trị viên 2", "admin2.hethong@example.com", "0905333002", pw_ad, "admin", True),
        ]

        for full_name, email, phone, pw_hash, role, active in users:
            conn.execute(
                text("""
                    INSERT INTO users (full_name, email, phone, password_hash, role, is_active)
                    VALUES (:full_name, :email, :phone, :pw_hash, :role, :active)
                    ON CONFLICT (email) DO NOTHING
                """),
                {
                    "full_name": full_name,
                    "email": email,
                    "phone": phone,
                    "pw_hash": pw_hash,
                    "role": role,
                    "active": active,
                },
            )

        sv_ids = [
            r[0]
            for r in conn.execute(
                text("SELECT id FROM users WHERE role = 'student' ORDER BY id")
            ).fetchall()
        ]
        ct_ids = [
            r[0]
            for r in conn.execute(
                text("SELECT id FROM users WHERE role = 'landlord' ORDER BY id")
            ).fetchall()
        ]

        # 3. Phòng trọ mẫu (8 phòng đủ khu vực, giá, trạng thái, duyệt)
        rooms = [
            (ct_ids[0], area_ids["Hòa Khánh Bắc"], "Phòng trọ khép kín gần ĐH Sư phạm", 2400000, 22.0, "18 Ngô Thì Nhậm, Hòa Khánh Bắc", "con_trong", "da_duyet"),
            (ct_ids[1], area_ids["Hòa Khánh Nam"], "Phòng gác lửng mới xây, giờ tự do", 3200000, 30.0, "45 Tôn Đức Thắng, Hòa Khánh Nam", "con_trong", "da_duyet"),
            (ct_ids[2], area_ids["Phạm Như Xương"], "Phòng ban công thoáng, có điều hòa", 2800000, 25.0, "12 Phạm Như Xương, Hòa Khánh Bắc", "con_trong", "da_duyet"),
            (ct_ids[3], area_ids["Ngô Thì Nhậm"], "Phòng giá rẻ cho 1–2 sinh viên", 1900000, 18.0, "82 Ngô Thì Nhậm, Hòa Khánh Bắc", "da_thue", "da_duyet"),
            (ct_ids[4], area_ids["Hoàng Thị Loan"], "Căn hộ mini full nội thất gần cầu vượt", 3800000, 32.0, "105 Hoàng Thị Loan, Liên Chiểu", "con_trong", "da_duyet"),
            (ct_ids[5], area_ids["Nguyễn Lương Bằng"], "Phòng gần ĐH Bách khoa, có chỗ để xe", 2600000, 24.0, "210 Nguyễn Lương Bằng, Liên Chiểu", "con_trong", "da_duyet"),
            (ct_ids[0], area_ids["Phạm Như Xương"], "Phòng mới đăng chờ Admin duyệt", 2300000, 20.0, "34 Phạm Như Xương, Hòa Khánh Bắc", "con_trong", "cho_duyet"),
            (ct_ids[1], area_ids["Hòa Khánh Nam"], "Phòng tầng 2 yên tĩnh chờ kiểm duyệt", 2700000, 23.0, "67 Tôn Đức Thắng, Hòa Khánh Nam", "con_trong", "cho_duyet"),
        ]

        room_ids = []
        for uid, kid, title, price, m2, addr, status, approval_status in rooms:
            existing = conn.execute(
                text("SELECT id FROM phong_tro WHERE tieu_de = :t"), {"t": title}
            ).scalar()
            if existing:
                room_ids.append(existing)
            else:
                rid = conn.execute(
                    text("""
                        INSERT INTO phong_tro (
                            chu_tro_id, khu_vuc_id, tieu_de, gia_thue, dien_tich,
                            dia_chi_chi_tiet, trang_thai_phong, trang_thai_duyet
                        )
                        VALUES (:uid, :kid, :t, :price, :m2, :addr, :st, :ap)
                        RETURNING id
                    """),
                    {
                        "uid": uid,
                        "kid": kid,
                        "t": title,
                        "price": price,
                        "m2": m2,
                        "addr": addr,
                        "st": status,
                        "ap": approval_status,
                    },
                ).scalar_one()
                room_ids.append(rid)

        # 4. Yêu thích (6 bản ghi)
        favorites = [
            (sv_ids[0], room_ids[0]),
            (sv_ids[1], room_ids[1]),
            (sv_ids[2], room_ids[2]),
            (sv_ids[3], room_ids[4]),
            (sv_ids[4], room_ids[5]),
            (sv_ids[5], room_ids[0]),
        ]
        for sid, rid in favorites:
            conn.execute(
                text("""
                    INSERT INTO yeu_thich (sinh_vien_id, phong_tro_id)
                    VALUES (:sid, :rid)
                    ON CONFLICT DO NOTHING
                """),
                {"sid": sid, "rid": rid},
            )

        # 5. Yêu cầu thuê (6 bản ghi đủ 3 trạng thái)
        base_date = date.today()
        requests = [
            (room_ids[0], sv_ids[0], base_date + timedelta(days=1), "Chờ duyệt", "Em muốn xem phòng vào chiều mai ạ."),
            (room_ids[1], sv_ids[1], base_date + timedelta(days=2), "Đã chấp nhận", "Cho em đặt giữ phòng đầu tháng sau."),
            (room_ids[2], sv_ids[2], base_date + timedelta(days=3), "Chờ duyệt", "Phòng còn trống không ạ, em ở 2 người."),
            (room_ids[3], sv_ids[3], base_date + timedelta(days=4), "Đã từ chối", "Em cần dọn vào cuối tuần này."),
            (room_ids[4], sv_ids[4], base_date + timedelta(days=5), "Chờ duyệt", "Cho em hỏi chi phí điện nước bao nhiêu ạ?"),
            (room_ids[5], sv_ids[5], base_date + timedelta(days=6), "Đã chấp nhận", "Em đã xem ảnh, hẹn anh 9h sáng thứ 7."),
        ]
        for rid, sid, visit_date, status, note in requests:
            conn.execute(
                text("""
                    INSERT INTO yeu_cau_thue (phong_tro_id, sinh_vien_id, ngay_xem_du_kien, trang_thai, loi_nhan)
                    SELECT :rid, :sid, :visit_date, :st, :note
                    WHERE NOT EXISTS (
                        SELECT 1 FROM yeu_cau_thue WHERE phong_tro_id = :rid AND sinh_vien_id = :sid
                    )
                """),
                {"rid": rid, "sid": sid, "visit_date": visit_date, "st": status, "note": note},
            )

    print("Seed hoàn tất.")


if __name__ == "__main__":
    run_seed()