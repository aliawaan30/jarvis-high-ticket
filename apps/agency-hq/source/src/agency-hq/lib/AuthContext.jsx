import { useAuth as useAppAuth } from "@/lib/AuthContext";
export const AuthProvider = ({ children }) => children;
export function useAuth() {
  const a = useAppAuth();
  return { ...a, authChecked: !a.isLoadingAuth, isLoadingPublicSettings: false, appPublicSettings: null, checkUserAuth: a.refresh };
}
