import { useEffect } from "react";
import { Outlet } from "react-router-dom";
import Navbar from "./Navbar";
import ToastContainer from "../ui/Toast";
import { useThemeStore } from "../../store/theme.store";

export default function AppLayout() {
  const theme = useThemeStore((s) => s.theme);

  useEffect(() => {
    document.documentElement.setAttribute("data-theme", theme);
  }, [theme]);

  return (
    <div className="app-layout">
      <a href="#main-content" className="skip-link">Skip to main content</a>
      <Navbar />
      <main id="main-content" className="main-content">
        <Outlet />
      </main>
      <ToastContainer />
    </div>
  );
}
