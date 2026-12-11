import { useState, type FormEvent } from "react";

import { Eye, EyeOff, ShieldCheck } from "lucide-react";
import { Brand } from "../../components/Brand";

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
        <Brand />
        <div>
          <span className="eyebrow">TỪ ĐÓN KHÁCH ĐẾN KHÉP LẠI CA</span>
          <h1>
            Một ca làm,
            <br />
            mọi việc rõ ràng.
          </h1>
          <p>
            Đúng bàn, đúng món, đúng người phụ trách. Cùng nhau phục vụ một cuộc
            vui trọn vẹn.
          </p>
        </div>
        <div className="login-flow">
          <span>
            <b>01</b> Đón khách & gọi món
          </span>
          <span>
            <b>02</b> Chế biến & phục vụ
          </span>
          <span>
            <b>03</b> Thu tiền & bàn giao
          </span>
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
