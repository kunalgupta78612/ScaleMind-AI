import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { monitoringService } from "../services/monitoringService";

const MONITORING_KEY = ["monitoring"];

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
