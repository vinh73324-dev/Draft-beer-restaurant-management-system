import * as Dialog from "@radix-ui/react-dialog";
import { useRef, type ReactNode } from "react";
export function Modal({
  title,
  description,
  onClose,
  busy,
  children,
}: {
  title: string;
  description: string;
  onClose: () => void;
  busy: boolean;
  children: ReactNode;
}) {
  const trigger = useRef(document.activeElement as HTMLElement | null);
  return (
    <Dialog.Root
      open
      onOpenChange={(v) => {
        if (!v && !busy) onClose();
      }}
    >
      <Dialog.Portal>
        <Dialog.Overlay className="overlay" />
        <Dialog.Content
          className="modal"
          aria-busy={busy}
          onEscapeKeyDown={(e) => {
            if (busy) e.preventDefault();
          }}
          onInteractOutside={(e) => {
            if (busy) e.preventDefault();
          }}
          onCloseAutoFocus={(e) => {
            e.preventDefault();
            (trigger.current?.isConnected
              ? trigger.current
              : document.querySelector<HTMLElement>("h1")
            )?.focus();
          }}
        >
          <div className="modal-head">
            <div>
              <Dialog.Title>{title}</Dialog.Title>
              <Dialog.Description>{description}</Dialog.Description>
            </div>
            <button
              aria-label="Đóng hộp thoại"
              className="icon"
              disabled={busy}
              onClick={onClose}
            >
              ×
            </button>
          </div>
          {children}
        </Dialog.Content>
      </Dialog.Portal>
    </Dialog.Root>
  );
}
