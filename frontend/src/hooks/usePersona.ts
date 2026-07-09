import { useQuery } from "@tanstack/react-query";
import { getPersona, getHistory } from "../api/user.api";

export function usePersona(userId: string) {
  return useQuery({
    queryKey: ["persona", userId],
    queryFn: () => getPersona(userId),
    enabled: !!userId,
    staleTime: 60_000,
  });
}

export function useHistory(userId: string) {
  return useQuery({
    queryKey: ["history", userId],
    queryFn: () => getHistory(userId),
    enabled: !!userId,
    staleTime: 30_000,
  });
}
