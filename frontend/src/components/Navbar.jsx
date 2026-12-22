import { Link } from "react-router-dom";

function Navbar() {
  return (
    <nav className="navbar">
      <h2>BillSaathi</h2>

      <div>
        <Link to="/">Upload</Link>
        <Link to="/review">Review</Link>
        <Link to="/report">Report</Link>
        <Link to="/letter">Letter</Link>
      </div>
    </nav>
  );
}

export default Navbar;