import { useMutation, useQuery, useQueryClient } from "@tanstack/react-query";
import { applicationService } from "../services/applicationService";

const APPLICATIONS_KEY = ["applications"];

export function useApplications(params = {}) {
  return useQuery({
    queryKey: [...APPLICATIONS_KEY, params],
    queryFn: () => applicationService.list(params),
  });
}

export function useApplication(id) {
  return useQuery({
    queryKey: [...APPLICATIONS_KEY, String(id)],
    queryFn: () => applicationService.retrieve(id),
    enabled: Boolean(id),
  });
}

export function useCreateApplication() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload) => applicationService.create(payload),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY });
    },
  });
}

export function useUpdateApplication(id) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (payload) => applicationService.update(id, payload),
    onSuccess: (updated) => {
      queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY });
      queryClient.setQueryData([...APPLICATIONS_KEY, String(id)], updated);
    },
  });
}

export function useDeleteApplication() {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: (id) => applicationService.remove(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY });
    },
  });
}

export function useRegenerateApiKey(id) {
  const queryClient = useQueryClient();
  return useMutation({
    mutationFn: () => applicationService.regenerateKey(id),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: APPLICATIONS_KEY });
    },
  });
}
