import { useState, useEffect, useRef, useCallback } from "react";
import { NavLink } from "react-router-dom";
import { Sparkles, User, Clock, TrendingUp, Bookmark, Sun, Moon, Menu, X } from "lucide-react";
import { useUserStore } from "../../store/user.store";
import { useThemeStore } from "../../store/theme.store";

const FOCUSABLE = 'a[href], button:not([disabled]), textarea, input, select, [tabindex]:not([tabindex="-1"])';

export default function Navbar() {
  const userId = useUserStore((s) => s.userId);
  const { theme, toggle } = useThemeStore();
  const [open, setOpen] = useState(false);
  const navRef = useRef<HTMLDivElement>(null);
  const hamburgerRef = useRef<HTMLButtonElement>(null);

  const close = useCallback(() => setOpen(false), []);

  useEffect(() => {
    if (!open) return;
    function handleKey(e: KeyboardEvent) {
      if (e.key !== "Tab" || !navRef.current) return;
      const els = navRef.current.querySelectorAll<HTMLElement>(FOCUSABLE);
      if (!els.length) return;
      const first = els[0];
      const last = els[els.length - 1];
      if (e.shiftKey && document.activeElement === first) {
        e.preventDefault();
        last.focus();
      } else if (!e.shiftKey && document.activeElement === last) {
        e.preventDefault();
        first.focus();
      }
    }
    function handleClick(e: MouseEvent) {
      if (hamburgerRef.current && !hamburgerRef.current.contains(e.target as Node) &&
          navRef.current && !navRef.current.contains(e.target as Node)) {
        close();
      }
    }
    document.addEventListener("keydown", handleKey);
    document.addEventListener("mousedown", handleClick);
    return () => {
      document.removeEventListener("keydown", handleKey);
      document.removeEventListener("mousedown", handleClick);
    };
  }, [open, close]);

  const linkClass = ({ isActive }: { isActive: boolean }) => (isActive ? "active" : "");

  return (
    <nav className="navbar" aria-label="Main navigation">
      <NavLink to="/" className="logo" onClick={close}>
        <Sparkles size={20} />
        <span>CinePersona</span>
      </NavLink>
      <button ref={hamburgerRef} className="hamburger" onClick={() => setOpen(!open)} aria-label={open ? "Close menu" : "Open menu"} aria-expanded={open}>
        {open ? <X size={20} /> : <Menu size={20} />}
      </button>
      <div ref={navRef} className={`nav-links${open ? " open" : ""}`}>
        <NavLink to="/" end className={linkClass} onClick={close}>Agent</NavLink>
        <NavLink to="/popular" className={linkClass} onClick={close}><TrendingUp size={16} /> Popular</NavLink>
        <NavLink to="/persona" className={linkClass} onClick={close}><User size={16} /> Persona</NavLink>
        <NavLink to="/memory" className={linkClass} onClick={close}><Clock size={16} /> Memory</NavLink>
        <NavLink to="/saved" className={linkClass} onClick={close}><Bookmark size={16} /> Saved</NavLink>
        <div className="nav-actions-mobile">
          <button className="theme-toggle" onClick={toggle} aria-label={`Switch to ${theme === "light" ? "dark" : "light"} theme`}>
            {theme === "light" ? <Moon size={16} /> : <Sun size={16} />}
          </button>
        </div>
      </div>
      <div className="nav-actions">
        <button className="theme-toggle" onClick={toggle} aria-label={`Switch to ${theme === "light" ? "dark" : "light"} theme`}>
          {theme === "light" ? <Moon size={16} /> : <Sun size={16} />}
        </button>
      </div>
    </nav>
  );
}
