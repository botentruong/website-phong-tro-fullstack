from app.main import SessionLocal, User, KhuVuc, PhongTro, HinhAnhPhong, hash_pw
s=SessionLocal()
if not s.query(User).first():
    admin=User(full_name='Quản trị viên',email='admin@phongtro.vn',phone='0905000000',password_hash=hash_pw('123456'),role='admin')
    landlord=User(full_name='Nguyễn Thị Lan',email='chutro.lan@phongtro.vn',phone='0905123456',password_hash=hash_pw('123456'),role='landlord')
    student=User(full_name='Nguyễn Hữu Trường',email='truong.sv@ued.udn.vn',phone='0905111222',password_hash=hash_pw('123456'),role='student')
    s.add_all([admin,landlord,student]);s.flush()
    names=['Hòa Khánh Bắc','Hòa Khánh Nam','Hòa Minh','Thanh Khê Tây','Mỹ An','Hải Châu']
    areas=[]
    for n in names:
        a=KhuVuc(ten_khu_vuc=n,quan_huyen='Quận Liên Chiểu' if 'Hòa' in n else 'Đà Nẵng');s.add(a);areas.append(a)
    s.flush()
    samples=[('Phòng studio mới, full nội thất','Đường Ngô Sĩ Liên',2300000,22,0),('Phòng thoáng gần Đại học Sư phạm','Kiệt 45 Tôn Đức Thắng',1700000,18,0),('Căn hộ mini có ban công','Đường Nguyễn Lương Bằng',3100000,30,1),('Phòng trọ sạch sẽ, giờ giấc tự do','Đường Phạm Như Xương',1450000,16,2),('Phòng có gác, an ninh tốt','Đường Hà Huy Tập',2000000,20,3),('Studio tiện nghi gần biển','Đường Lê Văn Hiến',3200000,28,4)]
    for title,address,price,area,idx in samples:
        r=PhongTro(chu_tro_id=landlord.id,khu_vuc_id=areas[idx].id,tieu_de=title,dia_chi_chi_tiet=address+', Đà Nẵng',gia_thue=price,tien_coc=price,dien_tich=area,gia_dien=3500,gia_nuoc=15000,tien_ich='Wi-Fi, Máy lạnh, Chỗ để xe',mo_ta='Không gian sạch sẽ, thoáng mát. Phù hợp sinh viên, có thể đến xem trực tiếp.',trang_thai_duyet='da_duyet')
        s.add(r)
    s.commit()
s.close();print('Seed hoàn tất. Demo: admin@phongtro.vn / chutro.lan@phongtro.vn / truong.sv@ued.udn.vn — mật khẩu 123456')
