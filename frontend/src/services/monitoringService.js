import axiosClient from "../api/axiosClient";

export const monitoringService = {
  async getAllLatest(scope = "") {
    const params = {};
    if (scope) params.scope = scope;
    const { data } = await axiosClient.get("/monitoring/metrics/latest/", { params });
    return data;
  },

  async getRecent(pageSize = 5) {
    const { data } = await axiosClient.get("/monitoring/metrics/", {
      params: { page_size: pageSize },
    });
    return data;
  },

  async getLatest(applicationId, scope = "") {
    const params = { application: applicationId };
    if (scope) params.scope = scope;
    const { data } = await axiosClient.get("/monitoring/metrics/latest/", { params });
    return data;
  },

  async getHistory(applicationId, { scope = "", limit = 30 } = {}) {
    const params = { application: applicationId, limit };
    if (scope) params.scope = scope;
    const { data } = await axiosClient.get("/monitoring/metrics/history/", { params });
    return data;
  },

  async collectSample({ application, scope = "HOST" }) {
    const { data } = await axiosClient.post("/monitoring/metrics/collect-sample/", {
      application,
      scope,
    });
    return data;
  },

  async getTrafficSummary(applicationId, { endpoint = "", method = "", limit = 30 } = {}) {
    const params = { application: applicationId, limit };
    if (endpoint) params.endpoint = endpoint;
    if (method) params.method = method;
    const { data } = await axiosClient.get("/monitoring/traffic/summary/", { params });
    return data;
  },
};
