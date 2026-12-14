import axiosClient from "../api/axiosClient";

export const authService = {
  async register(payload) {
    const { data } = await axiosClient.post("/auth/register/", payload);
    return data;
  },

  async login(credentials) {
    const { data } = await axiosClient.post("/auth/login/", credentials);
    return data;
  },

  async refreshToken(refresh) {
    const { data } = await axiosClient.post("/auth/token/refresh/", { refresh });
    return data;
  },

  async getProfile() {
    const { data } = await axiosClient.get("/auth/me/");
    return data;
  },

  async logout(refresh) {
    const { data } = await axiosClient.post("/auth/logout/", { refresh });
    return data;
  },
};
