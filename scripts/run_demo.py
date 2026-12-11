"""Start the local demo without changing Windows PowerShell execution policies."""

from pathlib import Path
import argparse, getpass, hashlib, json, os, socket, subprocess, sys, time, urllib.request, webbrowser

ROOT = Path(__file__).resolve().parents[1]


def main():
    # Windows terminals and redirected pipes may default to a legacy code page.
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    p = argparse.ArgumentParser(description="Nhậu Tự Do — local PTTKHT demo")
    p.add_argument("--api-port", type=int, default=8000)
    p.add_argument("--web-port", type=int, default=5173)
    p.add_argument("--database-url")
    p.add_argument("--no-browser", action="store_true")
    p.add_argument(
        "--check",
        action="store_true",
        help="Start, check health/front-end, then stop the owned processes",
    )
    args = p.parse_args()
    backend = ROOT / "backend"
    local = ROOT / ".local"
    local.mkdir(exist_ok=True)
    if not (ROOT / "frontend/dist/index.html").exists():
        raise SystemExit("Thiếu frontend/dist. Chạy build frontend trước.")
    for port in (args.api_port, args.web_port):
        with socket.socket() as s:
            if s.connect_ex(("127.0.0.1", port)) == 0:
                raise SystemExit(
                    f"Cổng {port} đang dùng. Chọn cổng khác; không dừng ứng dụng khác."
                )
    env = os.environ.copy()
    cfg = backend / ".env"
    if cfg.exists():
        for raw in cfg.read_text(encoding="utf-8-sig").splitlines():
            if "=" in raw and not raw.lstrip().startswith("#"):
                key, value = raw.split("=", 1)
                if key.strip() in {"DATABASE_URL", "DEMO_PASSWORD", "CORS_ORIGINS"}:
                    env.setdefault(key.strip(), value.strip().strip("\"'"))
    if args.database_url:
        env["DATABASE_URL"] = args.database_url
    env.setdefault("DATABASE_URL", "sqlite:///./restaurant.db")
    if not env.get("DEMO_PASSWORD"):
        env["DEMO_PASSWORD"] = getpass.getpass("Đặt mật khẩu demo (ít nhất 10 ký tự): ")
    if len(env["DEMO_PASSWORD"]) < 10:
        raise SystemExit("Mật khẩu cần ít nhất 10 ký tự.")
    env.update(
        BACKEND_URL=f"http://127.0.0.1:{args.api_port}",
        FRONTEND_PORT=str(args.web_port),
        PYTHONIOENCODING="utf-8",
    )
    venv = backend / ".venv"
    python = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    if not python.exists():
        subprocess.run([sys.executable, "-m", "venv", str(venv)], check=True)
    lock = backend / "requirements.lock.txt"
    digest = hashlib.sha256(lock.read_bytes()).hexdigest()
    marker = local / "dependencies.sha256"
    if not marker.exists() or marker.read_text().strip() != digest:
        subprocess.run(
            [str(python), "-m", "pip", "install", "-r", str(lock)], check=True, env=env
        )
        marker.write_text(digest)
    for command in [["-m", "alembic", "upgrade", "head"], ["scripts/seed.py"]]:
        subprocess.run([str(python), *command], cwd=backend, env=env, check=True)
    children = []
    logs = []
    try:
        for name, cmd in [
            (
                "api",
                [
                    "-m",
                    "uvicorn",
                    "app.main:app",
                    "--host",
                    "127.0.0.1",
                    "--port",
                    str(args.api_port),
                ],
            ),
            ("web", ["serve_frontend.py"]),
        ]:
            log = (local / (name + ".log")).open("a", encoding="utf-8")
            logs.append(log)
            children.append(
                subprocess.Popen(
                    [str(python), *cmd],
                    cwd=backend,
                    env=env,
                    stdout=log,
                    stderr=log,
                    creationflags=subprocess.CREATE_NO_WINDOW if os.name == "nt" else 0,
                )
            )
        for attempt in range(60):
            if any(c.poll() is not None for c in children):
                raise RuntimeError(
                    "Tiến trình dừng sớm. Xem .local/api.log và web.log."
                )
            try:
                health = json.load(
                    urllib.request.urlopen(
                        f"http://127.0.0.1:{args.api_port}/health", timeout=2
                    )
                )
                page = (
                    urllib.request.urlopen(
                        f"http://127.0.0.1:{args.web_port}", timeout=2
                    )
                    .read()
                    .decode()
                )
                if '<div id="root">' in page:
                    break
            except (OSError, ValueError):
                time.sleep(0.5)
        else:
            raise RuntimeError("Chưa sẵn sàng sau 30 giây. Xem .local/.")
        print("Sẵn sàng:", f"http://127.0.0.1:{args.web_port}", health, flush=True)
        print(
            "Tài khoản: tuyen / vinh / qanh / thungan / bep / quay / quanly. Ctrl+C để dừng.",
            flush=True,
        )
        if args.check:
            (local / "startup-check.json").write_text(
                json.dumps(
                    {
                        "status": "PASS",
                        "health": health,
                        "frontend": True,
                        "database_url_included": False,
                    },
                    indent=2,
                ),
                encoding="utf-8",
            )
            return
        if not args.no_browser:
            webbrowser.open(f"http://127.0.0.1:{args.web_port}")
        while all(c.poll() is None for c in children):
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nĐang dừng demo…")
    finally:
        for child in children:
            if child.poll() is None:
                child.terminate()
                try:
                    child.wait(timeout=10)
                except subprocess.TimeoutExpired:
                    child.kill()
                    child.wait()
        for log in logs:
            log.close()


if __name__ == "__main__":
    try:
        main()
    except (subprocess.CalledProcessError, RuntimeError, OSError) as error:
        raise SystemExit(f"Không khởi động được: {error}")
