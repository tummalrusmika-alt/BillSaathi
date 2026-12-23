import { useLang } from "../services/i18n";
import { Link } from "react-router-dom";

function Navbar() {
  const { t } = useLang();
  return (
    <nav className="navbar">
      <h2>BillSaathi</h2>

      <div>
        <Link to="/">{t("Upload")}</Link>
        <Link to="/review">{t("Review")}</Link>
        <Link to="/report">{t("Report")}</Link>
        <Link to="/letter">{t("Letter")}</Link>
      </div>
    </nav>
  );
}

export default Navbar;