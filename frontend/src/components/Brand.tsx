import { Beer } from "lucide-react";

export function Brand() {
  return (
    <div className="brand">
      <span className="brand-emblem" aria-hidden="true">
        <Beer size={25} />
      </span>
      <strong>
        Nhậu Tự Do<span>QUẢN LÝ NHÀ HÀNG</span>
      </strong>
    </div>
  );
}
