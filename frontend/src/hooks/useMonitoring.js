import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { monitoringService } from "../services/monitoringService";

const MONITORING_KEY = ["monitoring"];

export function useAllLatestMetrics(scope = "") {
  return useQuery({
    queryKey: [...MONITORING_KEY, "latest-all", scope],
    queryFn: () => monitoringService.getAllLatest(scope),
    refetchInterval: 15000,
  });
}

export function useRecentMetrics(pageSize = 5) {
  return useQuery({
    queryKey: [...MONITORING_KEY, "recent", pageSize],
    queryFn: () => monitoringService.getRecent(pageSize),
    refetchInterval: 15000,
  });
}

export function useLatestMetric(applicationId, scope = "") {
  return useQuery({
    queryKey: [...MONITORING_KEY, "latest", String(applicationId), scope],
    queryFn: () => monitoringService.getLatest(applicationId, scope),
    enabled: Boolean(applicationId),
    refetchInterval: 15000,
  });
}

export function useMetricHistory(applicationId, { scope = "", limit = 30 } = {}) {
  return useQuery({
    queryKey: [...MONITORING_KEY, "history", String(applicationId), scope, limit],
    queryFn: () => monitoringService.getHistory(applicationId, { scope, limit }),
    enabled: Boolean(applicationId),
  });
}

export function useCollectSample(applicationId) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: ({ scope }) =>
      monitoringService.collectSample({ application: Number(applicationId), scope }),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: MONITORING_KEY });
    },
  });
}

export function useTrafficSummary(applicationId, { endpoint = "", method = "", limit = 30 } = {}) {
  return useQuery({
    queryKey: [...MONITORING_KEY, "traffic-summary", String(applicationId), endpoint, method, limit],
    queryFn: () => monitoringService.getTrafficSummary(applicationId, { endpoint, method, limit }),
    enabled: Boolean(applicationId),
    refetchInterval: 15000,
  });
}
