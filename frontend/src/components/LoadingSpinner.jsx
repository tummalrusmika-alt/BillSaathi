import { useLang } from "../services/i18n";

function LoadingSpinner({ message }) {
  const { t } = useLang();

  return (
    <div
      className="loading"
      role="status"
      aria-live="polite"
      style={{
        display: "flex",
        alignItems: "center",
        justifyContent: "center",
        gap: "12px",
        padding: "24px",
      }}
    >
      <span
        aria-hidden="true"
        style={{
          width: "22px",
          height: "22px",
          border: "3px solid #dff3ee",
          borderTopColor: "#0f6b61",
          borderRadius: "50%",
          display: "inline-block",
          animation: "billSaathiSpin 0.8s linear infinite",
        }}
      />

      <span>{t(message || "Please wait...")}</span>

      <style>
        {`
          @keyframes billSaathiSpin {
            to {
              transform: rotate(360deg);
            }
          }
        `}
      </style>
    </div>
  );
}

export default LoadingSpinner;