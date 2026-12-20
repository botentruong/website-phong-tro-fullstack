export function Navbar({ user, activeTab, onNavigate, onLogout, onOpenAuth }) {
  const roleLabel = {
    student: "Sinh viên",
    landlord: "Chủ trọ",
    admin: "Quản trị viên",
  };

  return (
    <header className="sticky top-0 z-40 bg-white/95 backdrop-blur border-b border-slate-200">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 h-16 flex items-center justify-between gap-4">
        <button
          onClick={() => onNavigate("home")}
          className="flex items-center gap-2.5 text-left"
        >
          <div className="w-9 h-9 rounded-xl bg-teal-600 text-white flex items-center justify-center font-bold shadow-sm">
            🏠
          </div>
          <div className="leading-tight">
            <div className="font-bold text-slate-900">
              TrọSV <span className="text-teal-700">Đà Nẵng</span>
            </div>
            <div className="text-[11px] text-slate-500">
              Cổng tìm kiếm &amp; quản lý trọ sinh viên
            </div>
          </div>
        </button>

        <nav className="hidden md:flex items-center gap-2">
          <button
            onClick={() => onNavigate("home")}
            className={`px-3.5 py-2 rounded-xl text-sm font-medium transition ${
              activeTab === "home"
                ? "bg-teal-50 text-teal-700"
                : "text-slate-600 hover:bg-slate-100"
            }`}
          >
            Tìm phòng
          </button>

          {user?.role === "student" && (
            <button
              onClick={() => onNavigate("student")}
              className={`px-3.5 py-2 rounded-xl text-sm font-medium transition ${
                activeTab === "student"
                  ? "bg-teal-50 text-teal-700"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              Kênh Sinh viên
            </button>
          )}

          {user?.role === "landlord" && (
            <button
              onClick={() => onNavigate("landlord")}
              className={`px-3.5 py-2 rounded-xl text-sm font-medium transition ${
                activeTab === "landlord"
                  ? "bg-teal-50 text-teal-700"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              Kênh Chủ trọ
            </button>
          )}

          {user?.role === "admin" && (
            <button
              onClick={() => onNavigate("admin")}
              className={`px-3.5 py-2 rounded-xl text-sm font-medium transition ${
                activeTab === "admin"
                  ? "bg-teal-50 text-teal-700"
                  : "text-slate-600 hover:bg-slate-100"
              }`}
            >
              Quản trị hệ thống
            </button>
          )}
        </nav>

        <div className="flex items-center gap-2">
          {user ? (
            <>
              <div className="hidden sm:flex items-center gap-2 px-3 py-1.5 rounded-full border border-slate-200 bg-slate-50">
                <span className="text-sm font-medium text-slate-700">
                  {user.full_name}
                </span>
                <span className="text-[11px] font-semibold px-2 py-0.5 rounded-full bg-teal-100 text-teal-800">
                  {roleLabel[user.role] || user.role}
                </span>
              </div>
              <button
                onClick={onLogout}
                className="px-3 py-1.5 rounded-xl text-sm font-medium text-rose-600 hover:bg-rose-50 border border-transparent hover:border-rose-200 transition"
              >
                Đăng xuất
              </button>
            </>
          ) : (
            <button
              onClick={onOpenAuth}
              className="px-4 py-2 rounded-xl bg-teal-700 text-white text-sm font-semibold hover:bg-teal-800 transition"
            >
              Đăng nhập / Đăng ký
            </button>
          )}
        </div>
      </div>
    </header>
  );
}

export function Footer() {
  return (
    <footer className="bg-slate-900 text-slate-300 mt-16">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-10 grid grid-cols-1 md:grid-cols-3 gap-8">
        <div>
          <div className="flex items-center gap-2 text-white font-bold text-lg mb-2">
            <span className="w-8 h-8 rounded-lg bg-teal-600 flex items-center justify-center text-sm">
              🏠
            </span>
            TrọSV Đà Nẵng
          </div>
          <p className="text-sm text-slate-400 leading-relaxed">
            Nền tảng kết nối trực tiếp giữa sinh viên và chủ trọ tại TP. Đà Nẵng,
            chuẩn hóa thông tin giá thuê, diện tích và quy trình kiểm duyệt minh bạch.
          </p>
        </div>

        <div>
          <h4 className="text-white text-xs font-bold uppercase tracking-wider mb-3">
            Khu vực trọng điểm
          </h4>
          <ul className="space-y-1.5 text-sm text-slate-400">
            <li>• Hòa Khánh Bắc &amp; Hòa Minh (Gần ĐH Sư phạm - ĐH Bách khoa)</li>
            <li>• Hòa Khánh Nam &amp; Thanh Khê Tây</li>
            <li>• Mỹ An (Ngũ Hành Sơn) &amp; Quận Hải Châu</li>
          </ul>
        </div>

        <div>
          <h4 className="text-white text-xs font-bold uppercase tracking-wider mb-3">
            Thông tin đồ án chuyên ngành
          </h4>
          <p className="text-sm text-slate-400 mb-2">
            Khoa Toán - Tin, Trường Đại học Sư phạm — Đại học Đà Nẵng.
          </p>
          <p className="text-sm text-slate-400 mb-3">
            Sinh viên thực hiện: <strong className="text-white">Nguyễn Hữu Trường</strong> (24CNTT2)
          </p>
          <span className="inline-flex items-center gap-1.5 px-3 py-1 rounded-full bg-teal-900/60 border border-teal-700 text-teal-300 text-xs">
            ✓ 100% Tin đăng được Admin kiểm duyệt trước khi hiển thị
          </span>
        </div>
      </div>
    </footer>
  );
}