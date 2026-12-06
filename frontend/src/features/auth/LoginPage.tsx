import { useState, type FormEvent } from "react";

import { Beer, Eye, EyeOff, ShieldCheck } from "lucide-react";

type Props = {
  busy: boolean;
  login: (event: FormEvent<HTMLFormElement>) => Promise<void>;
  loginError: string;
};

export function LoginPage({ busy, login, loginError }: Props) {
  const [visible, setVisible] = useState(false);
  return (
    <div className="login-page">
      <section className="login-intro">
        <div className="brand">
          <Beer size={28} />
          <strong>
            hiên bia<span>PHỤC VỤ BÀN</span>
          </strong>
        </div>
        <div>
          <span className="eyebrow">KHÔNG GIAN VẬN HÀNH NHÀ HÀNG</span>
          <h1>
            Mỗi bàn khách.
            <br />
            Một lượt phục vụ chu đáo.
          </h1>
          <p>Bàn, món và công việc trong ca được nối lại ở cùng một nơi.</p>
        </div>
        <div className="login-flow">
          <span>Bàn & khách</span>
          <span>Gọi & giao món</span>
          <span>Thu ngân & bàn giao</span>
        </div>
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
              <div className="password-field">
                <input
                  name="password"
                  type={visible ? "text" : "password"}
                  autoComplete="current-password"
                  required
                />
                <button
                  type="button"
                  aria-label={visible ? "Ẩn mật khẩu" : "Hiện mật khẩu"}
                  aria-pressed={visible}
                  onClick={() => setVisible(!visible)}
                >
                  {visible ? <EyeOff size={18} /> : <Eye size={18} />}
                </button>
              </div>
            </label>
            {loginError && (
              <p role="alert" className="error">
                {loginError}
              </p>
            )}
            <button className="primary full">
              {busy ? "Đang đăng nhập…" : "Đăng nhập"}
            </button>
          </fieldset>
        </form>
        <small className="muted">
          <ShieldCheck size={16} /> Dùng tài khoản được cấp theo vai trò của
          bạn.
        </small>
      </main>
    </div>
  );
}
