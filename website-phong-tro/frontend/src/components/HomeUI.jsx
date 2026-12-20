export function HeroSection({ totalRooms, availableRooms, totalAreas }) {
  return (
    <section className="hero-gradient text-white">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 py-12 sm:py-16">
        <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-white/15 border border-white/25 text-xs font-medium mb-4">
          🛡️ Thông tin chuẩn hóa &amp; kiểm duyệt 100% tại Đà Nẵng
        </div>
        <h1 className="text-3xl sm:text-4xl font-extrabold max-w-3xl leading-tight mb-3">
          Tìm phòng trọ sinh viên minh bạch quanh khu vực ĐH Sư phạm – ĐH Đà Nẵng
        </h1>
        <p className="text-teal-50/90 max-w-2xl text-sm sm:text-base mb-6">
          Tra cứu giá thuê, tiền cọc, giá điện nước và hình ảnh thực tế. Lưu bài
          đăng yêu thích và đặt lịch hẹn xem phòng trực tiếp với chủ trọ.
        </p>

        <div className="flex flex-wrap gap-3 text-xs sm:text-sm font-medium">
          <span className="px-3.5 py-1.5 rounded-full bg-white/15 border border-white/25">
            🏢 {totalRooms} tin đã kiểm duyệt
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-white/15 border border-white/25">
            ✅ {availableRooms} phòng đang còn trống
          </span>
          <span className="px-3.5 py-1.5 rounded-full bg-white/15 border border-white/25">
            📍 {totalAreas} khu vực trọng điểm Đà Nẵng
          </span>
        </div>
      </div>
    </section>
  );
}

export function RoomCard({ room, isFav, onToggleFav, onSelect }) {
  const isAvailable = room.trang_thai_phong === "con_trong";
  const priceTrieu = (Number(room.gia_thue) / 1_000_000).toFixed(1).replace(".0", "");
  const amenities = (room.tien_ich || "")
    .split(",")
    .map((s) => s.trim())
    .filter(Boolean)
    .slice(0, 3);

  return (
    <article className="card-surface overflow-hidden flex flex-col hover:shadow-md transition">
      <div className="relative h-48 bg-slate-100">
        {room.anh_dai_dien ? (
          <img
            src={room.anh_dai_dien}
            alt={room.tieu_de}
            className="w-full h-full object-cover"
          />
        ) : (
          <div className="w-full h-full flex items-center justify-center text-slate-400 text-sm">
            Chưa có ảnh phòng
          </div>
        )}

        <div className="absolute top-3 left-3 flex items-center gap-1.5">
          <span
            className={`px-2.5 py-0.5 rounded-full text-xs font-semibold ${
              isAvailable
                ? "bg-emerald-50 text-emerald-700"
                : "bg-slate-200 text-slate-700"
            }`}
          >
            {isAvailable ? "Còn trống" : "Đã thuê"}
          </span>
          {room.ten_khu_vuc && (
            <span className="px-2.5 py-0.5 rounded-full text-xs font-medium bg-slate-900/75 text-white">
              {room.ten_khu_vuc}
            </span>
          )}
        </div>

        <button
          onClick={(e) => {
            e.stopPropagation();
            onToggleFav?.(room.id);
          }}
          className={`absolute top-3 right-3 w-8 h-8 rounded-full flex items-center justify-center shadow-sm transition ${
            isFav ? "bg-rose-500 text-white" : "bg-white text-slate-600 hover:text-rose-500"
          }`}
          title={isFav ? "Bỏ lưu tin" : "Lưu phòng yêu thích"}
        >
          {isFav ? "♥" : "♡"}
        </button>

        <div className="absolute bottom-3 left-3 px-3 py-1 rounded-full bg-white/95 shadow text-sm font-bold text-teal-700">
          {priceTrieu} triệu <span className="text-xs font-normal text-slate-500">/ tháng</span>
        </div>
      </div>

      <div className="p-4 flex-1 flex flex-col">
        <h3 className="font-bold text-slate-900 line-clamp-2 mb-1.5">
          {room.tieu_de}
        </h3>
        <p className="text-xs text-slate-500 mb-3 line-clamp-1">
          📍 {room.dia_chi_chi_tiet}
        </p>

        <div className="flex flex-wrap gap-1.5 mb-4">
          <span className="px-2 py-0.5 rounded-md bg-slate-100 text-slate-700 text-xs font-medium">
            {room.dien_tich} m²
          </span>
          {amenities.map((item) => (
            <span
              key={item}
              className="px-2 py-0.5 rounded-md bg-teal-50 text-teal-700 text-xs font-medium"
            >
              {item}
            </span>
          ))}
        </div>

        <div className="mt-auto pt-3 border-t border-slate-100 flex items-center justify-between">
          <span className="text-xs text-slate-500">
            📞 {room.chu_tro_ten || "Chủ trọ"}
          </span>
          <button
            onClick={() => onSelect(room)}
            className="px-3 py-1.5 rounded-xl bg-slate-900 text-white text-xs font-semibold hover:bg-teal-700 transition"
          >
            Xem chi tiết
          </button>
        </div>
      </div>
    </article>
  );
}