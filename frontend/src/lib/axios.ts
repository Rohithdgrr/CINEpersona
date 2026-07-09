import axios from "axios";
import { useToastStore } from "../store/toast.store";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL ?? "/api/v1",
  timeout: 120_000,
});

let offlineShown = false;

api.interceptors.response.use(
  (r) => r,
  (err) => {
    if (!err.response) {
      if (!offlineShown) {
        offlineShown = true;
        useToastStore.getState().add("Network error — check your connection", "error");
        setTimeout(() => { offlineShown = false; }, 5000);
      }
    } else if (err.response.status === 429) {
      useToastStore.getState().add("Rate limited — please wait a moment", "error");
    }
    return Promise.reject(err);
  },
);

export default api;
