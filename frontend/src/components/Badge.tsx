import { labels } from "../services/api";
export const Badge = ({ status }: { status: string }) => (
  <span className={"badge " + status}>
    <i />
    {labels[status] || status}
  </span>
);
