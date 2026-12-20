import axiosClient from "../api/axiosClient";

export const applicationService = {
  async list(params = {}) {
    const { data } = await axiosClient.get("/applications/", { params });
    return data;
  },

  async retrieve(id) {
    const { data } = await axiosClient.get(`/applications/${id}/`);
    return data;
  },

  async create(payload) {
    const { data } = await axiosClient.post("/applications/", payload);
    return data;
  },

  async update(id, payload) {
    const { data } = await axiosClient.patch(`/applications/${id}/`, payload);
    return data;
  },

  async remove(id) {
    await axiosClient.delete(`/applications/${id}/`);
  },

  async regenerateKey(id) {
    const { data } = await axiosClient.post(`/applications/${id}/regenerate-key/`);
    return data;
  },
};
