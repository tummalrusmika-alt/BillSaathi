
import { useState } from "react";
import { BrowserRouter, Routes, Route } from "react-router-dom";
import Upload from "./pages/Upload";
import Review from "./pages/Review";
import Report from "./pages/Report";
import Letter from "./pages/Letter";
import Navbar from "./components/Navbar";
import LanguageToggle from "./components/LanguageToggle";
import "./App.css";

function App() {
  const [language, setLanguage] = useState("en");

  return (
    <BrowserRouter>
      <Navbar />

      <div className="language-selector">
        <LanguageToggle
          language={language}
          setLanguage={setLanguage}
        />
      </div>

      <Routes>
        <Route path="/" element={<Upload />} />
        <Route path="/review" element={<Review />} />
        <Route path="/report" element={<Report language={language} />} />
        <Route path="/letter" element={<Letter />} />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
