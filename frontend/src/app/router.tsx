import { createBrowserRouter, Navigate } from "react-router-dom";
import AppLayout from "../components/layout/AppLayout";

export const router = createBrowserRouter([
  {
    element: <AppLayout />,
    children: [
      { index: true, lazy: () => import("../pages/AgentPage") },
      { path: "persona", lazy: () => import("../pages/PersonaPage") },
      { path: "memory", lazy: () => import("../pages/MemoryPage") },
      { path: "popular", lazy: () => import("../pages/PopularPage") },
      { path: "saved", lazy: () => import("../pages/SavedPage") },
      { path: "*", element: <Navigate to="/" replace /> },
    ],
  },
]);
