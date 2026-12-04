import type { FormEvent } from "react";

import { Leaf } from "lucide-react";

type Props = {
  busy: boolean;
  login: (event: FormEvent<HTMLFormElement>) => Promise<void>;
  loginError: string;
};

export function LoginPage({ busy, login, loginError }: Props) {
  return (
    <div className="login-page">
      <section className="login-intro">
        <div className="brand">
          <Leaf size={28} />
          <strong>
            hiên bia<span>PHỤC VỤ BÀN</span>
          </strong>
        </div>
        <div>
          <span className="eyebrow">NHỊP PHỤC VỤ, LIỀN MẠCH</span>
          <h1>
            Mỗi bàn khách.
            <br />
            Một lượt phục vụ chu đáo.
          </h1>
          <p>Bàn, món và công việc trong ca được nối lại ở cùng một nơi.</p>
        </div>
        <small>Đồ án PTTKHT · Tuyến / Vinh / QAnh</small>
      </section>
      <main className="login-form">
        <span className="eyebrow">CHÀO BẠN TRỞ LẠI</span>
        <h2>Đăng nhập ca làm</h2>
        <p>Dùng tài khoản đã được phân công.</p>
        <form onSubmit={login}>
          <fieldset disabled={busy}>
            <label>
              Tên đăng nhập
              <input
                name="username"
                autoComplete="username"
                required
                autoFocus
              />
            </label>
            <label>
              Mật khẩu
              <input
                name="password"
                type="password"
                autoComplete="current-password"
                required
              />
            </label>
            {loginError && (
              <p role="alert" className="error">
                {loginError}
              </p>
            )}
            <button className="primary full">
              {busy ? "Đang đăng nhập…" : "Vào không gian làm việc →"}
            </button>
          </fieldset>
        </form>
        <small className="muted">
          Dữ liệu khởi tạo là dữ liệu minh họa của đồ án.
        </small>
      </main>
    </div>
  );
}
