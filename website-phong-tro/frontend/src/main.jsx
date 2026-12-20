import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Route, Routes, useLocation, useNavigate, useParams } from "react-router-dom";
import axios from "axios";
import { Navbar, Footer } from "./components/Layout";
import { HeroSection, RoomCard } from "./components/HomeUI";
import "./style.css";

const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

const api = axios.create({ baseURL: API_URL });
api.interceptors.request.use((config) => {
  const token = localStorage.getItem("trosv_token");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

const AuthContext = createContext(null);
const useAuth = () => useContext(AuthContext);

function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    try {
      return JSON.parse(localStorage.getItem("trosv_user") || "null");
    } catch {
      return null;
    }
  });

  const saveSession = (token, profile) => {
    localStorage.setItem("trosv_token", token);
    localStorage.setItem("trosv_user", JSON.stringify(profile));
    setUser(profile);
  };

  const login = async (email, password) => {
    const res = await api.post("/api/auth/login", { email, password });
    const token = res.data.access_token;
    localStorage.setItem("trosv_token", token);
    const me = await api.get("/api/auth/me");
    saveSession(token, me.data);
    return me.data;
  };

  const register = async (payload) => {
    const res = await api.post("/api/auth/register", payload);
    return res.data;
  };

  const logout = () => {
    localStorage.removeItem("trosv_token");
    localStorage.removeItem("trosv_user");
    setUser(null);
  };

  useEffect(() => {
    const token = localStorage.getItem("trosv_token");
    if (!token) return;
    api
      .get("/api/auth/me")
      .then((res) => {
        localStorage.setItem("trosv_user", JSON.stringify(res.data));
        setUser(res.data);
      })
      .catch(() => logout());
  }, []);

  const value = useMemo(() => ({ user, login, register, logout }), [user]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

function normalizeImageUrl(path) {
  if (!path) return "";
  if (path.startsWith("http://") || path.startsWith("https://")) return path;
  return `${API_URL}${path.startsWith("/") ? "" : "/"}${path}`;
}

function HomePage() {
  const { user } = useAuth();
  const navigate = useNavigate();

  const [rooms, setRooms] = useState([]);
  const [areas, setAreas] = useState([]);
  const [favIds, setFavIds] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({
    keyword: "",
    khu_vuc_id: "",
    max_price: "",
    min_area: "",
    only_available: false,
    sort: "newest",
  });

  useEffect(() => {
    api
      .get("/api/rooms/khu-vuc")
      .then((res) => setAreas(res.data || []))
      .catch(() => setAreas([]));
  }, []);

  useEffect(() => {
    let active = true;
    setLoading(true);
    const params = {};
    if (filters.keyword.trim()) params.keyword = filters.keyword.trim();
    if (filters.khu_vuc_id) params.khu_vuc_id = filters.khu_vuc_id;
    if (filters.max_price) params.max_price = filters.max_price;
    if (filters.min_area) params.min_area = filters.min_area;
    if (filters.only_available) params.only_available = true;
    if (filters.sort) params.sort = filters.sort;

    api
      .get("/api/rooms", { params })
      .then((res) => {
        if (!active) return;
        const list = (res.data || []).map((r) => ({
          ...r,
          anh_dai_dien: normalizeImageUrl(
            r.anh_dai_dien || r.images?.find((i) => i.la_anh_dai_dien)?.duong_dan_anh || r.images?.[0]?.duong_dan_anh
          ),
        }));
        setRooms(list);
      })
      .catch(() => {
        if (active) setRooms([]);
      })
      .finally(() => {
        if (active) setLoading(false);
      });

    return () => {
      active = false;
    };
  }, [filters]);

  useEffect(() => {
    if (user?.role !== "student") {
      setFavIds([]);
      return;
    }
    api
      .get("/api/favorites/my")
      .then((res) => setFavIds((res.data || []).map((x) => x.phong_tro_id || x.id)))
      .catch(() => setFavIds([]));
  }, [user]);

  const toggleFav = async (roomId) => {
    if (!user) {
      navigate("/auth");
      return;
    }
    if (user.role !== "student") return;

    const exists = favIds.includes(roomId);
    try {
      if (exists) {
        await api.delete(`/api/favorites/${roomId}`);
        setFavIds((prev) => prev.filter((id) => id !== roomId));
      } else {
        await api.post(`/api/favorites/${roomId}`);
        setFavIds((prev) => [...prev, roomId]);
      }
    } catch {
      // Bỏ qua nếu thao tác bị từ chối
    }
  };

  const availableCount = rooms.filter((r) => r.trang_thai_phong === "con_trong").length;

  return (
    <div>
      <HeroSection
        totalRooms={rooms.length}
        availableRooms={availableCount}
        totalAreas={areas.length}
      />

      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
        <div className="flex flex-wrap gap-2">
          <button
            onClick={() => setFilters((f) => ({ ...f, khu_vuc_id: "" }))}
            className={`px-3.5 py-1.5 rounded-full text-sm font-medium transition ${
              filters.khu_vuc_id === ""
                ? "bg-teal-700 text-white"
                : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-100"
            }`}
          >
            Tất cả khu vực
          </button>
          {areas.map((area) => (
            <button
              key={area.id}
              onClick={() => setFilters((f) => ({ ...f, khu_vuc_id: String(area.id) }))}
              className={`px-3.5 py-1.5 rounded-full text-sm font-medium transition ${
                String(filters.khu_vuc_id) === String(area.id)
                  ? "bg-teal-700 text-white"
                  : "bg-white border border-slate-200 text-slate-700 hover:bg-slate-100"
              }`}
            >
              {area.ten_khu_vuc}
            </button>
          ))}
        </div>

        <div className="card-surface p-4 grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-6 gap-3 items-center">
          <input
            value={filters.keyword}
            onChange={(e) => setFilters((f) => ({ ...f, keyword: e.target.value }))}
            placeholder="Tìm theo đường, kiệt, tiêu đề, tiện ích..."
            className="lg:col-span-2 px-3.5 py-2 rounded-xl border border-slate-200 text-sm focus:outline-none focus:ring-2 focus:ring-teal-500"
          />
          <select
            value={filters.khu_vuc_id}
            onChange={(e) => setFilters((f) => ({ ...f, khu_vuc_id: e.target.value }))}
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm bg-white"
          >
            <option value="">Tất cả khu vực Đà Nẵng</option>
            {areas.map((a) => (
              <option key={a.id} value={a.id}>
                {a.ten_khu_vuc}
              </option>
            ))}
          </select>
          <select
            value={filters.max_price}
            onChange={(e) => setFilters((f) => ({ ...f, max_price: e.target.value }))}
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm bg-white"
          >
            <option value="">Tất cả mức giá</option>
            <option value="2000000">Dưới 2 triệu</option>
            <option value="3000000">Dưới 3 triệu</option>
            <option value="4000000">Dưới 4 triệu</option>
          </select>
          <select
            value={filters.min_area}
            onChange={(e) => setFilters((f) => ({ ...f, min_area: e.target.value }))}
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm bg-white"
          >
            <option value="">Diện tích bất kỳ</option>
            <option value="18">Từ 18 m²</option>
            <option value="25">Từ 25 m²</option>
            <option value="30">Từ 30 m²</option>
          </select>
          <button
            onClick={() =>
              setFilters({
                keyword: "",
                khu_vuc_id: "",
                max_price: "",
                min_area: "",
                only_available: false,
                sort: "newest",
              })
            }
            className="px-3 py-2 rounded-xl border border-slate-200 text-sm font-medium text-slate-600 hover:bg-slate-50"
          >
            Đặt lại bộ lọc
          </button>
        </div>

        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="text-lg font-bold text-slate-900">
            Danh sách phòng trọ ({rooms.length} kết quả)
          </h2>
          <label className="inline-flex items-center gap-2 text-sm text-slate-700 cursor-pointer">
            <input
              type="checkbox"
              checked={filters.only_available}
              onChange={(e) => setFilters((f) => ({ ...f, only_available: e.target.checked }))}
              className="rounded border-slate-300 text-teal-600 focus:ring-teal-500"
            />
            Chỉ hiển thị phòng còn trống
          </label>
        </div>

        {loading ? (
          <div className="card-surface p-10 text-center text-slate-500">Đang tải danh sách phòng...</div>
        ) : rooms.length === 0 ? (
          <div className="card-surface p-10 text-center text-slate-500">
            Không tìm thấy phòng phù hợp với bộ lọc hiện tại.
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            {rooms.map((room) => (
              <RoomCard
                key={room.id}
                room={room}
                isFav={favIds.includes(room.id)}
                onToggleFav={toggleFav}
                onSelect={(item) => navigate(`/room/${item.id}`)}
              />
            ))}
          </div>
        )}
      </div>
    </div>
  );
}

function RoomDetail() {
  const { id } = useParams();
  const { user } = useAuth();
  const [room, setRoom] = useState(null);
  const [visitDate, setVisitDate] = useState("");
  const [note, setNote] = useState("");
  const [message, setMessage] = useState("");

  useEffect(() => {
    api
      .get(`/api/rooms/${id}`)
      .then((res) => setRoom(res.data))
      .catch(() => setRoom(null));
  }, [id]);

  const submitBooking = async (e) => {
    e.preventDefault();
    setMessage("");
    try {
      await api.post("/api/bookings", {
        phong_tro_id: Number(id),
        ngay_xem_du_kien: visitDate,
        loi_nhan: note,
      });
      setMessage("Đã gửi yêu cầu đặt lịch hẹn xem phòng.");
      setVisitDate("");
      setNote("");
    } catch (err) {
      setMessage(err.response?.data?.detail || "Không thể gửi lịch hẹn.");
    }
  };

  if (!room) {
    return (
      <div className="max-w-4xl mx-auto px-4 py-12">
        <div className="card-surface p-8 text-center text-slate-500">Đang tải chi tiết phòng...</div>
      </div>
    );
  }

  const gallery = room.images?.length ? room.images : [];

  return (
    <div className="max-w-5xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <div className="card-surface overflow-hidden">
        {gallery.length > 0 && (
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-2 p-2 bg-slate-100">
            {gallery.map((img) => (
              <img
                key={img.id || img.duong_dan_anh}
                src={normalizeImageUrl(img.duong_dan_anh)}
                alt={room.tieu_de}
                className="w-full h-64 object-cover rounded-xl"
              />
            ))}
          </div>
        )}
        <div className="p-6 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <h1 className="text-2xl font-bold text-slate-900">{room.tieu_de}</h1>
            <span className="px-3 py-1 rounded-full text-xs font-semibold bg-emerald-50 text-emerald-700">
              {room.trang_thai_phong === "con_trong" ? "Còn trống" : "Đã thuê"}
            </span>
          </div>
          <p className="text-sm text-slate-600">📍 {room.dia_chi_chi_tiet}</p>
          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3">
            <div className="p-3 rounded-xl bg-teal-50">
              <div className="text-xs text-teal-700">Giá thuê / tháng</div>
              <div className="font-bold text-teal-900">{Number(room.gia_thue).toLocaleString("vi-VN")} đ</div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50">
              <div className="text-xs text-slate-500">Tiền cọc</div>
              <div className="font-bold text-slate-800">{Number(room.tien_coc || 0).toLocaleString("vi-VN")} đ</div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50">
              <div className="text-xs text-slate-500">Diện tích</div>
              <div className="font-bold text-slate-800">{room.dien_tich} m²</div>
            </div>
            <div className="p-3 rounded-xl bg-slate-50">
              <div className="text-xs text-slate-500">Điện / Nước</div>
              <div className="font-bold text-slate-800">
                {Number(room.gia_dien || 3500).toLocaleString("vi-VN")} / {Number(room.gia_nuoc || 15000).toLocaleString("vi-VN")}
              </div>
            </div>
          </div>
          {room.mo_ta && <p className="text-sm text-slate-700 leading-relaxed">{room.mo_ta}</p>}
        </div>
      </div>

      {user?.role === "student" && (
        <form onSubmit={submitBooking} className="card-surface p-6 space-y-4">
          <h2 className="text-lg font-bold text-slate-900">Đặt lịch hẹn xem phòng trực tiếp</h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <input
              type="datetime-local"
              required
              value={visitDate}
              onChange={(e) => setVisitDate(e.target.value)}
              className="px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
            />
            <input
              value={note}
              onChange={(e) => setNote(e.target.value)}
              placeholder="Lời nhắn cho chủ trọ..."
              className="px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
            />
          </div>
          <button
            type="submit"
            className="px-5 py-2.5 rounded-xl bg-teal-700 text-white text-sm font-semibold hover:bg-teal-800"
          >
            Gửi yêu cầu đặt lịch
          </button>
          {message && <p className="text-sm text-teal-700 font-medium">{message}</p>}
        </form>
      )}
    </div>
  );
}

function AuthPage() {
  const { login, register } = useAuth();
  const navigate = useNavigate();
  const [mode, setMode] = useState("login");
  const [form, setForm] = useState({
    full_name: "",
    email: "",
    phone: "",
    password: "",
    role: "student",
  });
  const [error, setError] = useState("");

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    try {
      if (mode === "login") {
        const profile = await login(form.email, form.password);
        if (profile.role === "admin") navigate("/admin");
        else if (profile.role === "landlord") navigate("/landlord");
        else navigate("/student");
      } else {
        await register(form);
        setMode("login");
        setError("Đăng ký thành công. Hãy đăng nhập.");
      }
    } catch (err) {
      setError(err.response?.data?.detail || "Xác thực thất bại.");
    }
  };

  return (
    <div className="max-w-md mx-auto px-4 py-12">
      <form onSubmit={handleSubmit} className="card-surface p-6 space-y-4">
        <h1 className="text-xl font-bold text-slate-900">
          {mode === "login" ? "Đăng nhập TrọSV Đà Nẵng" : "Đăng ký tài khoản mới"}
        </h1>
        {mode === "register" && (
          <>
            <input
              required
              value={form.full_name}
              onChange={(e) => setForm((f) => ({ ...f, full_name: e.target.value }))}
              placeholder="Họ và tên"
              className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
            />
            <input
              required
              value={form.phone}
              onChange={(e) => setForm((f) => ({ ...f, phone: e.target.value }))}
              placeholder="Số điện thoại"
              className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
            />
            <select
              value={form.role}
              onChange={(e) => setForm((f) => ({ ...f, role: e.target.value }))}
              className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm bg-white"
            >
              <option value="student">Sinh viên</option>
              <option value="landlord">Chủ trọ</option>
            </select>
          </>
        )}
        <input
          type="email"
          required
          value={form.email}
          onChange={(e) => setForm((f) => ({ ...f, email: e.target.value }))}
          placeholder="Email"
          className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
        />
        <input
          type="password"
          required
          value={form.password}
          onChange={(e) => setForm((f) => ({ ...f, password: e.target.value }))}
          placeholder="Mật khẩu"
          className="w-full px-3.5 py-2 rounded-xl border border-slate-200 text-sm"
        />
        {error && <p className="text-sm text-rose-600">{error}</p>}
        <button
          type="submit"
          className="w-full py-2.5 rounded-xl bg-teal-700 text-white text-sm font-semibold hover:bg-teal-800"
        >
          {mode === "login" ? "Đăng nhập" : "Đăng ký"}
        </button>
        <button
          type="button"
          onClick={() => setMode((m) => (m === "login" ? "register" : "login"))}
          className="w-full text-xs text-teal-700 hover:underline"
        >
          {mode === "login" ? "Chưa có tài khoản? Đăng ký ngay" : "Đã có tài khoản? Đăng nhập"}
        </button>
      </form>
    </div>
  );
}

function Dashboard() {
  const { user } = useAuth();
  const [favorites, setFavorites] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [myRooms, setMyRooms] = useState([]);
  const [stats, setStats] = useState(null);

  useEffect(() => {
    if (!user) return;
    if (user.role === "student") {
      api.get("/api/favorites/my").then((r) => setFavorites(r.data || [])).catch(() => {});
      api.get("/api/bookings/my").then((r) => setBookings(r.data || [])).catch(() => {});
    } else if (user.role === "landlord") {
      api.get("/api/rooms/my/list").then((r) => setMyRooms(r.data || [])).catch(() => {});
      api.get("/api/bookings/landlord").then((r) => setBookings(r.data || [])).catch(() => {});
    } else if (user.role === "admin") {
      api.get("/api/admin/stats").then((r) => setStats(r.data || null)).catch(() => {});
    }
  }, [user]);

  if (!user) {
    return (
      <div className="max-w-3xl mx-auto px-4 py-12">
        <div className="card-surface p-8 text-center text-slate-600">Vui lòng đăng nhập để truy cập bảng điều khiển.</div>
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto px-4 sm:px-6 py-8 space-y-6">
      <h1 className="text-2xl font-bold text-slate-900">
        {user.role === "admin"
          ? "Bảng điều khiển Quản trị viên"
          : user.role === "landlord"
          ? "Kênh Chủ trọ"
          : "Kênh Sinh viên"}
      </h1>

      {user.role === "student" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="card-surface p-5">
            <h2 className="font-bold text-slate-900 mb-3">Phòng yêu thích ({favorites.length})</h2>
            <ul className="space-y-2 text-sm text-slate-700">
              {favorites.map((item) => (
                <li key={item.id} className="p-2.5 rounded-xl bg-slate-50">
                  {item.tieu_de || `Phòng #${item.phong_tro_id}`}
                </li>
              ))}
            </ul>
          </div>
          <div className="card-surface p-5">
            <h2 className="font-bold text-slate-900 mb-3">Lịch hẹn của tôi ({bookings.length})</h2>
            <ul className="space-y-2 text-sm text-slate-700">
              {bookings.map((b) => (
                <li key={b.id} className="p-2.5 rounded-xl bg-slate-50 flex justify-between">
                  <span>{b.ngay_xem_du_kien}</span>
                  <span className="font-semibold text-teal-700">{b.trang_thai}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {user.role === "landlord" && (
        <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="card-surface p-5">
            <h2 className="font-bold text-slate-900 mb-3">Bài đăng của tôi ({myRooms.length})</h2>
            <ul className="space-y-2 text-sm text-slate-700">
              {myRooms.map((r) => (
                <li key={r.id} className="p-2.5 rounded-xl bg-slate-50 flex justify-between">
                  <span>{r.tieu_de}</span>
                  <span className="text-xs font-semibold text-teal-700">{r.trang_thai_duyet}</span>
                </li>
              ))}
            </ul>
          </div>
          <div className="card-surface p-5">
            <h2 className="font-bold text-slate-900 mb-3">Lịch hẹn từ sinh viên ({bookings.length})</h2>
            <ul className="space-y-2 text-sm text-slate-700">
              {bookings.map((b) => (
                <li key={b.id} className="p-2.5 rounded-xl bg-slate-50 flex justify-between">
                  <span>{b.ngay_xem_du_kien}</span>
                  <span className="font-semibold text-teal-700">{b.trang_thai}</span>
                </li>
              ))}
            </ul>
          </div>
        </div>
      )}

      {user.role === "admin" && (
        <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
          <div className="card-surface p-4">
            <div className="text-xs text-slate-500">Tổng người dùng</div>
            <div className="text-2xl font-bold text-slate-900">{stats?.total_users ?? "-"}</div>
          </div>
          <div className="card-surface p-4">
            <div className="text-xs text-slate-500">Tổng phòng trọ</div>
            <div className="text-2xl font-bold text-teal-700">{stats?.total_rooms ?? "-"}</div>
          </div>
          <div className="card-surface p-4">
            <div className="text-xs text-slate-500">Tin chờ duyệt</div>
            <div className="text-2xl font-bold text-amber-600">{stats?.pending_rooms ?? "-"}</div>
          </div>
          <div className="card-surface p-4">
            <div className="text-xs text-slate-500">Lịch hẹn xem phòng</div>
            <div className="text-2xl font-bold text-slate-900">{stats?.total_bookings ?? "-"}</div>
          </div>
        </div>
      )}
    </div>
  );
}

function Shell() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();
  const { pathname } = useLocation();

  const activeTab = pathname.startsWith("/admin")
    ? "admin"
    : pathname.startsWith("/landlord")
    ? "landlord"
    : pathname.startsWith("/student")
    ? "student"
    : "home";

  const handleNavigate = (tab) => {
    navigate(tab === "home" ? "/" : `/${tab}`);
  };

  return (
    <div className="min-h-screen flex flex-col">
      <Navbar
        user={user}
        activeTab={activeTab}
        onNavigate={handleNavigate}
        onLogout={() => {
          logout();
          navigate("/");
        }}
        onOpenAuth={() => navigate("/auth")}
      />
      <main className="flex-1">
        <Routes>
          <Route path="/" element={<HomePage />} />
          <Route path="/room/:id" element={<RoomDetail />} />
          <Route path="/auth" element={<AuthPage />} />
          <Route path="/student" element={<Dashboard />} />
          <Route path="/landlord" element={<Dashboard />} />
          <Route path="/admin" element={<Dashboard />} />
        </Routes>
      </main>
      <Footer />
    </div>
  );
}

function App() {
  return (
    <AuthProvider>
      <BrowserRouter>
        <Shell />
      </BrowserRouter>
    </AuthProvider>
  );
}

createRoot(document.getElementById("root")).render(
  <React.StrictMode>
    <App />
  </React.StrictMode>
);