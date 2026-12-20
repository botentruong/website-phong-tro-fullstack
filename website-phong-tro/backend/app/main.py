import os, shutil, uuid
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional
import bcrypt
from fastapi import FastAPI, Depends, HTTPException, status, UploadFile, File, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from jose import jwt, JWTError
from pydantic import BaseModel, EmailStr, ConfigDict, Field
from sqlalchemy import create_engine, String, Integer, Boolean, DateTime, ForeignKey, Numeric, Text, UniqueConstraint, CheckConstraint, or_, func
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship, sessionmaker, Session

BASE=Path(__file__).resolve().parent.parent
UPLOAD_DIR=BASE/'uploads'; UPLOAD_DIR.mkdir(exist_ok=True)
DATABASE_URL=os.getenv('DATABASE_URL','sqlite:///./phong_tro.db')
connect_args={'check_same_thread':False} if DATABASE_URL.startswith('sqlite') else {}
engine=create_engine(DATABASE_URL, connect_args=connect_args, pool_pre_ping=True)
SessionLocal=sessionmaker(bind=engine, autoflush=False, autocommit=False)
SECRET_KEY=os.getenv('SECRET_KEY','dev-only-change-this-secret-key-please')
ALGORITHM='HS256'; TOKEN_MINUTES=int(os.getenv('ACCESS_TOKEN_EXPIRE_MINUTES','1440'))
class Base(DeclarativeBase): pass
class User(Base):
    __tablename__='users'
    id:Mapped[int]=mapped_column(primary_key=True); full_name:Mapped[str]=mapped_column(String(120)); email:Mapped[str]=mapped_column(String(150),unique=True,index=True); phone:Mapped[str]=mapped_column(String(20)); password_hash:Mapped[str]=mapped_column(String(255)); role:Mapped[str]=mapped_column(String(20)); is_active:Mapped[bool]=mapped_column(Boolean,default=True); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class KhuVuc(Base):
    __tablename__='khu_vuc'
    id:Mapped[int]=mapped_column(primary_key=True); ten_khu_vuc:Mapped[str]=mapped_column(String(120),unique=True); quan_huyen:Mapped[str]=mapped_column(String(100),default='Quận Liên Chiểu'); mo_ta:Mapped[Optional[str]]=mapped_column(Text,nullable=True)
class PhongTro(Base):
    __tablename__='phong_tro'; __table_args__=(CheckConstraint('gia_thue > 0'),CheckConstraint('dien_tich > 0'),CheckConstraint('tien_coc >= 0'))
    id:Mapped[int]=mapped_column(primary_key=True); chu_tro_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE')); khu_vuc_id:Mapped[int]=mapped_column(ForeignKey('khu_vuc.id',ondelete='RESTRICT')); tieu_de:Mapped[str]=mapped_column(String(200)); dia_chi_chi_tiet:Mapped[str]=mapped_column(String(255)); gia_thue:Mapped[float]=mapped_column(Numeric(12,0)); tien_coc:Mapped[float]=mapped_column(Numeric(12,0),default=0); dien_tich:Mapped[float]=mapped_column(Numeric(6,2)); gia_dien:Mapped[float]=mapped_column(Numeric(10,0),default=3500); gia_nuoc:Mapped[float]=mapped_column(Numeric(10,0),default=15000); tien_ich:Mapped[str]=mapped_column(String(500),default=''); mo_ta:Mapped[Optional[str]]=mapped_column(Text,nullable=True); trang_thai_phong:Mapped[str]=mapped_column(String(20),default='con_trong'); trang_thai_duyet:Mapped[str]=mapped_column(String(20),default='cho_duyet'); ly_do_tu_choi:Mapped[Optional[str]]=mapped_column(String(255),nullable=True); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
    images=relationship('HinhAnhPhong',cascade='all, delete-orphan',back_populates='room'); area=relationship('KhuVuc')
class HinhAnhPhong(Base):
    __tablename__='hinh_anh_phong'
    id:Mapped[int]=mapped_column(primary_key=True); phong_tro_id:Mapped[int]=mapped_column(ForeignKey('phong_tro.id',ondelete='CASCADE')); duong_dan_anh:Mapped[str]=mapped_column(String(255)); la_anh_dai_dien:Mapped[bool]=mapped_column(Boolean,default=False); room=relationship('PhongTro',back_populates='images')
class YeuCauThue(Base):
    __tablename__='yeu_cau_thue'
    id:Mapped[int]=mapped_column(primary_key=True); phong_tro_id:Mapped[int]=mapped_column(ForeignKey('phong_tro.id',ondelete='CASCADE')); sinh_vien_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE')); ngay_xem_du_kien:Mapped[str]=mapped_column(String(50)); loi_nhan:Mapped[Optional[str]]=mapped_column(Text,nullable=True); trang_thai:Mapped[str]=mapped_column(String(20),default='cho_xac_nhan'); created_at:Mapped[datetime]=mapped_column(DateTime,default=datetime.utcnow)
class YeuThich(Base):
    __tablename__='yeu_thich'; __table_args__=(UniqueConstraint('sinh_vien_id','phong_tro_id',name='uq_favorite'),)
    id:Mapped[int]=mapped_column(primary_key=True); sinh_vien_id:Mapped[int]=mapped_column(ForeignKey('users.id',ondelete='CASCADE')); phong_tro_id:Mapped[int]=mapped_column(ForeignKey('phong_tro.id',ondelete='CASCADE'))
Base.metadata.create_all(engine)
def db():
    s=SessionLocal()
    try: yield s
    finally: s.close()
def hash_pw(p): return bcrypt.hashpw(p.encode(),bcrypt.gensalt(rounds=12)).decode()
def verify_pw(p,h):
    try:return bcrypt.checkpw(p.encode(),h.encode())
    except Exception:return False
def token(u): return jwt.encode({'sub':str(u.id),'role':u.role,'exp':datetime.now(timezone.utc)+timedelta(minutes=TOKEN_MINUTES)},SECRET_KEY,algorithm=ALGORITHM)
def current_user(t:str=Depends(lambda:None),s:Session=Depends(db)): return None
from fastapi.security import OAuth2PasswordBearer
oauth=OAuth2PasswordBearer(tokenUrl='/api/auth/login',auto_error=False)
def user_dep(t:Optional[str]=Depends(oauth),s:Session=Depends(db)):
    if not t: raise HTTPException(401,'Vui lòng đăng nhập')
    try: uid=int(jwt.decode(t,SECRET_KEY,algorithms=[ALGORITHM])['sub'])
    except Exception: raise HTTPException(401,'Phiên đăng nhập không hợp lệ')
    u=s.get(User,uid)
    if not u or not u.is_active: raise HTTPException(401,'Tài khoản không hoạt động')
    return u
def roles(*allowed):
    def check(u:User=Depends(user_dep)):
        if u.role not in allowed: raise HTTPException(403,'Bạn không có quyền thực hiện chức năng này')
        return u
    return check
class Register(BaseModel): full_name:str=Field(min_length=2,max_length=120); email:EmailStr; phone:str; password:str=Field(min_length=6); role:str='student'
class Login(BaseModel): email:EmailStr; password:str
class RoomIn(BaseModel): khu_vuc_id:int; tieu_de:str; dia_chi_chi_tiet:str; gia_thue:float=Field(gt=0); tien_coc:float=Field(ge=0,default=0); dien_tich:float=Field(gt=0); gia_dien:float=Field(ge=0,default=3500); gia_nuoc:float=Field(ge=0,default=15000); tien_ich:str=''; mo_ta:Optional[str]=None
class BookingIn(BaseModel): phong_tro_id:int; ngay_xem_du_kien:str; loi_nhan:Optional[str]=None
class BookingUpdate(BaseModel): trang_thai:str
class Moderate(BaseModel): trang_thai_duyet:str; ly_do_tu_choi:Optional[str]=None
class AreaIn(BaseModel): ten_khu_vuc:str; quan_huyen:str='Quận Liên Chiểu'; mo_ta:Optional[str]=None
class StatusIn(BaseModel): is_active:bool
class Out(BaseModel): model_config=ConfigDict(from_attributes=True)
def user_json(u):return {'id':u.id,'full_name':u.full_name,'email':u.email,'phone':u.phone,'role':u.role,'is_active':u.is_active}
def room_json(r,s):
    area=s.get(KhuVuc,r.khu_vuc_id); owner=s.get(User,r.chu_tro_id)
    return {'id':r.id,'tieu_de':r.tieu_de,'dia_chi_chi_tiet':r.dia_chi_chi_tiet,'gia_thue':float(r.gia_thue),'tien_coc':float(r.tien_coc),'dien_tich':float(r.dien_tich),'gia_dien':float(r.gia_dien),'gia_nuoc':float(r.gia_nuoc),'tien_ich':r.tien_ich,'mo_ta':r.mo_ta,'trang_thai_phong':r.trang_thai_phong,'trang_thai_duyet':r.trang_thai_duyet,'ly_do_tu_choi':r.ly_do_tu_choi,'created_at':r.created_at.isoformat(),'khu_vuc':{'id':area.id,'ten_khu_vuc':area.ten_khu_vuc,'quan_huyen':area.quan_huyen},'chu_tro':{'id':owner.id,'full_name':owner.full_name,'phone':owner.phone},'images':[{'id':i.id,'url':i.duong_dan_anh,'is_cover':i.la_anh_dai_dien} for i in r.images]}
def booking_json(b,s):
    room=s.get(PhongTro,b.phong_tro_id); student=s.get(User,b.sinh_vien_id)
    return {'id':b.id,'phong_tro_id':b.phong_tro_id,'room_title':room.tieu_de if room else '', 'sinh_vien':user_json(student) if student else {},'ngay_xem_du_kien':b.ngay_xem_du_kien,'loi_nhan':b.loi_nhan,'trang_thai':b.trang_thai,'created_at':b.created_at.isoformat()}
app=FastAPI(title='Trọ Tốt Đà Nẵng API',version='1.0.0',description='Website quản lý phòng trọ sinh viên - React + FastAPI')
app.add_middleware(CORSMiddleware,allow_origins=os.getenv('CORS_ORIGINS','http://localhost:5173').split(','),allow_credentials=True,allow_methods=['*'],allow_headers=['*'])
app.mount('/uploads',StaticFiles(directory=str(UPLOAD_DIR)),name='uploads')
@app.get('/api/health')
def health():return {'status':'ok','service':'tro-tot-api'}
@app.post('/api/auth/register',status_code=201)
def register(data:Register,s:Session=Depends(db)):
    if data.role not in ('student','landlord'):raise HTTPException(400,'Vai trò không hợp lệ')
    if s.query(User).filter_by(email=data.email).first():raise HTTPException(400,'Email đã được sử dụng')
    u=User(full_name=data.full_name,email=data.email,phone=data.phone,password_hash=hash_pw(data.password),role=data.role);s.add(u);s.commit();s.refresh(u);return {'access_token':token(u),'token_type':'bearer','user':user_json(u)}
@app.post('/api/auth/login')
def login(data:Login,s:Session=Depends(db)):
    u=s.query(User).filter_by(email=data.email).first()
    if not u or not verify_pw(data.password,u.password_hash):raise HTTPException(401,'Email hoặc mật khẩu không chính xác')
    if not u.is_active:raise HTTPException(403,'Tài khoản đã bị khóa')
    return {'access_token':token(u),'token_type':'bearer','user':user_json(u)}
@app.get('/api/auth/me')
def me(u:User=Depends(user_dep)):return user_json(u)
@app.get('/api/rooms/khu-vuc')
def areas(s:Session=Depends(db)):return [{'id':a.id,'ten_khu_vuc':a.ten_khu_vuc,'quan_huyen':a.quan_huyen,'mo_ta':a.mo_ta} for a in s.query(KhuVuc).order_by(KhuVuc.ten_khu_vuc).all()]
@app.get('/api/rooms')
def list_rooms(keyword:Optional[str]=None,khu_vuc_id:Optional[int]=None,min_price:Optional[float]=None,max_price:Optional[float]=None,min_area:Optional[float]=None,con_trong:bool=False,sort:str='newest',s:Session=Depends(db)):
    q=s.query(PhongTro).filter(PhongTro.trang_thai_duyet=='da_duyet')
    if keyword:q=q.filter(or_(PhongTro.tieu_de.ilike(f'%{keyword}%'),PhongTro.dia_chi_chi_tiet.ilike(f'%{keyword}%'),PhongTro.tien_ich.ilike(f'%{keyword}%')))
    if khu_vuc_id:q=q.filter(PhongTro.khu_vuc_id==khu_vuc_id)
    if min_price is not None:q=q.filter(PhongTro.gia_thue>=min_price)
    if max_price is not None:q=q.filter(PhongTro.gia_thue<=max_price)
    if min_area is not None:q=q.filter(PhongTro.dien_tich>=min_area)
    if con_trong:q=q.filter(PhongTro.trang_thai_phong=='con_trong')
    q=q.order_by(PhongTro.gia_thue.asc() if sort=='price_asc' else PhongTro.gia_thue.desc() if sort=='price_desc' else PhongTro.dien_tich.desc() if sort=='area_desc' else PhongTro.created_at.desc())
    return [room_json(r,s) for r in q.all()]
@app.get('/api/rooms/my/list')
def my_rooms(u:User=Depends(roles('landlord')),s:Session=Depends(db)):return [room_json(r,s) for r in s.query(PhongTro).filter_by(chu_tro_id=u.id).order_by(PhongTro.created_at.desc()).all()]
@app.get('/api/rooms/{room_id}')
def room_detail(room_id:int,s:Session=Depends(db)):
    r=s.get(PhongTro,room_id)
    if not r or r.trang_thai_duyet!='da_duyet':raise HTTPException(404,'Không tìm thấy phòng trọ')
    return room_json(r,s)
@app.post('/api/rooms',status_code=201)
def create_room(data:RoomIn,u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    if not s.get(KhuVuc,data.khu_vuc_id):raise HTTPException(400,'Khu vực không tồn tại')
    r=PhongTro(**data.model_dump(),chu_tro_id=u.id,trang_thai_duyet='cho_duyet');s.add(r);s.commit();s.refresh(r);return room_json(r,s)
def own_room(room_id,u,s):
    r=s.get(PhongTro,room_id)
    if not r:raise HTTPException(404,'Không tìm thấy phòng')
    if r.chu_tro_id!=u.id and u.role!='admin':raise HTTPException(403,'Bạn không sở hữu bài đăng này')
    return r
@app.post('/api/rooms/{room_id}/images')
def upload_images(room_id:int,files:list[UploadFile]=File(...),u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    r=own_room(room_id,u,s);out=[]
    for f in files:
        if not f.content_type or not f.content_type.startswith('image/'):raise HTTPException(400,'Chỉ chấp nhận tệp hình ảnh')
        ext=Path(f.filename or '').suffix.lower()[:8] or '.jpg';name=f'{uuid.uuid4().hex}{ext}';dest=UPLOAD_DIR/name
        with dest.open('wb') as w:shutil.copyfileobj(f.file,w)
        im=HinhAnhPhong(phong_tro_id=r.id,duong_dan_anh=f'/uploads/{name}',la_anh_dai_dien=(len(r.images)==0 and len(out)==0));s.add(im);out.append({'url':f'/uploads/{name}'})
    s.commit();return {'uploaded':len(out),'images':out}
@app.put('/api/rooms/{room_id}')
def update_room(room_id:int,data:RoomIn,u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    r=own_room(room_id,u,s)
    for k,v in data.model_dump().items():setattr(r,k,v)
    if r.trang_thai_duyet=='tu_choi':r.trang_thai_duyet='cho_duyet';r.ly_do_tu_choi=None
    s.commit();s.refresh(r);return room_json(r,s)
@app.patch('/api/rooms/{room_id}/status')
def room_status(room_id:int,trang_thai_phong:str=Query(...),u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    if trang_thai_phong not in ('con_trong','da_thue'):raise HTTPException(400,'Trạng thái không hợp lệ')
    r=own_room(room_id,u,s);r.trang_thai_phong=trang_thai_phong;s.commit();return {'message':'Đã cập nhật trạng thái','trang_thai_phong':r.trang_thai_phong}
@app.patch('/api/rooms/{room_id}/images/{image_id}/cover')
def cover_image(room_id:int,image_id:int,u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    r=own_room(room_id,u,s);im=s.get(HinhAnhPhong,image_id)
    if not im or im.phong_tro_id!=r.id:raise HTTPException(404,'Không tìm thấy ảnh')
    for x in r.images:x.la_anh_dai_dien=(x.id==image_id)
    s.commit();return {'message':'Đã chọn ảnh bìa'}
@app.delete('/api/rooms/{room_id}/images/{image_id}')
def delete_image(room_id:int,image_id:int,u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    r=own_room(room_id,u,s);im=s.get(HinhAnhPhong,image_id)
    if not im or im.phong_tro_id!=r.id:raise HTTPException(404,'Không tìm thấy ảnh')
    was=im.la_anh_dai_dien;s.delete(im);s.flush()
    if was and r.images:r.images[0].la_anh_dai_dien=True
    s.commit();return {'message':'Đã xóa ảnh'}
@app.delete('/api/rooms/{room_id}')
def delete_room(room_id:int,u:User=Depends(user_dep),s:Session=Depends(db)):
    r=own_room(room_id,u,s);s.delete(r);s.commit();return {'message':'Đã xóa bài đăng'}
@app.post('/api/bookings',status_code=201)
def create_booking(data:BookingIn,u:User=Depends(roles('student')),s:Session=Depends(db)):
    r=s.get(PhongTro,data.phong_tro_id)
    if not r or r.trang_thai_duyet!='da_duyet' or r.trang_thai_phong!='con_trong':raise HTTPException(400,'Phòng hiện không nhận lịch xem')
    b=YeuCauThue(**data.model_dump(),sinh_vien_id=u.id);s.add(b);s.commit();s.refresh(b);return booking_json(b,s)
@app.get('/api/bookings/my')
def my_bookings(u:User=Depends(roles('student')),s:Session=Depends(db)):return [booking_json(b,s) for b in s.query(YeuCauThue).filter_by(sinh_vien_id=u.id).order_by(YeuCauThue.created_at.desc()).all()]
@app.get('/api/bookings/landlord')
def landlord_bookings(u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    ids=[r.id for r in s.query(PhongTro.id).filter_by(chu_tro_id=u.id).all()]
    return [booking_json(b,s) for b in s.query(YeuCauThue).filter(YeuCauThue.phong_tro_id.in_(ids)).order_by(YeuCauThue.created_at.desc()).all()]
@app.patch('/api/bookings/{booking_id}')
def update_booking(booking_id:int,data:BookingUpdate,u:User=Depends(roles('landlord')),s:Session=Depends(db)):
    b=s.get(YeuCauThue,booking_id);r=s.get(PhongTro,b.phong_tro_id) if b else None
    if not b:raise HTTPException(404,'Không tìm thấy lịch hẹn')
    if not r or r.chu_tro_id!=u.id:raise HTTPException(403,'Không có quyền xử lý lịch hẹn này')
    if data.trang_thai not in ('da_xac_nhan','tu_choi'):raise HTTPException(400,'Trạng thái không hợp lệ')
    b.trang_thai=data.trang_thai;s.commit();return booking_json(b,s)
@app.get('/api/favorites/my')
def my_favorites(u:User=Depends(roles('student')),s:Session=Depends(db)):
    ids=[x.phong_tro_id for x in s.query(YeuThich).filter_by(sinh_vien_id=u.id).all()]
    return [room_json(r,s) for r in s.query(PhongTro).filter(PhongTro.id.in_(ids),PhongTro.trang_thai_duyet=='da_duyet').all()]
@app.post('/api/favorites/{room_id}')
def add_favorite(room_id:int,u:User=Depends(roles('student')),s:Session=Depends(db)):
    r=s.get(PhongTro,room_id)
    if not r or r.trang_thai_duyet!='da_duyet':raise HTTPException(404,'Không tìm thấy phòng')
    if not s.query(YeuThich).filter_by(sinh_vien_id=u.id,phong_tro_id=room_id).first():s.add(YeuThich(sinh_vien_id=u.id,phong_tro_id=room_id));s.commit()
    return {'message':'Đã lưu phòng yêu thích'}
@app.delete('/api/favorites/{room_id}')
def remove_favorite(room_id:int,u:User=Depends(roles('student')),s:Session=Depends(db)):
    x=s.query(YeuThich).filter_by(sinh_vien_id=u.id,phong_tro_id=room_id).first()
    if x:s.delete(x);s.commit()
    return {'message':'Đã bỏ lưu phòng'}
@app.get('/api/admin/stats')
def admin_stats(u:User=Depends(roles('admin')),s:Session=Depends(db)):
    return {'users':s.query(User).count(),'rooms':s.query(PhongTro).count(),'available':s.query(PhongTro).filter_by(trang_thai_phong='con_trong',trang_thai_duyet='da_duyet').count(),'pending':s.query(PhongTro).filter_by(trang_thai_duyet='cho_duyet').count(),'bookings':s.query(YeuCauThue).count(),'by_area':[{'name':a.ten_khu_vuc,'count':s.query(PhongTro).filter_by(khu_vuc_id=a.id,trang_thai_duyet='da_duyet').count()} for a in s.query(KhuVuc).all()]}
@app.get('/api/admin/rooms')
def admin_rooms(status_filter:Optional[str]=None,u:User=Depends(roles('admin')),s:Session=Depends(db)):
    q=s.query(PhongTro)
    if status_filter:q=q.filter_by(trang_thai_duyet=status_filter)
    return [room_json(r,s) for r in q.order_by(PhongTro.created_at.desc()).all()]
@app.patch('/api/admin/rooms/{room_id}/moderate')
def moderate(room_id:int,data:Moderate,u:User=Depends(roles('admin')),s:Session=Depends(db)):
    r=s.get(PhongTro,room_id)
    if not r:raise HTTPException(404,'Không tìm thấy bài đăng')
    if data.trang_thai_duyet not in ('da_duyet','tu_choi'):raise HTTPException(400,'Trạng thái duyệt không hợp lệ')
    if data.trang_thai_duyet=='tu_choi' and not (data.ly_do_tu_choi or '').strip():raise HTTPException(400,'Vui lòng nhập lý do từ chối')
    r.trang_thai_duyet=data.trang_thai_duyet;r.ly_do_tu_choi=data.ly_do_tu_choi if data.trang_thai_duyet=='tu_choi' else None;s.commit();return room_json(r,s)
@app.get('/api/admin/users')
def admin_users(u:User=Depends(roles('admin')),s:Session=Depends(db)):return [user_json(x) for x in s.query(User).order_by(User.created_at.desc()).all()]
@app.patch('/api/admin/users/{user_id}/status')
def user_status(user_id:int,data:StatusIn,u:User=Depends(roles('admin')),s:Session=Depends(db)):
    x=s.get(User,user_id)
    if not x:raise HTTPException(404,'Không tìm thấy người dùng')
    if x.id==u.id:raise HTTPException(400,'Không thể tự khóa tài khoản đang sử dụng')
    x.is_active=data.is_active;s.commit();return user_json(x)
@app.post('/api/admin/khu-vuc',status_code=201)
def add_area(data:AreaIn,u:User=Depends(roles('admin')),s:Session=Depends(db)):
    if s.query(KhuVuc).filter_by(ten_khu_vuc=data.ten_khu_vuc).first():raise HTTPException(400,'Khu vực đã tồn tại')
    a=KhuVuc(**data.model_dump());s.add(a);s.commit();s.refresh(a);return {'id':a.id,'ten_khu_vuc':a.ten_khu_vuc,'quan_huyen':a.quan_huyen,'mo_ta':a.mo_ta}
